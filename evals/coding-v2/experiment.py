import argparse
import asyncio
import json
import math
import os
import random
import re
import signal
import subprocess
import sys
import time
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "results"
JUDGE = HERE / "judge"
CURRENT = "81ef2c8f4f960ce4934455905b1cc861f49feb18"
PROJECTS = json.loads((HERE / "manifest.json").read_text())
PILOTS = list(PROJECTS)[:2]
LIMIT = 45_000_000
os.environ.setdefault("TRIP_CACHE", str(Path.home() / ".cache/trip-sitter-coding-v2"))
sys.path.extend([str(HERE.parent / "coding"), str(ROOT)])
import bench
from bench import read, save, key, MODEL, EFFORT
from analyze import costs, distinctness
from pairs import RUBRIC
from swarm.trip import pipeline

bench.PROJECTS = PROJECTS
TRANSIENT = {"TimeoutError", "ServerError", "MissingUsage"}


class ServerError(Exception):
    pass


class MissingUsage(Exception):
    pass


class Outage(Exception):
    pass


class ShortList(Exception):
    pass


def problem(name):
    p = PROJECTS[name]
    return f"{name} ({p['language']}). {p['problem']} Propose small, concrete features. No new dependencies."


def records(folder):
    return [read(path) for path in sorted((OUT / folder).glob("*.json"))]


def triple(report):
    rows = [c["decision"] for c in report["ideas"] if c["decision"]["verdict"] == "keeper"]
    if len(rows) != 3:
        raise ShortList
    return [dict(title=r["plain_title"], pitch=r["plain_summary"]) for r in rows]


async def invoke(cmd, cwd, env, prompt, call):
    child = await asyncio.create_subprocess_exec(
        *cmd, cwd=cwd, env=env, stdin=-1, stdout=-1, stderr=-1, start_new_session=True)
    try:
        out, err = await child.communicate(prompt.encode())
    except asyncio.CancelledError:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        await child.wait()
        raise
    events = [json.loads(line) for line in out.splitlines() if line.startswith(b"{")]
    usage = next((e.get("usage") for e in events if e["type"] == "turn.completed"), None)
    if usage:
        call["usage"] = usage
    if child.returncode:
        if re.search(rb"\b5\d\d\b", (err or out)[-500:]):
            raise ServerError
        raise Outage(f"exit {child.returncode}")
    if not usage:
        raise MissingUsage
    return bench.backends.codex_reply(out, call["access"] == "read")


