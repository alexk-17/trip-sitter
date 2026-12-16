import hashlib
import json

from match import HERE, PROJECTS, read, rows_for, run
from judge import validate
from trial import costs, pipeline, used
from yield_analysis import analyze


def normalized(data):
    return json.loads(json.dumps(data))


def check(arm, champion):
    sizing = read(HERE / f"{arm}-sizing.json")
    group = "champion" if champion else sizing["arm"]
    rows = rows_for(arm, sizing["arm"], champion)
    assert len(rows) == 32
    candidates = [row for row in rows.values() if row["arm"] == "candidate"]
    assert run.size(candidates) == sizing
    for row in candidates:
        if "report" not in row:
            assert "failure" in row
            continue
        report = row["report"]
        pipeline.validate(report)
        if "ideas" in row:
            assert row["ideas"] == run.v2.triple(report)
            assert all(pipeline.eligible(c["check"]) for c in report["ideas"])
            if arm == "fill":
                third = report["ideas"][2]
                assert third["id"] not in report["bad_trips"]
                assert third["decision"]["file"] != "unverified"
                assert third["decision"]["verdict"] == "keeper"
    pairs, queue = run.stage(PROJECTS, rows, [group])
    if champion:
        pairs = [p for p in pairs if p["group"] == group]
        queue = {code: queue[code] for p in pairs for code in p["orders"]}
    folder = HERE / "ratings" / arm / group
    assert pairs == read(folder / "pairs.json")
    if arm == "fill" and not champion:
        votes = read(folder / "partial-verdicts.json")
        assert votes.keys() < queue.keys()
        for code, vote in votes.items():
            validate(code, vote)
        resolved = [p for p in pairs if p["group"] == group and p["orders"].keys() <= votes.keys()]
        complete = {code: votes[code] for pair in resolved for code in pair["orders"]}
        counts = run.score(rows, resolved, complete)[group]
        assert (counts["wins"], counts["losses"], counts["ties"]) == (3, 1, 9)
        print(arm, group, len(resolved), "resolved, partial only")
        return
    votes = read(folder / "verdicts.json")
    assert queue.keys() == votes.keys()
    for code, vote in votes.items():
        validate(code, vote)
    saved = read(folder / "scores.json")
    assert saved["sizing"] == sizing
    if champion:
        assert saved["champion_sha256"] == hashlib.sha256(champion.read_bytes()).hexdigest()
    hurdle = read(run.HERE / "calibration.json")["hurdle"] if champion else None
    result = normalized(run.score(rows, pairs, votes, hurdle))
    assert all(saved[k] == v for k, v in result.items())
    print(arm, group, result[group]["win_rate"], result["arms"]["candidate"]["finish_rate"])


if __name__ == "__main__":
    assert normalized(analyze()) == read(HERE / "analysis.json")
    for candidate in ("pains", "fill"):
        check(candidate, run.HERE / "champion.json")
        check(candidate, None)
    runs = [read(path) for path in (HERE / "runs").glob("*.json")]
    print(costs(runs), "charged", used(runs))
