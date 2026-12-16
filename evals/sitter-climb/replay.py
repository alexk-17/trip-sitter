import argparse
import asyncio
import hashlib
import json
import os
import sys
from pathlib import Path

from split import HERE, EVALS

ROOT = EVALS.parent
os.environ.setdefault("TRIP_CACHE", str(ROOT / ".scratch/cache"))
sys.path.insert(0, str(EVALS / "coding-v2"))
import experiment
from experiment import bench, read, save, pipeline
from swarm.trip import backends

bench.backends = backends
experiment.LIMIT = 29_000_000
RESULTS = HERE / "runs"


def restore(report):
    cards = report["ideas"] + report.get("graveyard", [])
    if report.get("wildcard"):
        cards.append(report["wildcard"])
    cards.sort(key=lambda c: c["id"])
    count = 2 * len(report["dose_paths"]) * report["rounds_used"]
    if [c["id"] for c in cards] != list(range(1, count + 1)):
        raise ValueError("incomplete pool")
    survivors = []
    for card in cards:
        if pipeline.eligible(card["check"]) != ("critique" in card):
            raise ValueError("incomplete critic or ineligible pitch")
        if "critique" in card:
            survivors.append({k: card[k] for k in ("id", "round", "operator", "idea", "check", "critique")})
    if not survivors:
        raise ValueError("empty pool")
    return dict(problem=report["problem"], brief=report["brief"]), survivors


async def replay(report, repo, backend, prompt):
    context, survivors = restore(report)
    pipeline.check_files([c["check"] for c in survivors], repo)
    pipeline.check_files(context["brief"]["fact_sheet"], repo)
    deadline = asyncio.get_running_loop().time() + 2 * pipeline.CALL_SECONDS
    ask = pipeline.make_ask(repo, backend, deadline, dict(calls=0, retries=0), {"sitter": prompt})
    selected, wildcard, killed = await pipeline.select(ask, context, survivors, repo)
    return dict(ids=[c["id"] for c in selected],
                ideas=[dict(title=c["decision"]["plain_title"], pitch=c["decision"]["plain_summary"])
                       for c in selected],
                decisions=[c["decision"] for c in selected + ([wildcard] if wildcard else []) + killed])


def cost(row):
    return sum(c["usage"]["input_tokens"] + c["usage"]["output_tokens"]
               if c.get("usage") else 300_000 for c in row["calls"])


def charge():
    return sum(cost(read(p)) for p in RESULTS.glob("*/*/*.json")) + sum(
        cost(read(p)) for p in (HERE / "rounds").glob("*/*/runs/*.json"))


def saved_ids(report):
    return [c["id"] for c in report["ideas"] if c.get("decision", {}).get("verdict") == "keeper"]


async def batch(pools, folder, prompt):
    session = experiment.Session()
    session.tokens = charge()
    digest = hashlib.sha256(prompt.encode()).hexdigest()
    repos = {name: bench.checkout(name) for name in sorted({p["project"] for p in pools})}

    capacity = asyncio.Semaphore(4)

    async def run(pool):
        async with capacity:
            await process(pool)

    async def process(pool):
        src = EVALS / pool["path"]
        path = folder / src.name
        report = read(src)["report"]
        if path.exists():
            row = read(path)
            if row["prompt"] != digest or row["path"] != pool["path"]:
                raise ValueError("stale replay")
            if "ideas" in row or row.get("timeouts", 0) >= 2:
                return
        else:
            row = dict(path=pool["path"], prompt=digest, calls=[], model=bench.MODEL,
                       effort=bench.EFFORT, saved=saved_ids(report))

        async def backend(text, repo):
            start = len(row["calls"])
            try:
                return await session.codex(row["calls"], text, repo)
            finally:
                for call in row["calls"][start:]:
                    call["limit_seconds"] = pipeline.CALL_SECONDS
                    if not call.get("usage"):
                        session.tokens += 300_000
                save(path, row)

        try:
            row.update(await replay(report, repos[pool["project"]], backend, prompt))
        except (TimeoutError, ValueError, experiment.ServerError, experiment.MissingUsage) as exc:
            row["failure"] = type(exc).__name__
            if isinstance(exc, TimeoutError):
                row["timeouts"] = row.get("timeouts", 0) + 1
            save(path, row)
            print(src.name, type(exc).__name__, str(exc)[:160], flush=True)
            return
        row.pop("failure", None)
        save(path, row)
        print(src.name, row["saved"], row["ids"], cost(row), flush=True)

    await asyncio.gather(*(run(p) for p in pools))
    print("Cumulative token charge", session.tokens)
    if any("ideas" not in read(folder / Path(p["path"]).name) for p in pools):
        raise SystemExit("Incomplete replays. Inspect call logs before resuming.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("split", choices=["dev", "held_out"])
    parser.add_argument("--pool")
    parser.add_argument("--seconds", type=int, default=pipeline.CALL_SECONDS)
    parser.add_argument("--prompt", type=Path)
    args = parser.parse_args()
    pipeline.CALL_SECONDS = args.seconds
    pools = read(HERE / "split.json")[args.split]
    if args.pool:
        pools = [p for p in pools if Path(p["path"]).stem == args.pool]
        if not pools:
            parser.error("unknown pool")
    prompt = args.prompt.read_text().strip() if args.prompt else pipeline.PROMPTS["sitter"]
    folder = RESULTS / (args.prompt.stem if args.prompt else "original") / args.split
    asyncio.run(batch(pools, folder, prompt))
