import argparse
import asyncio
import sys
from collections import defaultdict
from pathlib import Path

from split import EVALS, HERE

sys.path.insert(0, str(EVALS / "climb"))
import run
from generate import Session, key, read, save
from replay import RESULTS, charge, cost, experiment


def inputs(split, candidate, champion):
    blocks = defaultdict(list)
    rows = {}
    for pool in read(HERE / "split.json")[split]:
        name = pool["project"]
        block = len(blocks[name]) + 1
        blocks[name].append(block)
        for arm, source in [("candidate", candidate), ("champion", champion)]:
            row = read(RESULTS / source / split / Path(pool["path"]).name)
            if row["path"] != pool["path"]:
                raise ValueError("wrong pool")
            if "ideas" not in row and not row.get("failure"):
                raise ValueError("unfinished replay")
            if "ideas" in row and len(row["ideas"]) != 3:
                del row["ideas"]
                row["failure"] = "ShortList"
            rows[key(name, block, arm)] = dict(**row, arm=arm, project=name, block=block)
    return blocks, rows


async def compare(split, candidate, champion):
    blocks, rows = inputs(split, candidate, champion)
    out = HERE / "rounds" / candidate / split
    sizing = run.size(row for row in rows.values() if row["arm"] == "candidate")
    arm = sizing["arm"]
    config = dict(candidate=candidate, champion=champion, sizing=sizing, blocks=blocks)
    if (out / "config.json").exists() and read(out / "config.json") != config:
        raise ValueError("changed comparison")
    save(out / "config.json", config)
    print(config, flush=True)
    available = experiment.LIMIT - charge()
    prior = sum(cost(read(p)) for p in (out / "runs").glob("*.json"))
    session = Session(out, available + prior)
    slots = [(name, block, arm) for name in blocks for block in blocks[name]]
    missing = [slot for slot in slots if key(*slot) not in session.rows]
    if len(missing) * sizing["estimated"] > available:
        raise SystemExit("projected spend over token limit")
    await session.batch(slots, {}, width=4)
    rows.update(session.rows)
    pairs, queue = run.stage(blocks, rows, [arm, "champion"], blocks)
    save(out / "pairs.json", pairs)
    folders = [run.CACHE / f"sitter-{candidate}-{split}-{i}" for i in range(4)]

    async def votes(i, folder):
        group = pairs[i::len(folders)]
        subset = {code: queue[code] for pair in group for code in pair["orders"]}
        return await run.judge(folder, group, subset)

    chunks = await asyncio.gather(*(votes(i, folder) for i, folder in enumerate(folders)))
    verdicts = {k: v for chunk in chunks for k, v in chunk.items()}
    save(out / "verdicts.json", verdicts)
    calibration = run.HERE / "calibration.json"
    hurdle = read(calibration)["hurdle"] if calibration.exists() and split == "dev" else None
    result = run.score(rows, pairs, verdicts, hurdle)
    result.update(judge=[run.usage(f) for f in folders], sizing=sizing)
    save(out / "scores.json", result)
    print(result["champion"], result.get("accept"), charge())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("split", choices=["dev", "held_out"])
    parser.add_argument("candidate")
    parser.add_argument("--champion", default="original")
    args = parser.parse_args()
    asyncio.run(compare(args.split, args.candidate, args.champion))
