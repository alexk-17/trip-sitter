import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPPONENTS = ("plain", "plain-x5")


def decode(folder):
    pairs = json.loads((folder / "key.json").read_text())
    files = {p.stem: p for p in (folder / "verdicts").glob("*.json")}
    if len(pairs) != 108 or files.keys() != pairs.keys():
        raise ValueError(f"{folder.name} needs exactly one verdict per presentation")
    votes = {}
    for code, path in files.items():
        row = json.loads(path.read_text())
        if row.get("pair_id", code) != code or row.get("winner") not in ("X", "Y", "tie"):
            raise ValueError(path)
        votes[code] = row["winner"]
    return compare(pairs, votes)


def intervals(scores):
    projects = sorted(scores)

    def fit(sample):
        values = {"trip": 0}
        for arm in OPPONENTS:
            wins = sum(scores[p][arm]["win"] + scores[p][arm]["tie"] / 2 for p in sample)
            values[arm] = 400 * math.log10((40.5 - wins) / (wins + 0.5))
        shift = 1500 - sum(values.values()) / 3
        return {arm: v + shift for arm, v in values.items()}

    rng = random.Random(725)
    draws = [fit(rng.choices(projects, k=len(projects))) for _ in range(2000)]
    result = {}
    for arm, value in fit(projects).items():
        values = sorted(d[arm] for d in draws)
        result[arm] = dict(elo=value, lower=values[49], upper=values[1949])
    return result


def compare(pairs, votes):
    scores = defaultdict(lambda: defaultdict(Counter))
    position = {g: Counter(X=0, Y=0, tie=0, initial_X=0, initial_Y=0, initial_tie=0,
                           decisive_first=0, repeat_winner=0,
                           repeat_tie=0, one_tie=0, reversal=0) for g in ("control", "cross")}
    for code, pair in pairs.items():
        winner = votes[code]
        counts = position["control" if pair["control"] else "cross"]
        counts[winner] += 1
        if original := pair["reverse_of"]:
            first = votes[original]
            counts["decisive_first"] += first != "tie"
            if first == winner == "tie":
                counts["repeat_tie"] += 1
            elif "tie" in (first, winner):
                counts["one_tie"] += 1
            else:
                counts["repeat_winner" if first != winner else "reversal"] += 1
            continue
        counts[f"initial_{winner}"] += 1
        if not pair["control"]:
            side = "X" if pair["X"]["arm"] == "trip" else "Y"
            arm = pair["Y" if side == "X" else "X"]["arm"]
            scores[pair["project"]][arm]["tie" if winner == "tie" else
                                          "win" if side == winner else "loss"] += 1
    for counts in position.values():
        n = counts["X"] + counts["Y"]
        counts["x_share_decisive"] = counts["X"] / n if n else None
    control = position["control"]
    passed = 2 * control["repeat_winner"] > control["decisive_first"]
    if len(scores) != 8 or any(sum(s[a].values()) != 5 for s in scores.values() for a in OPPONENTS):
        raise ValueError("expected five blocks per opponent per project")
    elo = intervals(scores)
    results = {}
    for arm in OPPONENTS:
        total = sum((s[arm] for s in scores.values()), Counter())
        points = total["win"] + total["tie"] / 2
        conclusion = "inconclusive"
        if passed and points >= 20 and total["win"]:
            conclusion = "setup explains the sweep"
        elif passed and elo[arm]["lower"] > elo["trip"]["upper"]:
            conclusion = "trip is weaker"
        results[arm] = dict(wins=total["win"], ties=total["tie"], losses=total["loss"],
                            points=points, conclusion=conclusion,
                            trip_interval_above=elo["trip"]["lower"] > elo[arm]["upper"])
    return dict(trip_against=results, noise_check_passed=passed, position=position, elo=elo)


def analyze(root):
    queues = {name: decode(root / name) for name in ("A", "B")}
    outcomes = {name: {r["conclusion"] for r in q["trip_against"].values()}
                for name, q in queues.items()}
    recovered = [name for name, labels in outcomes.items() if labels == {"setup explains the sweep"}]
    persistent = all(labels == {"trip is weaker"} for labels in outcomes.values())
    return dict(setup_explains_in=recovered, persistent_weakness=persistent, queues=queues)


if __name__ == "__main__":
    print(json.dumps(analyze(HERE), indent=2))