class Session:
    plain_call_seconds = 120

    def __init__(self):
        self.rows = records("pilot") + records("ideas") + records("failures")
        self.tokens = costs(self.rows)["tokens"]
        self.active = 0
        self.stop = None
        self.errors = 0

    async def codex(self, calls, prompt, repo=None):
        async with bench.CAPACITY, bench.slot():
            if self.stop or self.tokens + (self.active + 1) * 300_000 > LIMIT:
                self.stop = self.stop or "token limit"
                raise Outage(self.stop)
            with TemporaryDirectory(dir=bench.CACHE) as directory:
                home = Path(directory)
                cwd = repo or home / "empty"
                if not repo:
                    cwd.mkdir()
                cmd = bench.backends.command("codex", bool(repo))
                cmd[-1:-1] = ["-m", MODEL, "-c", f'model_reasoning_effort="{EFFORT}"']
                env = bench.backends.environment("codex", home)
                call = dict(access="read" if repo else "none")
                if prompt.startswith("Your last reply was malformed."):
                    call["schema_retry"] = True
                calls.append(call)
                self.active += 1
                start = time.monotonic()
                try:
                    result = await invoke(cmd, cwd, env, prompt, call)
                    self.errors = 0
                    return result
                except (Outage, ServerError, MissingUsage) as exc:
                    self.errors += 1
                    if isinstance(exc, Outage) or self.errors >= 2:
                        self.stop = self.stop or type(exc).__name__
                    raise
                finally:
                    self.active -= 1
                    self.tokens += costs([dict(calls=[call])])["tokens"]
                    call["seconds"] = round(time.monotonic() - start, 2)

    async def generate(self, row):
        name, arm, calls = row["project"], row["arm"], row["calls"]
        repo = bench.checkout(name)
        if arm == "trip":
            async def backend(prompt, cwd):
                raw = await self.codex(calls, prompt, cwd)
                row.setdefault("replies", []).append(raw)
                return raw

            report = await pipeline.run(problem(name), repo, 4, backend, 300)
            row["report"] = report
            if report["status"] != "complete":
                raise TimeoutError(report["stopped_at"])
            ideas = triple(report)
            if not report["usage"]["retries"]:
                row.pop("replies")
            return ideas
        if arm.startswith("plain-x"):
            data = dict(problem=problem(name), top_level=sorted(
                p.name for p in repo.iterdir() if not p.name.startswith("."))[:60])

            async def propose(instruction, cwd):
                prompt = "\n".join([bench.pipeline.RULES, instruction,
                                    bench.READ if cwd else "No tools or file access.",
                                    bench.FORMAT, "Input JSON", json.dumps(data)])
                raw = await asyncio.wait_for(self.codex(calls, prompt, cwd), self.plain_call_seconds)
                row["last_reply"] = raw
                ideas = json.loads(raw)
                if not isinstance(ideas, list) or len(ideas) != 3:
                    raise ShortList
                for idea in ideas:
                    bench.pipeline.validate(idea, "idea")
                del row["last_reply"]
                return ideas

            row["pool"] = []
            for _ in range(int(arm.removeprefix("plain-x"))):
                row["pool"].append(await propose("Suggest ideas to solve the problem.", None))
            data["pool"] = row["pool"]
            return await propose("Merge the suggestions and select the best ideas for the problem.", repo)
        return await bench.generate(name, "trip" if arm == "trip-old" else arm, calls, row)

    async def run(self, name, block, arm):
        ident = key(name, block, arm)
        path = OUT / ("ideas" if block else "pilot") / f"{ident}.json"
        if path.exists():
            return
        prior = sorted((OUT / "failures").glob(f"{ident}-*.json"))
        if len(prior) >= 2 or prior and read(prior[0])["failure"] not in TRANSIENT:
            return
        for attempt in range(len(prior) + 1, 3):
            if self.stop:
                return
            row = dict(project=name, block=block, arm=arm, attempt=attempt,
                       model=MODEL, effort=EFFORT, calls=[])
            try:
                row["ideas"] = await self.generate(row)
            except Exception as exc:
                row["failure"] = type(exc).__name__
                if isinstance(exc, (ValueError, TimeoutError, Outage)):
                    detail = str(exc)[:200]
                    try:
                        bench.check_public(detail)
                        row["detail"] = detail
                    except ValueError:
                        pass
                save(OUT / "failures" / f"{ident}-{attempt}.json", row)
            else:
                save(path, row)
            self.rows.append(row)
            print(ident, attempt, row.get("failure", "ok"), len(row["calls"]),
                  costs([row])["tokens"], self.tokens, flush=True)
            slots = [r for r in self.rows if r["arm"] == arm and r["block"] and r["attempt"] == 1]
            failures = sum(r.get("failure") not in TRANSIENT and "failure" in r
                           for r in self.rows if r["block"] and r["arm"] == arm)
            if len(slots) >= 10 and failures * 10 > len(slots):
                self.stop = f"{arm} product failure threshold"
            if row.get("failure") not in TRANSIENT:
                break


def freeze():
    rows = [read(OUT / "pilot" / f"{key(p, 0, 'trip')}.json") for p in PILOTS]
    calls = [len(r["calls"]) for r in rows]
    n = math.floor(median(calls) + 0.5) - 1
    projected = (costs(rows)["tokens"] * 21 + 7_920_000 + 40 * (50_000 + n * 8200)
                 + costs([r for r in records("failures") if not r["block"]])["tokens"])
    return dict(pilot=PILOTS, calls=calls, pools=n, matched_calls=n+1, projected_tokens=projected)


def arms():
    sizing = read(HERE / "sizing.json")
    if sizing != freeze() or sizing["projected_tokens"] > LIMIT:
        raise ValueError("check pilot and budget")
    return ["plain", "microdose", f"plain-x{sizing['pools']}", "trip-old", "trip"]


def schedule():
    rng = random.Random(125)
    options = arms()
    return [(name, block, arm) for block in range(1, 6) for name in PROJECTS
            for arm in rng.sample(options, len(options))]


async def main(mode):
    subprocess.run(["git", "diff", "--exit-code", "--quiet", CURRENT, "--", "swarm/trip", "evals/coding"],
                   cwd=ROOT, check=True)
    session = Session()
    bench.codex = session.codex
    if mode == "pilot":
        for name in PILOTS:
            await session.run(name, 0, "trip")
        if not session.stop:
            sizing = freeze()
            print(sizing)
            save(HERE / "sizing.json", sizing)
    else:
        pending = set()
        for job in schedule():
            if job[2] == "trip":
                await asyncio.gather(*pending)
                pending.clear()
                await session.run(*job)
            else:
                pending.add(asyncio.create_task(session.run(*job)))
                if len(pending) == 4:
                    done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
                    await asyncio.gather(*done)
            if session.stop:
                break
        await asyncio.gather(*pending)
    if session.stop:
        raise SystemExit(session.stop)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["pilot", "main"])
    asyncio.run(main(parser.parse_args().mode))
