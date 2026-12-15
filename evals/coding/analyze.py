import math
import random
import re
from itertools import combinations
from collections import Counter, defaultdict
from statistics import mean, median

from bench import ARMS, EFFORT, MODEL, OUT, PROJECTS, RUNNER, key, read, save
from pairs import JUDGE


def fit(points):
    log_odds = {"trip": 0}
    for arm in ARMS[:-1]:
        won, total = points[arm]
        if not total:
            raise ValueError(f"no comparisons for {arm}")
        log_odds[arm] = 400 * math.log10((won + 0.5) / (total - won + 0.5))
    center = mean(log_odds.values())
    return {a: round(1500 + s - center, 2) for a, s in log_odds.items()}


def compare(pairs, verdicts):
    scores = defaultdict(lambda: defaultdict(Counter))
    counts = {"control": Counter(), "cross": Counter()}
    for code, pair in pairs.items():
        winner = verdicts[code]["winner"]
        if winner not in ("X", "Y", "tie"):
            raise ValueError(code)
        group = counts["control" if pair["control"] else "cross"]
        group[winner] += 1
        if original := pair["reverse_of"]:
            first = verdicts[original]["winner"]
            group["swaps"] += 1
            if first != "tie":
                group["decisive_first"] += 1
            if winner == first == "tie":
                group["repeat_tie"] += 1
            elif "tie" in (winner, first):
                group["one_tie"] += 1
            elif winner != first:
                group["repeat_winner"] += 1
            else:
                group["reversal"] += 1
        elif not pair["control"]:
            side = "Y" if pair["X"]["arm"] == "trip" else "X"
            arm = pair[side]["arm"]
            scores[pair["project"]][arm]["tie" if winner == "tie" else
                                         "win" if winner == side else "loss"] += 1

    def aggregate(names):
        return {a: sum((scores[n][a] for n in names), Counter()) for a in ARMS[:-1]}

    def estimate(names):
        return fit({arm: (c["win"] + c["tie"] / 2, c.total())
                    for arm, c in aggregate(names).items()})

    projects = list(scores)
    elo = estimate(projects)
    rng = random.Random(725)
    samples = [estimate(rng.choices(projects, k=len(projects))) for _ in range(2000)]
    intervals = {}
    for arm, rating in elo.items():
        values = sorted(sample[arm] for sample in samples)
        intervals[arm] = dict(elo=rating, lower=values[49], upper=values[1949])
    for c in counts.values():
        c["first_fraction_decisive"] = c["X"] / (c["X"] + c["Y"]) if c["X"] + c["Y"] else None
        c["agreement"] = c["repeat_winner"] / c["decisive_first"] if c["decisive_first"] else None
    return dict(elo=intervals, against_trip=aggregate(projects), position=counts, per_project=scores)


def records(folder):
    return [read(path) for path in sorted((OUT / folder).glob("*.json"))]


def costs(rows):
    calls = [c for r in rows for c in r["calls"]]
    totals = Counter()
    for call in calls:
        totals.update(call.get("usage", {}))
    return dict(calls=len(calls), missing_usage=sum("usage" not in c for c in calls),
                tokens=totals["input_tokens"] + totals["output_tokens"], usage=totals)


def guard(trips):
    per_run = {}
    labels = Counter()
    manual = 0
    for run in trips:
        name = f"{run['project']}-{run['block']}"
        claims = read(OUT / "claims" / f"{name}.json")["claims"]
        decisions = {card["id"]: card["decision"] for card in run["report"]["ideas"]}
        c = dict(total=len(claims), false=0, caught=0, leaked=0, wrongly_killed=0,
                 false_killed=0, false_wildcard=0, true=0, unknown=0)
        for claim in claims:
            labels[claim["sitter"]] += 1
            manual += bool(claim.get("manual_check"))
            verdict = decisions[claim["id"]]["verdict"]
            evidence = claim["sitter"]
            if evidence not in ("verified", "contradicted", "unverified"):
                raise ValueError(name)
            c[claim["truth"]] += 1
            if claim["truth"] == "false":
                c["caught"] += evidence == "contradicted"
                c["leaked"] += verdict == "keeper"
                c["false_killed"] += verdict == "kill"
                c["false_wildcard"] += verdict == "wildcard"
            elif claim.get("wrongly_killed"):
                assert claim["truth"] == "true" and verdict == "kill"
                c["wrongly_killed"] += 1
        per_run[name] = c
    stats = {}
    for metric in next(iter(per_run.values())):
        values = [c[metric] for c in per_run.values()]
        stats[metric] = dict(total=sum(values), median=median(values), range=[min(values), max(values)])
    partial = [c for r in records("partial_claims") for c in r["claims"]]
    return dict(stats=stats, runs=per_run, evidence=labels, manual_checks=manual,
                partial_without_decision=Counter(c["truth"] for c in partial))


