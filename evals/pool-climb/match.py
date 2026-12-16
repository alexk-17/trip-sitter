import argparse
import asyncio
import hashlib
from pathlib import Path

from trial import HERE, LIMIT, PROJECTS, Trial, read, run, save, schedule, used
from generate import key, v2


def slots(arm):
    return schedule(PROJECTS, 2, [arm])


async def plain(arm):
    sizing = read(HERE / f"{arm}-sizing.json")
    session = Trial(HERE, LIMIT)
    tasks = slots(sizing["arm"])
    needed = sum(key(*task) not in session.rows for task in tasks)
    if used(session.rows.values()) + needed * sizing["estimated"] > LIMIT:
        raise SystemExit("projected spend over budget")
    await session.batch(tasks, {}, width=4)
    print("charge", used(session.rows.values()))


def rows_for(arm, baseline, champion):
    rows = {}
    for source, label in [(arm, "candidate"), (baseline, baseline)]:
        if champion and source == baseline:
            continue
        for name, block, _ in slots(source):
            row = read(HERE / "runs" / (key(name, block, source) + ".json"))
            rows[key(name, block, label)] = dict(row, arm=label)
    if champion:
        rows.update(run.load_champion(champion, v2.PROJECTS))
    return rows


async def evaluate(arm, champion):
    sizing = read(HERE / f"{arm}-sizing.json")
    baseline = sizing["arm"]
    rows = rows_for(arm, baseline, champion)
    group = "champion" if champion else baseline
    out = HERE / "ratings" / arm / group
    rows = {k: row for k, row in rows.items() if row["arm"] in ("candidate", group)}
    pairs, queue = run.stage(PROJECTS, rows, [group])
    if champion:
        pairs = [p for p in pairs if p["group"] == group]
        queue = {code: queue[code] for p in pairs for code in p["orders"]}
    if (out / "pairs.json").exists() and read(out / "pairs.json") != pairs:
        raise ValueError("changed schedule")
    save(out / "pairs.json", pairs)
    folders = [run.CACHE / f"pool-{arm}-{group}-{i}" for i in range(4)]

    async def votes(i, folder):
        group = pairs[i::len(folders)]
        subset = {code: queue[code] for pair in group for code in pair["orders"]}
        return await run.judge(folder, group, subset)

    if (out / "verdicts.json").exists():
        verdicts = read(out / "verdicts.json")
        usage = read(out / "usage.json")
    else:
        chunks = await asyncio.gather(*(votes(i, folder) for i, folder in enumerate(folders)))
        verdicts = {k: v for chunk in chunks for k, v in chunk.items()}
        usage = [run.usage(f) for f in folders]
        save(out / "usage.json", usage)
        save(out / "verdicts.json", verdicts)
    calibration = run.HERE / "calibration.json"
    hurdle = read(calibration)["hurdle"] if calibration.exists() else None
    result = run.score(rows, pairs, verdicts, hurdle)
    digest = hashlib.sha256(champion.read_bytes()).hexdigest() if champion else None
    result.update(judge=usage, sizing=sizing, champion_sha256=digest)
    save(out / "scores.json", result)
    print(arm, group, result[group], result.get("accept"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("arm")
    parser.add_argument("--generate-plain", action="store_true")
    parser.add_argument("--champion-file", type=Path)
    args = parser.parse_args()
    if args.generate_plain:
        asyncio.run(plain(args.arm))
    else:
        asyncio.run(evaluate(args.arm, args.champion_file))
