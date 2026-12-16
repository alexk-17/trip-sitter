import random
from collections import Counter, defaultdict
from statistics import mean, median

from generate import attempts, costs, infrastructure, spend, v2


def summarize(rows):
    valid = [r for r in rows if "ideas" in r]
    distances = []
    for row in valid:
        try:
            distances.append(v2.distinctness(row))
        except ZeroDivisionError:
            continue
    runs = list(attempts(rows))
    return dict(**costs(runs), median_tokens=median(map(spend, rows)),
                finished=len(valid), slots=len(rows), attempts=len(runs), finish_rate=len(valid) / len(rows),
                infrastructure_failures=sum(map(infrastructure, runs)),
                skill_failures=sum("failure" in r and not infrastructure(r) for r in runs),
                failures=Counter(r["failure"] for r in rows if "failure" in r),
                wording_distance=mean(distances) if distances else None)


def interval(by_problem, null=False):
    rng = random.Random(725)
    clusters = list(by_problem.values())
    draws = []
    for _ in range(2000):
        sample = rng.choices(clusters, k=len(clusters))
        values = []
        for group in sample:
            side = rng.randrange(2) if null else 0
            if null:
                values.extend((points[side] - points[1 - side]) / 2 for points in group)
            else:
                values.extend(points[0] for points in group)
        draws.append(mean(values))
    draws.sort()
    if null:
        return sorted(abs(x) for x in draws)[1899]
    return [draws[49], draws[1949]]


def comparison(pairs, verdicts, rows, calibrate=False):
    totals, positions = Counter(), Counter()
    scores = [defaultdict(list), defaultdict(list)]
    by_problem = defaultdict(list)
    judged = defaultdict(list)
    for pair in pairs:
        left, right = rows[pair["left"]], rows[pair["right"]]
        if "failure" in left or "failure" in right:
            points = (int("failure" not in left), int("failure" not in right))
            positions["automatic"] += 1
        else:
            votes = []
            if len(pair["orders"]) != 2:
                raise ValueError("both orders required")
            for code, side in pair["orders"].items():
                row = verdicts[code]
                winner = row["winner"]
                positions[winner] += 1
                votes.append(0 if winner == "tie" else 1 if winner == side else -1)
                for label in ("X", "Y"):
                    for dim, value in row["scores"][label].items():
                        scores[label != side][dim].append(value)
            if votes[0]:
                positions["decisive_first"] += 1
                positions["repeat_winner"] += votes[0] == votes[1]
            positions["reversal"] += votes[0] * votes[1] == -1
            positions["one_tie"] += votes.count(0) == 1
            positions["double_tie"] += votes.count(0) == 2
            net = sum(votes)
            points = (1, 0) if net > 0 else (0, 1) if net < 0 else (.5, .5)
            judged[pair["project"]].append(points)
        by_problem[pair["project"]].append(points)
        totals["wins"] += points[0] == 1
        totals["losses"] += points[0] == 0
        totals["both_failed"] += points == (0, 0)
        totals["ties"] += points[0] == .5
    positions["agreement"] = (positions["repeat_winner"] / positions["decisive_first"]
                              if positions["decisive_first"] else None)
    result = dict(**totals, judged=len(pairs) - positions["automatic"],
                  win_rate=(totals["wins"] + .5 * totals["ties"]) / len(pairs),
                  interval=interval(by_problem), by_problem=by_problem, positions=positions,
                  dimensions=[{d: mean(v) for d, v in side.items()} for side in scores])
    if calibrate and judged:
        width = interval(judged, null=True)
        result.update(noise_width=width, hurdle=.5 + width, noise_problems=len(judged),
                      low_coverage=result["judged"] < 12)
    return result


def accepts(result, finish_rate, hurdle):
    return (finish_rate >= .9 and result["wins"] > result["losses"] - result["both_failed"]
            and result["interval"][0] > hurdle)


def score(rows, pairs, verdicts, hurdle=None, calibrate=False):
    if {k for pair in pairs for k in pair["orders"]} != verdicts.keys():
        raise ValueError("incomplete or unexpected verdicts")
    arms = defaultdict(list)
    groups = defaultdict(list)
    for row in rows.values():
        arms[row["arm"]].append(row)
    for pair in pairs:
        groups[pair["group"]].append(pair)
    result = dict(arms={arm: summarize(items) for arm, items in arms.items()},
                  codex=costs(attempts(r for r in rows.values() if not r.get("reused"))))
    for group, items in groups.items():
        result[group] = comparison(items, verdicts, rows, calibrate and group == "champion")
    if "champion" in groups and not calibrate:
        result["hurdle"] = hurdle
        result["accept"] = None if hurdle is None else accepts(
            result["champion"], result["arms"]["candidate"]["finish_rate"], hurdle)
    return result