REPETITION = re.compile(
    r"\b(variants?|overlap\w*|same|near-identical|repeat\w*|twice|three ways|one trace)\b", re.I)


def distinctness(row):
    tokens = [set(re.findall("[a-z0-9]+", (a["title"] + " " + a["pitch"]).lower()))
              for a in row["ideas"]]
    return mean(1 - len(a & b) / len(a | b) for a, b in combinations(tokens, 2))


def diagnostics(ideas, rows, verdicts):
    values = {arm: defaultdict(list) for arm in ARMS}
    mentions = Counter()
    for row in rows:
        if not row["primary"]:
            continue
        verdict = verdicts[row["pair_id"]]
        for side in ("X", "Y"):
            for dim, value in verdict["scores"][side].items():
                values[row[side]["arm"]][dim].append(value)
        for clause in verdict["reason"].split(";"):
            side = clause.strip()[:1]
            if side in {"X", "Y"} and REPETITION.search(clause):
                mentions[row[side]["arm"]] += 1
    return {arm: dict(
        presentations=len(values[arm]["novelty"]),
        repetition_mentions=mentions[arm],
        mean_jaccard_distance=mean(distinctness(r) for r in ideas if r["arm"] == arm),
        medians={k: median(v) for k, v in values[arm].items()},
        means={k: mean(v) for k, v in values[arm].items()}) for arm in ARMS}


def main():
    ideas = records("ideas")
    expected = {key(p, i, a) for p in PROJECTS for i in range(1, 6) for a in ARMS}
    if {key(r["project"], r["block"], r["arm"]) for r in ideas} != expected:
        raise ValueError("missing arm runs")
    failures = records("failures")
    trips = [row for row in ideas if row["arm"] == "trip"]
    builds = records("builds")
    summary = dict(runner=RUNNER, model=MODEL, effort=EFFORT, generation={}, builds={}, failures=Counter(
        f["failure"] for f in failures), guardrail=guard(trips))
    for arm in ARMS:
        rows = [row for row in ideas + failures if row["arm"] == arm]
        complete = [r for r in rows if "failure" not in r]
        summary["generation"][arm] = dict(completed=len(complete), attempts=len(rows),
                                          successes_only=costs(complete), **costs(rows))
    for arm in ("plain", "trip"):
        rows = [r for r in builds if r["arm"] == arm]
        summary["builds"][arm] = dict(passed=sum(r["passed"] for r in rows), attempts=len(rows),
                                     rate=mean(r["passed"] for r in rows), **costs(rows))
    summary["killed_fillers"] = sum(t["report"]["ideas"][2]["decision"]["verdict"] == "kill"
                                    for t in trips)
    pairs = read(JUDGE / "key.json")
    verdicts = {path.stem: read(path) for path in (JUDGE / "verdicts").glob("*.json")}
    summary["judge"] = dict(received=len(verdicts), expected=len(pairs),
                            model="Claude Sonnet 5.5", mode="separate blinded session")
    if verdicts.keys() == pairs.keys():
        summary["judge"].update(compare(pairs, verdicts))
        rows = []
        for code, pair in pairs.items():
            winner = verdicts[code]["winner"]
            rows.append(dict(pair_id=code, **pair, winner=winner,
                             selected=pair.get(winner), primary=not (pair["control"] or pair["reverse_of"])))
        summary["judge"]["diagnostics"] = diagnostics(ideas, rows, verdicts)
        save(OUT / "verdicts.json", rows)
    save(OUT / "summary.json", summary)


if __name__ == "__main__":
    main()
