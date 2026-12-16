import hashlib
import json
from collections import Counter
from statistics import mean, median

from generate import MODEL, EFFORT, ARMS, DOSES, HERE, OUT, PLAIN, PROJECTS, matched, read, save, tokens
from analyze import costs, distinctness
import decode


def spread(xs):
    xs = list(xs)
    if not xs:
        return None
    return dict(n=len(xs), mean=mean(xs), median=median(xs), range=[min(xs), max(xs)])


def references():
    refs = {}
    for arm in ["plain", "plain-x5", "trip"]:
        rows = [read(p) for p in (HERE.parent / "coding/results/ideas").glob(f"*-{arm}.json")]
        subset = [r for r in rows if r["project"] in PROJECTS]
        refs[arm] = dict(all_eight=spread(map(distinctness, rows)), first_four=spread(map(distinctness, subset)))
    return refs


def failure_kind(row):
    if row["failure"] == "TimeoutError":
        return "timeout"
    for call in row["calls"]:
        if "output" in call:
            try:
                json.loads(call["output"])
            except ValueError:
                return "malformed_json"
    return "capture" if any("error" in c for c in row["calls"]) else "schema"


def details(path):
    row = read(path)
    calls = row["calls"]
    info = dict(status=row["status"], calls=len(calls), tokens=sum(map(tokens, calls)))
    if "failure" in row:
        info["failure"] = row["failure"]
        info["kind"] = failure_kind(row)
        info["last_stage"] = row["calls"][-1]["stage"] if row["calls"] else None
    if "replacement_for" in row:
        info["replacement_for"] = row["replacement_for"]
    if "report" in row:
        report = row["report"]
        cards = report["ideas"] + report.get("graveyard", [])
        info.update(rounds=report["rounds_used"], bad_trips=len(report["bad_trips"]),
                    checked=sum("check" in c for c in cards), stop=report["stop_reason"])
    if row["test"] == "coding":
        if row["status"] == "complete":
            info["wording_distance"] = distinctness(row)
            if "verdicts" in row:
                info["killed_fillers"] = row["verdicts"].count("kill")
    else:
        score = OUT / "scores" / row["test"] / path.name
        if score.exists():
            data = read(score)
            if data["sha256"] != hashlib.sha256(path.read_bytes()).hexdigest():
                raise ValueError(f"stale score for {path.name}")
            info["score"] = data["score"]
            if "failure" in data:
                info["scoring_failure"] = data["failure"]
    return row, info


def summarize(test):
    runs = {p.stem: details(p) for p in sorted((OUT / test).glob("*.json"))}
    for p in sorted((OUT / "failures" / test).glob("*.json")):
        runs[p.stem + "-failed"] = details(p)
    rows = [row for row, info in runs.values()]
    result = dict(arms={}, runs={key: info for key, (row, info) in runs.items()})
    if any(r["arm"] in DOSES and r["status"] == "complete" for r in rows):
        result["loop_median_calls"] = median(len(r["calls"]) for r in rows
                                              if r["arm"] in DOSES and r["status"] == "complete")
        result["plain_target_calls"] = matched(rows, test)
    for arm in ARMS:
        group = [(r, info) for r, info in runs.values() if r["arm"] == arm]
        complete = [r for r, info in group if r["status"] == "complete"]

        def values(key, complete_only=False):
            return [info[key] for r, info in group if info.get(key) is not None
                    and (not complete_only or r["status"] == "complete")]

        novelty = dict(wording_distance=spread(values("wording_distance")), judge_novelty=None) if test == "coding" else {
            "ocsai2" if test == "aut" else "dat": spread(values("score"))}
        quality = dict(preference=None, usefulness=None, feasibility=None) if test == "coding" else dict(
            valid_sheets=len(complete), scored=len(values("score")))
        record = dict(status=Counter(r["status"] for r, info in group),
                      **costs([r for r, info in group]), complete_only=costs(complete),
                      calls_per_run=spread(values("calls")), tokens_per_run=spread(values("tokens")),
                      novelty=novelty, quality=quality)
        record["complete_by_project"] = {p: sum(r["project"] == p for r in complete)
                                         for p in (PROJECTS if test == "coding" else [test])}
        attempts = [r for r, info in group if r["status"] in ("complete", "failed")]
        record["failures_by_project"] = Counter(r["project"] for r in attempts if "failure" in r)
        record["failure_kinds"] = Counter(values("kind"))
        record["failure_rate"] = sum("failure" in r for r in attempts) / len(attempts) if attempts else None
        if arm in DOSES:
            record.update(rounds=spread(values("rounds", complete_only=True)), bad_trips=spread(values("bad_trips", complete_only=True)),
                          crossings=sum(values("bad_trips", complete_only=True)), checked=sum(values("checked", complete_only=True)),
                          stops=Counter(values("stop", complete_only=True)))
            if test == "coding":
                record["killed_fillers"] = sum(values("killed_fillers"))
        result["arms"][arm] = record
    if test in ("aut", "dat"):
        metric = "ocsai2" if test == "aut" else "dat"
        scores = [r["score"] for r in read(HERE / f"{test}-calibration.json")["runs"]]
        result["calibration_floor"] = max(scores) - min(scores)
        baseline = result["arms"][PLAIN]["novelty"][metric]
        for arm in DOSES:
            novelty = result["arms"][arm]["novelty"]
            score = novelty[metric]
            if score and baseline:
                gap = score["median"] - baseline["median"]
                novelty["median_gap"] = gap
                novelty["comparison"] = ("inconclusive" if min(score["n"], baseline["n"]) < 5 else
                                         "no measurable difference" if abs(gap) <= result["calibration_floor"] else
                                         "better" if gap > 0 else "worse")
    return result


if __name__ == "__main__":
    summary = {test: summarize(test) for test in ("coding", "aut", "dat")}
    paths = [p for test in summary for base in (OUT, OUT / "failures")
             for p in (base / test).glob("*.json")]
    summary["metadata"] = dict(runner="e402e3c92ae8842e208c8de5d431a5de435e0a4f", model=MODEL, effort=EFFORT,
                               **costs(map(read, paths)))
    decode.attach(summary["coding"])
    summary["coding"]["published_reference_only"] = references()
    summary["coding"]["style_leak"] = ("Titles and pitches are unedited. Theatrical wording, first-person "
                                       "phrasing and repeated sets may reveal the arm despite randomized labels.")
    save(OUT / "summary.json", summary)
