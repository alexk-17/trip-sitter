import argparse
import asyncio
import hashlib
import math
import re
from pathlib import Path
from statistics import median

from generate import CACHE, HERE, LIMIT, RESERVE, Session, attempts, bench, costs, fingerprint, key, read, save, schedule, spend, v2
from judge import judge, stage, usage
from metrics import score


def config(spec):
    if spec == "trip":
        return {}
    path = Path(spec)
    if path.suffix == ".md":
        skill = path.read_text().strip()
        if not skill:
            raise ValueError("empty skill")
        return dict(skill=skill)
    cfg = read(path)
    ranges = dict(psychonauts=8, max_rounds=3)
    if not isinstance(cfg, dict) or set(cfg) - {"budget", "dose", *ranges}:
        raise ValueError("expected a runner configuration")
    for k, n in ranges.items():
        if k in cfg and (type(cfg[k]) != int or not 1 <= cfg[k] <= n):
            raise ValueError(k)
    if str(cfg.get("dose", "adaptive")) not in ("adaptive", "1", "2", "3", "4", "5"):
        raise ValueError("dose")
    budget = cfg.get("budget", 450)
    if type(budget) not in (int, float) or not 0 < budget < math.inf:
        raise ValueError("budget")
    return cfg


def size(rows):
    def tokens(calls):
        return costs([dict(calls=calls)])["tokens"]

    def history(arm):
        return [read(p)["calls"] for p in (v2.OUT / "ideas").glob(f"*-{arm}.json")]

    reference = history("plain-x18")
    direct = median(tokens(x) for x in history("plain"))
    pool = median(tokens([c]) for x in reference for c in x[:-1])
    merge = median(tokens(x[-1:]) for x in reference)
    target = median(map(spend, rows))
    n = max(1, math.floor((target - merge) / pool + .5))
    estimate = merge + n * pool
    single = abs(direct - target) < abs(estimate - target)
    return dict(target=target, pool=pool, merge=merge, direct=direct,
                arm="plain" if single else f"plain-x{n}", n=1 if single else n,
                estimated=direct if single else estimate)


def pins(projects):
    return {name: {k: project[k] for k in ("commit", "language", "problem")}
            for name, project in projects.items()}


def load_champion(path, projects):
    snapshot = read(path)
    rows = {}
    for name, project in pins(projects).items():
        if snapshot["projects"].get(name) != project:
            raise ValueError("champion problem or pin changed")
        for b in (1, 2):
            ident = key(name, b, "champion")
            row = snapshot["runs"][ident]
            if (row["project"], row["block"], row["arm"], row["model"], row["effort"]) != (
                    name, b, "champion", bench.MODEL, bench.EFFORT):
                raise ValueError("champion slot mismatch")
            if "failure" not in row:
                if len(row["ideas"]) != 3:
                    raise ValueError("short champion")
                for idea in row["ideas"]:
                    bench.pipeline.validate(idea, "idea")
            rows[ident] = dict(row, reused=True)
    return rows


def projected_calibration(rows):
    total = costs(attempts(rows))
    target = median(spend(r) for r in rows if r["arm"] == "candidate")
    return round(total["tokens"] * 32 / len(rows) + target * 16 + total["missing_usage"] * RESERVE)


