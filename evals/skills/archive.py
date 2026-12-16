import argparse
import json
import re
from collections import defaultdict

from climb import clears, history, stopped
from grade import measure, score
from run import CACHE, HERE, load, save, tokens, usage

RESULTS = HERE / "results"


def runs(skill):
    log = history(skill)
    if not stopped(log["rounds"]):
        raise ValueError("Unfinished dev log")
    for i, metrics in enumerate(log["baseline"]):
        yield "dev", f"base{i}", metrics
    incumbent = log["baseline"]
    for r, trial in enumerate(log["rounds"], 1):
        if stopped(log["rounds"][:r-1]):
            raise ValueError("Trial after stop")
        screened = clears(incumbent, trial["runs"][:1])
        if len(trial["runs"]) != (3 if screened else 1):
            raise ValueError("Wrong repeat count")
        if trial["accepted"] != clears(incumbent, trial["runs"]):
            raise ValueError("Wrong acceptance decision")
        if trial["accepted"]:
            incumbent = trial["runs"]
        for i, metrics in enumerate(trial["runs"]):
            yield "dev", f"r{r}-{i}", metrics
    for arm in ("original", "final"):
        yield "held", arm, None


def export(skill):
    with (RESULTS / f"{skill}.jsonl").open("w") as out:
        for split, name, _ in runs(skill):
            folder = CACHE / split / skill / name
            for i, _ in enumerate(load(HERE / f"{split}.json")[skill]):
                row = dict(split=split, run=name, index=i, answer=load(folder / f"{i}.json"),
                           mark=load(folder / f"{i}.grade.json")["mark"])
                text = json.dumps(row, ensure_ascii=False)
                print(re.sub(r"(?<![\w.])/(?:[\w.-]+/)+todo\.py\b", "todo.py", text), file=out)


def verify(skill):
    cases = {s: load(HERE / f"{s}.json")[skill] for s in ("dev", "held")}
    records = defaultdict(list)
    for line in (RESULTS / f"{skill}.jsonl").read_text().splitlines():
        row = json.loads(line)
        key = row["split"], row["run"]
        if row["index"] != len(records[key]):
            raise ValueError(key)
        case = cases[row["split"]][row["index"]]
        records[key].append(dict(counts=measure(skill, case, row["answer"], row["mark"])))
    held = {}
    for split, name, expected in runs(skill):
        results = records.pop((split, name))
        if len(results) != len(cases[split]):
            raise ValueError(name)
        actual = score(skill, results)
        if expected is None:
            held[name] = actual
        elif expected != actual:
            raise ValueError((name, expected, actual))
    if records:
        raise ValueError(records.keys())
    return held


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--export", action="store_true")
    args = parser.parse_args()
    skills = list(load(HERE / "dev.json"))
    if args.export:
        RESULTS.mkdir(exist_ok=True)
        for skill in skills:
            export(skill)
        save(RESULTS / "usage.json", usage())
    summary = {s: verify(s) for s in skills}
    if args.export:
        save(RESULTS / "held.json", summary)
    if summary != load(RESULTS / "held.json"):
        raise ValueError("Held scores disagree")
    rows = load(RESULTS / "usage.json")
    print(len(rows), "calls,", tokens(rows), "tokens")
