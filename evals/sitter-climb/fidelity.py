from collections import Counter

from pathlib import Path

from replay import EVALS, HERE, RESULTS, cost, read, restore, saved_ids


def measure():
    totals = Counter()
    for pool in read(HERE / "split.json")["dev"]:
        path = RESULTS / "original/dev" / Path(pool["path"]).name
        if not path.exists():
            continue
        run = read(path)
        totals["charge"] += cost(run)
        totals["missing_usage"] += sum("usage" not in call for call in run["calls"])
        if "ids" not in run:
            continue
        actual = run["ids"]
        report = read(EVALS / pool["path"])["report"]
        saved = saved_ids(report)
        totals["replayed"] += 1
        totals["triples"] += len(actual) == 3
        if not saved:
            continue
        overlap = len(set(actual) & set(saved))
        totals["comparable"] += 1
        totals["saved"] += len(saved)
        totals["exact_ids"] += overlap
        totals["expected_uniform"] += len(saved) * len(actual) / len(restore(report)[1])
        totals["top_one"] += actual[:1] == saved[:1]
        totals["same_set"] += set(actual) == set(saved)
        totals["same_order"] += actual == saved
        totals["two_or_more"] += overlap >= 2
        print(path.stem, saved, actual, overlap)
    return totals


if __name__ == "__main__":
    print(measure())
