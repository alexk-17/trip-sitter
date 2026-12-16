import asyncio
import hashlib
import json
import os
import random
import re
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / ".scratch" / "climb"
os.environ["TRIP_CACHE"] = str(CACHE)
sys.path.insert(0, str(HERE.parent / "coding-v2"))
import experiment as v2
from experiment import bench, key, read, save
from swarm.trip import backends, pipeline
from swarm.trip.cli import BUDGET_SECONDS

bench.backends = backends
RESERVE = 300_000
LIMIT = 30_000_000


def fingerprint():
    digest = hashlib.sha256()
    for path in sorted((ROOT / "swarm/trip").iterdir()):
        if path.suffix in (".py", ".json"):
            digest.update(path.name.encode() + b"\0" + path.read_bytes())
    return digest.hexdigest()


def schedule(projects, blocks, arms):
    rng = random.Random(125)
    return [(p, b, arm) for b in range(1, blocks + 1) for p in projects
            for arm in rng.sample(list(arms), len(arms))]


def infrastructure(row):
    if row.get("failure") in v2.TRANSIENT:
        return True
    return (row.get("failure") == "ValueError"
            and any("reply_error" in c for c in row["calls"])
            and bool(re.search(r"\b(?:HTTP 5\d\d|server error|rate limit|connection reset|"
                               r"stream disconnected|service unavailable|upstream timeout)\b",
                               row.get("detail", ""), re.I)))


def attempts(rows):
    for row in rows:
        if "first" in row:
            yield row["first"]
        yield row


def costs(rows):
    rows = list(rows)
    result = v2.costs(rows)
    extra = sum(r.get("interrupted_tokens", 0) for r in rows)
    if extra:
        result["interrupted_tokens"] = extra
        result["tokens"] += extra
    return result


def spend(row):
    return costs(attempts([row]))["tokens"]


class Session(v2.Session):
    def __init__(self, out, limit):
        self.out = out
        self.limit = limit
        self.capacity = asyncio.Semaphore(4)
        self.active = 0
        self.stop = None
        bench.codex = self.codex
        self.rows = {p.stem: read(p) for p in (out / "runs").glob("*.json")}
        totals = costs(attempts(self.rows.values()))
        self.tokens = totals["tokens"]
        self.missing = totals["missing_usage"]

    def pending(self, ident):
        prior = self.rows.get(ident)
        return prior is None or ("first" not in prior and infrastructure(prior))

    async def codex(self, calls, prompt, repo=None):
        async with self.capacity:
            if self.stop or self.tokens + (self.active + self.missing + 1) * RESERVE > self.limit:
                self.stop = self.stop or "token limit"
                raise v2.Outage(self.stop)
            with TemporaryDirectory(dir=CACHE) as directory:
                home = Path(directory)
                cwd = repo or home / "empty"
                if not repo:
                    cwd.mkdir()
                cmd = backends.command("codex", bool(repo))
                cmd[-1:-1] = ["-m", bench.MODEL, "-c", f'model_reasoning_effort="{bench.EFFORT}"']
                env = backends.environment("codex", home)
                call = dict(access="read" if repo else "none")
                calls.append(call)
                self.active += 1
                start = time.monotonic()
                try:
                    return await v2.invoke(cmd, cwd, env, prompt, call)
                except ValueError as exc:
                    call["reply_error"] = type(exc).__name__
                    raise
                except v2.Outage:
                    self.stop = "Codex unavailable"
                    raise
                finally:
                    self.active -= 1
                    call["seconds"] = round(time.monotonic() - start, 2)
                    self.tokens += costs([dict(calls=[call])])["tokens"]
                    self.missing += "usage" not in call

    async def candidate(self, row, config, repo):
        name, calls = row["project"], row["calls"]
        if "skill" in config:
            bench.SKILL = config["skill"]
            return await bench.generate(name, "microdose", calls, row)
        cfg = config.copy()
        report = await pipeline.run(
            v2.problem(name), repo, cfg.pop("psychonauts", 4),
            lambda prompt, cwd: self.codex(calls, prompt, cwd),
            cfg.pop("budget", BUDGET_SECONDS["codex"]), **cfg)
        if report["status"] != "complete":
            raise TimeoutError(report["stopped_at"])
        row["keepers"] = len(report["ideas"])
        return v2.triple(report)

    async def attempt(self, name, block, arm, config):
        ident = key(name, block, arm)
        if not self.pending(ident) or self.stop:
            return
        repo = bench.checkout(name)
        row = dict(project=name, block=block, arm=arm, calls=[],
                   model=bench.MODEL, effort=bench.EFFORT)
        start = time.monotonic()
        try:
            if arm == "plain" or arm.startswith("plain-x"):
                ideas = await super().generate(row)
            else:
                ideas = await self.candidate(row, config, repo)
            if len(ideas) != 3 or not all(i[k].strip() for i in ideas for k in ("title", "pitch")):
                raise v2.ShortList
            bench.check_public(json.dumps(ideas))
            row["ideas"] = ideas
        except (ValueError, TimeoutError, v2.ShortList, v2.Outage, v2.ServerError, v2.MissingUsage) as exc:
            if self.stop and not row["calls"]:
                return
            row["failure"] = type(exc).__name__
            detail = str(exc)[:150]
            if detail:
                try:
                    bench.check_public(detail)
                except ValueError:
                    pass
                else:
                    row["detail"] = detail
        row.pop("pool", None)
        row.pop("last_reply", None)
        row["seconds"] = round(time.monotonic() - start, 2)
        if ident in self.rows:
            row["first"] = self.rows[ident]
        save(self.out / "runs" / f"{ident}.json", row)
        self.rows[ident] = row
        print(ident, row.get("failure", "ok"), costs([row])["tokens"], self.tokens, flush=True)

    async def batch(self, slots, configs, width=1):
        pending = iter(slots)

        async def worker():
            for name, block, arm in pending:
                if self.stop:
                    return
                for _ in range(2):
                    await self.attempt(name, block, arm, configs.get(arm))
                    if not self.pending(key(name, block, arm)):
                        break

        await asyncio.gather(*(worker() for _ in range(width)))
        if self.stop:
            raise SystemExit(self.stop)
