from collections import Counter
from statistics import mean, median

from experiment import (CURRENT, EFFORT, JUDGE, MODEL, OUT, PILOTS, PROJECTS, TRANSIENT, arms, bench,
                        costs, distinctness, key, pipeline, problem, read, save, schedule, triple)
from stage import build, counts


def group(rows):
    good = [r for r in rows if "failure" not in r]
    slots = sum(r["attempt"] == 1 for r in rows)
    first = sum(r["attempt"] == 1 for r in good)
    return dict(slots=slots, first_pass=first, completed=len(good), missing_slots=slots-len(good),
                attempts=len(rows), replacements=len(rows)-slots, recovered=len(good)-first,
                timeout_stages=Counter(r.get("detail", "unknown") for r in rows if r.get("failure") == "TimeoutError"),
                failures=Counter(r["failure"] for r in rows if "failure" in r),
                product_failures=sum(r["failure"] not in TRANSIENT for r in rows if "failure" in r),
                successes_only=costs(good), **costs(rows))


def checks(rows):
    reports = [r["report"] for r in rows]
    cards = [c for r in reports for c in r["ideas"] + r.get("graveyard", []) +
             ([r["wildcard"]] if "wildcard" in r else [])]
    decisions = [c["decision"] for c in cards]
    initial = [c["check"] for c in cards if "check" in c]
    return dict(pitches=len(cards), dispositions=Counter(d["verdict"] for d in decisions),
                unverified_file=sum(d["file"] == "unverified" for d in decisions),
                round_checks=len(initial), flagged_ungrounded=sum(not c["grounded"] for c in initial),
                crossings=sum(bool(c["crossing"]) for c in initial),
                ranked_dispositions=Counter(c["decision"]["verdict"] for r in reports for c in r["ideas"][:3]))


def validate_run(row, repos):
    arm = row["arm"]
    assert row["model"] == MODEL and row["effort"] == EFFORT
    assert len(row["ideas"]) == 3
    for idea in row["ideas"]:
        bench.pipeline.validate(idea, "idea")
    calls = row["calls"]
    assert all(c["usage"]["input_tokens"] > 0 and c["usage"]["output_tokens"] >= 0 for c in calls)
    if arm in ("trip", "trip-old"):
        report = row["report"]
        assert report["status"] == "complete" and report["problem"] == problem(row["project"])
        if arm == "trip":
            pipeline.validate(report)
            assert row["ideas"] == triple(report)
            assert len(report["dose_paths"]) == 4 and report["dose_mode"] == "adaptive"
            assert 1 <= report["rounds_used"] <= 3
            assert report["usage"]["calls"] == len(calls)
            assert len(calls) == 4 + 5 * report["rounds_used"] + report["usage"]["retries"]
            assert report["usage"]["retries"] == sum(bool(c.get("schema_retry")) for c in calls)
            cards = report["ideas"] + report["graveyard"] + ([report["wildcard"]] if "wildcard" in report else [])
            assert sorted(c["id"] for c in cards) == list(range(1, 8 * report["rounds_used"] + 1))
            repo = repos[row["project"]]
            pipeline.check_files(report["brief"]["fact_sheet"], repo)
            for k in ("check", "decision"):
                pipeline.check_files([c[k] for c in cards], repo)
        else:
            bench.pipeline.validate(report)
            assert len(calls) == 6 and row["ideas"] == [c["idea"] for c in report["ideas"][:3]]
    else:
        n = int(arm.removeprefix("plain-x")) if arm.startswith("plain-x") else 0
        assert len(row.get("pool", [])) == n
        assert [c["access"] for c in calls] == ["none"] * n + ["read"]


def audit(repos):
    sample = read(OUT / "claims.json")
    expected = {path.stem for path in (OUT / "ideas").glob("*-1-trip*.json")}
    assert sample.keys() == expected
    labels = Counter()
    truth = Counter()
    for ident, entry in sample.items():
        run = read(OUT / "ideas" / f"{ident}.json")
        card = run["report"]["ideas"][0]
        assert card["id"] == entry["id"] and card["decision"]["verdict"] == entry["disposition"]
        repo = repos[run["project"]]
        for claim in entry["claims"]:
            assert claim["manual_check"] and claim["evidence"]
            assert claim["sitter"] in {"verified", "unverified", "contradicted"}
            assert claim["truth"] in {"true", "false", "unknown"}
            labels[claim["sitter"]] += 1
            truth[claim["truth"]] += 1
            for cite, text in claim["evidence"].items():
                path, line = cite.rsplit(":", 1)
                source = (repo / path).resolve()
                assert source.is_relative_to(repo) and int(line) > 0
                assert source.read_text().splitlines()[int(line) - 1].strip() == text
    return dict(pitches=len(sample), claims=truth.total(), truth=truth, evidence=labels)


def main():
    options = arms()
    repos = {p: bench.checkout(p) for p in PROJECTS}
    for folder in (OUT, JUDGE):
        for path in folder.rglob("*.json"):
            bench.check_public(path.read_text())
    attempts = {}
    for folder in ("pilot", "ideas", "failures"):
        for path in (OUT / folder).glob("*.json"):
            row = read(path)
            ident = key(row["project"], row["block"], row["arm"])
            suffix = ""
            if folder == "failures":
                assert "failure" in row
                suffix = f"-{row['attempt']}"
            else:
                assert folder == ("ideas" if row["block"] else "pilot")
                validate_run(row, repos)
            assert path.stem == ident + suffix
            attempts.setdefault(ident, []).append(row)
    expected = {key(*job) for job in schedule()} | {key(p, 0, "trip") for p in PILOTS}
    assert attempts.keys() == expected, expected - attempts.keys()
    for slot in attempts.values():
        slot.sort(key=lambda r: r["attempt"])
        assert [r["attempt"] for r in slot] in ([1], [1, 2])
        if len(slot) > 1:
            assert slot[0]["failure"] in TRANSIENT
    pairs, queue, excluded = build(options)
    assert pairs == read(JUDGE / "key.json") and excluded == read(JUDGE / "excluded.json")
    assert {p.name for p in (JUDGE / "queue").iterdir()} == {f"{code}.json" for code in queue}
    for code, item in queue.items():
        assert item == read(JUDGE / "queue" / f"{code}.json")
    rows = [r for runs in attempts.values() for r in runs]
    result = dict(runner=CURRENT, old_runner=bench.RUNNER, model=MODEL, effort=EFFORT,
                  pilot=group([r for r in rows if not r["block"]]), generation={}, spot_checks=audit(repos),
                  all_attempts=costs(rows), queue=counts(pairs), excluded=len(excluded))
    for arm in options:
        runs = [r for r in rows if r["block"] and r["arm"] == arm]
        good = [r for r in runs if "failure" not in r]
        stats = group(runs)
        if good:
            stats.update(median_calls=median(len(r["calls"]) for r in good),
                         mean_jaccard_distance=mean(distinctness(r) for r in good))
        if arm.startswith("trip"):
            stats["sitter"] = checks(good)
        if arm == "trip":
            stats["by_project"] = Counter(r["project"] for r in good)
            stats["rounds"] = Counter(r["report"]["rounds_used"] for r in good)
            stats["schema_retries"] = sum(bool(c.get("schema_retry")) for r in runs for c in r["calls"])
        result["generation"][arm] = stats
    save(OUT / "costs.json", result)
    print(result["all_attempts"], result["queue"])


if __name__ == "__main__":
    main()
