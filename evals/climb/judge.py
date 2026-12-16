import asyncio
import json
import os
import random
import time
from tempfile import TemporaryDirectory

from generate import CACHE, backends, key, read, save, v2
from score import validate

FORMAT = """Reply only with a JSON object. Use keys winner, scores, reason.
scores must map X and Y to objects with integer scores for novelty,
usefulness and feasibility. reason must be a nonempty string."""


def arrange(rows, matches, *, streaming=False):
    rng = random.Random(375)
    pairs, queue = [], {}

    for name, group, left, right, problem in matches:
        pair = dict(project=name, group=group, left=left, right=right, orders={})
        pairs.append(pair)
        ready = all("ideas" in rows.get(k, {}) for k in (left, right))
        if not ready and not streaming:
            continue
        sides = rng.sample([left, right], 2)
        for x, y in (sides, sides[::-1]):
            code = f"{rng.getrandbits(64):016x}"
            if not ready:
                continue
            pair["orders"][code] = "X" if x == left else "Y"
            queue[code] = dict(problem=problem, rubric=v2.RUBRIC,
                               X=rows[x]["ideas"], Y=rows[y]["ideas"])
    return pairs, queue


def stage(projects, rows, opponents, blocks=None):
    matches = []
    for name in projects:
        problem = v2.problem(name)
        for opponent in opponents:
            for block in blocks[name] if blocks else (1, 2):
                matches.append((name, opponent, key(name, block, "candidate"),
                                key(name, block, opponent), problem))
        matches.append((name, "control", key(name, 1, opponents[0]), key(name, 2, opponents[0]), problem))
    return arrange(rows, matches)


def clean_env(directory):
    env = {k: v for k, v in os.environ.items()
           if k in ("PATH", "HOME") or k.upper() in ("HTTPS_PROXY", "HTTP_PROXY", "ALL_PROXY", "NO_PROXY")}
    env["TMPDIR"] = directory
    if not any(k.upper() in ("HTTPS_PROXY", "ALL_PROXY") for k in env):
        env["NO_PROXY"] = ",".join(filter(None, [env.get("NO_PROXY"), "api.anthropic.com"]))
    return env


def usage(folder):
    logs = [read(p) for p in sorted((folder / "calls").glob("*.json"))]
    return dict(calls=len(logs), tokens=sum(r["tokens"] for r in logs),
                missing_usage=sum(not r["tokens"] for r in logs),
                models=sorted({m for r in logs for m in r["models"]}))


async def sonnet(folder, code, item):
    cmd = backends.command("claude", False)
    cmd.extend(["--model", "sonnet", "--output-format", "json", "--system-prompt", FORMAT])
    log = folder / "calls" / f"{code}-{time.time_ns()}.json"
    with TemporaryDirectory(dir=CACHE) as directory:
        child = await asyncio.create_subprocess_exec(
            *cmd, cwd=directory, env=clean_env(directory), stdin=-1, stdout=-1, stderr=-1)
        save(log, dict(tokens=0, models=[], usage={}))
        try:
            out, err = await asyncio.wait_for(child.communicate(json.dumps(item).encode()), 180)
        except (TimeoutError, asyncio.CancelledError):
            child.kill()
            await child.wait()
            raise
    try:
        result = json.loads(out)
    except ValueError:
        result = {}
    fields = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens")
    counts = {k: result.get("usage", {}).get(k, 0) for k in fields}
    models = list(result.get("modelUsage", {}))
    save(log, dict(tokens=sum(counts.values()), models=models, usage=counts))
    if child.returncode or result.get("is_error") or not result:
        raise RuntimeError(result.get("result") or (err or out).decode(errors="replace")[-500:])
    if not models or any("sonnet" not in m for m in models) or not sum(counts.values()):
        raise RuntimeError("expected Sonnet with usage")
    row = json.loads(result["result"].strip().removeprefix("```json").removesuffix("```"))
    row["pair_id"] = code
    validate(code, row)
    return row


async def judge(folder, pairs, queue, workers=1, capacity=None):
    save(folder / "key.json", pairs)
    verdicts = {}
    codes = sorted(queue)
    random.Random(914).shuffle(codes)
    capacity = capacity or asyncio.Semaphore(workers)

    async def present(code):
        payload = folder / "queue" / f"{code}.json"
        path = folder / "verdicts" / f"{code}.json"
        if path.exists():
            if read(payload) != queue[code]:
                raise ValueError("changed pair")
            row = read(path)
        else:
            save(payload, queue[code])
            async with capacity:
                row = await sonnet(folder, code, queue[code])
            save(path, row)
        validate(code, row)
        verdicts[code] = row

    pending = iter(codes)

    async def worker():
        for code in pending:
            await present(code)

    await asyncio.gather(*(worker() for _ in range(workers)))
    return verdicts
