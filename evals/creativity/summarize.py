import hashlib
import json
import sys
from collections import Counter
from statistics import median

from generate import ARMS, CACHE, EFFORT, MODEL, PRIVATE, RESULTS, TESTS, save
from metrics import compare, spread


def costs(rows):
    usage = Counter()
    errors = Counter()
    calls = missing = failures = 0
    for row in rows:
        for sample in row["samples"]:
            failures += "failure" in sample
            for call in sample["calls"]:
                if PRIVATE.search(call.get("output", "")):
                    raise ValueError("inspect before publishing")
                calls += 1
                usage.update(call.get("usage", {}))
                missing += "usage" not in call
                if "error" in call:
                    errors[call["error"]] += 1
    return dict(calls=calls, calls_without_usage=missing, failed_sheets=failures,
                errors=dict(errors), usage=dict(usage),
                tokens=usage["input_tokens"] + usage["output_tokens"])


def arm_summary(test, arm):
    rows = []
    runs = []
    scores = []
    for n in range(1, 6):
        path = RESULTS / test / arm / f"run-{n}.json"
        data = path.read_bytes()
        row = json.loads(data)
        if (row["test"], row["arm"], row["run"], row["model"], row["effort"]) != (
                test, "plain" if arm == "calibration" else arm, n, MODEL, EFFORT):
            raise ValueError(f"wrong experiment: {path}")
        score = json.loads((CACHE / "scores" / test / arm / path.name).read_text())
        if score.pop("sha256") != hashlib.sha256(data).hexdigest():
            raise ValueError(f"stale score: {path}")
        rows.append(row)
        if score["score"] is not None:
            scores.append(score["score"])
        runs.append(dict(run=n, **score))
    return dict(median=median(scores) if scores else None, min=min(scores, default=None),
                max=max(scores, default=None), n=len(scores), failures=5-len(scores),
                runs=runs, **costs(rows)), scores


def summarize(calibrate=False):
    results = {}
    for test in TESTS:
        calibration, plain = arm_summary(test, "calibration")
        floor = spread(plain)
        results[test] = dict(calibration=calibration, noise_floor=floor)
        if calibrate:
            print(test, "floor", floor)
            continue
        frozen = json.loads((CACHE / "floor.json").read_text())
        if results[test] != frozen[test]:
            raise ValueError(f"calibration changed for {test}")
        samples = {}
        for arm in ARMS:
            results[test][arm], samples[arm] = arm_summary(test, arm)
        for baseline in ("plain-xN", "plain"):
            gap, verdict = compare(samples["trip"], samples[baseline], floor)
            results[test]["vs_" + baseline] = dict(gap=gap, verdict=verdict)
            print(test, baseline, floor, gap, verdict)
    pilot = RESULTS / "noveltybench/pilot"
    if not calibrate and pilot.is_dir():
        results["noveltybench"]["pilot"] = {
            arm: costs([json.loads((pilot / arm / "run-1.json").read_text())]) for arm in ARMS
        }
    save(CACHE / "floor.json" if calibrate else RESULTS / "summary.json", results)


if __name__ == "__main__":
    summarize(sys.argv[1:] == ["floor"])