async def run(args):
    out = CACHE / args.name
    projects = {name: v2.PROJECTS[name] for name in args.projects}
    arms = {"candidate": config(args.candidate)}
    if args.champion:
        arms["champion"] = config(args.champion)
    if args.calibrate and (arms != {"candidate": {}, "champion": {}} or projects != v2.PROJECTS):
        raise ValueError("calibration requires two default trips and the full dev set")
    hurdle = None
    head_to_head = bool(args.champion or args.champion_file)
    if head_to_head and not args.calibrate:
        if args.calibration:
            hurdle = read(args.calibration)["champion"]["hurdle"]
        elif (HERE / "calibration.json").exists():
            hurdle = read(HERE / "calibration.json")["hurdle"]
        if hurdle is not None and not .5 <= hurdle <= 1:
            raise ValueError("invalid hurdle")
    manifest = dict(projects=projects, blocks=2, arms=arms, runner=fingerprint(),
                    trips=1, clients=4, replacements=1)
    frozen = {}
    if args.champion_file:
        frozen = load_champion(args.champion_file, projects)
        manifest["champion_sha256"] = hashlib.sha256(args.champion_file.read_bytes()).hexdigest()
    path = out / "config.json"
    if path.exists() and (read(path) != manifest or list(read(path)["projects"]) != list(projects)):
        raise ValueError("changed configuration or runner, use a fresh name")
    save(path, manifest)
    session = Session(out, args.limit)
    for slot in schedule(projects, 2, arms):
        if session.pending(key(*slot)):
            await session.batch([slot], arms)
            if args.calibrate and len(session.rows) >= 8:
                projection = projected_calibration(list(session.rows.values()))
                if projection > args.limit:
                    raise SystemExit(f"projected calibration spend {projection} over token limit")
    sizing = size(r for r in session.rows.values() if r["arm"] == "candidate")
    save(out / "sizing.json", sizing)
    print("plain", sizing, flush=True)
    plain = sizing["arm"]
    slots = schedule(projects, 2, [plain])
    remaining = sum(session.pending(v2.key(*slot)) for slot in slots)
    if session.tokens + session.missing * RESERVE + remaining * sizing["estimated"] > args.limit:
        raise SystemExit("projected spend over token limit")
    await session.batch(slots, {}, width=4)
    if args.calibrate:
        save(out / "champion.json", dict(projects=pins(projects), runner=manifest["runner"],
             runs={k: r for k, r in session.rows.items() if r["arm"] == "champion"}))
    session.rows.update(frozen)
    opponents = [plain] + (["champion"] if head_to_head else [])
    pairs, queue = stage(projects, session.rows, opponents)
    folder = out / "judge"
    verdicts = await judge(folder, pairs, queue)
    result = score(session.rows, pairs, verdicts, hurdle, args.calibrate)
    initial = {k: r if k in frozen else r.get("first", r) for k, r in session.rows.items()}
    if initial != session.rows:
        save(out / "first.json", score(initial, pairs, verdicts, hurdle, args.calibrate))
    result.update(judge=usage(folder), sizing=sizing)
    save(out / "scores.json", result)
    print((out / "scores.json").relative_to(HERE.parents[1]))
    print("vs", plain, result[plain]["win_rate"], "finish", result["arms"]["candidate"]["finish_rate"])
    if head_to_head:
        print("vs champion", result["champion"]["win_rate"], "interval", result["champion"]["interval"])
        if args.calibrate:
            if "hurdle" in result["champion"]:
                save(out / "calibration.json", result["champion"])
            print("hurdle", result["champion"].get("hurdle", "withheld, no judged pairs"))
        else:
            print("accept", result["accept"] if hurdle is not None else "withheld, no calibration")
    print("Codex tokens", session.tokens, "missing", session.missing, "judge", result["judge"])


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    parser.add_argument("--candidate", default="trip")
    champion = parser.add_mutually_exclusive_group()
    champion.add_argument("--champion")
    champion.add_argument("--champion-file", type=Path)
    parser.add_argument("--calibrate", action="store_true")
    parser.add_argument("--calibration", type=Path)
    parser.add_argument("--limit", type=int, default=LIMIT)
    parser.add_argument("--projects", nargs="+", choices=list(v2.PROJECTS), default=list(v2.PROJECTS))
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.name) or args.name == "repos":
        parser.error("use a simple run name")
    if not 0 < args.limit <= 45_000_000:
        parser.error("expected a positive limit up to 45M")
    return args


if __name__ == "__main__":
    asyncio.run(run(parse_args()))
