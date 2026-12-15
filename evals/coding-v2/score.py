import math
import random
from collections import Counter
from statistics import mean, median

from experiment import JUDGE, OUT, PROJECTS, arms, read, save
from stage import matchups


def fit(points, options):
    edges = {edge: (c["win"] + c["tie"] / 2 + 0.5, c["loss"] + c["tie"] / 2 + 0.5)
             for edge, c in points.items() if c.total()}
    cycle = [("trip", "trip-old"), ("trip-old", "plain"), ("trip", "plain")]
    if all(edge in edges for edge in cycle):
        # The three fitted win counts around a cycle differ from observations by one common flow.
        a, b, c = cycle
        directed = [edges[a], edges[b], edges[c][::-1]]
        lo, hi = -min(w for w, l in directed), min(l for w, l in directed)
        for _ in range(48):
            delta = (lo + hi) / 2
            if math.prod(w + delta for w, l in directed) > math.prod(l - delta for w, l in directed):
                hi = delta
            else:
                lo = delta
        for edge, sign in zip(cycle, [1, 1, -1]):
            w, l = edges[edge]
            edges[edge] = w + sign * delta, l - sign * delta
    ratings = {"trip": 0}
    for _ in range(len(options)):
        for (a, b), (w, l) in edges.items():
            gap = 400 * math.log10(w / l)
            if a in ratings:
                ratings.setdefault(b, ratings[a] - gap)
            elif b in ratings:
                ratings.setdefault(a, ratings[b] + gap)
        if ratings.keys() == set(options):
            center = mean(ratings.values())
            return {arm: round(ratings[arm] - center + 1500, 2) for arm in options}
    raise ValueError("disconnected comparisons")


def validate(code, row):
    if row["pair_id"] != code or row["winner"] not in ("X", "Y", "tie") or not row["reason"].strip():
        raise ValueError(code)
    for side in ("X", "Y"):
        scores = row["scores"][side]
        if set(scores) != {"novelty", "usefulness", "feasibility"} or any(
                type(x) is not int or not 1 <= x <= 5 for x in scores.values()):
            raise ValueError(code)


def compare(pairs, verdicts, options, samples=2000):
    if pairs.keys() != verdicts.keys():
        raise ValueError("verdicts must cover the staged queue exactly")
    edges = matchups(options)
    by_project = {p: {edge: Counter() for edge in edges} for p in PROJECTS}
    positions = {group: Counter() for group in ("primary", "cross", "control")}
    dimensions = {arm: [] for arm in options}
    for code, pair in pairs.items():
        row = verdicts[code]
        validate(code, row)
        winner = row["winner"]
        group = positions["control" if pair["control"] else "cross"]
        group[winner] += 1
        if original := pair["reverse_of"]:
            first = verdicts[original]["winner"]
            group["swaps"] += 1
            group["decisive_first"] += first != "tie"
            if first == winner == "tie":
                group["repeat_tie"] += 1
            elif "tie" in (first, winner):
                group["one_tie"] += 1
            else:
                group["repeat_winner" if winner != first else "reversal"] += 1
        elif not pair["control"]:
            positions["primary"][winner] += 1
            for side in ("X", "Y"):
                dimensions[pair[side]["arm"]].append(row["scores"][side])
            edge = pair["X"]["arm"], pair["Y"]["arm"]
            side = "X"
            if edge not in edges:
                edge, side = edge[::-1], "Y"
            result = "tie" if winner == "tie" else "win" if side == winner else "loss"
            by_project[pair["project"]][edge][result] += 1
    for c in positions.values():
        decisive = c["X"] + c["Y"]
        c["first_fraction_decisive"] = c["X"] / decisive if decisive else None
        c["agreement"] = c["repeat_winner"] / c["decisive_first"] if c["decisive_first"] else None
    agreement = positions["control"]["agreement"]
    clears = agreement is not None and agreement > .5

    def aggregate(names):
        return {edge: sum((by_project[p][edge] for p in names), Counter()) for edge in edges}

    def display(points):
        return {f"{a} vs {b}": c for (a, b), c in points.items()}

    projects = list(PROJECTS)
    total = aggregate(projects)
    summary = dict(position=positions, noise_floor_passed=clears, direct=display(total),
                   per_project={p: display(v) for p, v in by_project.items()},
                   score_medians={a: {d: median(r[d] for r in rows) for d in rows[0]}
                                  for a, rows in dimensions.items() if rows})
    try:
        for p in projects:
            fit(by_project[p], options)
    except ValueError:
        return dict(summary, withheld="disconnected project")
    rng = random.Random(725)
    draws = [fit(aggregate(rng.choices(projects, k=len(projects))), options) for _ in range(samples)]
    intervals = {}
    for arm, value in fit(total, options).items():
        values = sorted(d[arm] for d in draws)
        intervals[arm] = dict(elo=value, lower=values[math.ceil(samples * .025) - 1],
                              upper=values[math.ceil(samples * .975) - 1])

    def decision(a, b):
        if not clears:
            return "withheld"
        if intervals[a]["lower"] > intervals[b]["upper"]:
            return "win"
        if intervals[a]["upper"] < intervals[b]["lower"]:
            return "loss"
        return "no measurable difference"

    return dict(summary, elo=intervals, decisions=display({e: decision(*e) for e in edges}))


if __name__ == "__main__":
    pairs = read(JUDGE / "key.json")
    verdicts = {p.stem: read(p) for p in (JUDGE / "verdicts").glob("*.json")}
    save(OUT / "scores.json", compare(pairs, verdicts, arms()))
