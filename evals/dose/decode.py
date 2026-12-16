from collections import Counter, defaultdict
from statistics import mean

from generate import PLAIN, read, save
from stage import JUDGE


def preference(counts):
    n = counts.total()
    return dict(n=n, wins=counts["win"], ties=counts["tie"], losses=counts["loss"],
                win_rate=counts["win"] / n, half_tie_rate=(counts["win"] + counts["tie"] / 2) / n)


def decode(folder):
    key = read(folder / "key.json")
    verdicts = {p.stem: read(p) for p in (folder / "verdicts").glob("*.json")}
    if not verdicts:
        return None
    if verdicts.keys() != key.keys():
        raise ValueError("incomplete verdicts")
    counts = defaultdict(Counter)
    projects = defaultdict(lambda: defaultdict(Counter))
    scores = defaultdict(lambda: defaultdict(list))
    positions = {"cross": Counter(), "control": Counter()}
    rows = []
    for code, pair in key.items():
        verdict = verdicts[code]
        winner = verdict["winner"]
        if winner not in ("X", "Y", "tie"):
            raise ValueError(code)
        primary = not (pair["control"] or pair["reverse_of"])
        rows.append(dict(pair_id=code, **pair, winner=winner, selected=pair.get(winner), primary=primary))
        group = positions["control" if pair["control"] else "cross"]
        group[winner] += 1
        if reverse := pair["reverse_of"]:
            first = verdicts[reverse]["winner"]
            if first != "tie":
                group["decisive_first"] += 1
            if first == winner == "tie":
                group["repeat_tie"] += 1
            elif "tie" in (winner, first):
                group["one_tie"] += 1
            elif first == winner:
                group["reversal"] += 1
            else:
                group["repeat_winner"] += 1
        if primary:
            for side in ("X", "Y"):
                arm = pair[side]["arm"]
                outcome = "tie" if winner == "tie" else "win" if winner == side else "loss"
                counts[arm][outcome] += 1
                projects[arm][pair["project"]][outcome] += 1
                for metric in ("novelty", "usefulness", "feasibility"):
                    value = verdict["scores"][side][metric]
                    if type(value) is not int or not 1 <= value <= 5:
                        raise ValueError(code)
                    scores[arm][metric].append(value)
    save(folder / "decoded.json", rows)
    arms = {a: dict(preference=preference(c), by_project={p: preference(v) for p, v in projects[a].items()},
                    means={k: mean(v) for k, v in scores[a].items()}) for a, c in counts.items()}
    return dict(model="Claude Sonnet 5.5", mode="fresh context per file", presentations=len(rows),
                primary=counts[PLAIN].total(), position=positions, arms=arms)


def attach(coding):
    judge = decode(JUDGE)
    coding["judge"] = judge
    if judge:
        for arm, comparison in judge["arms"].items():
            record = coding["arms"][arm]
            record["novelty"]["judge_novelty"] = comparison["means"]["novelty"]
            record["quality"].update(preference=comparison["preference"],
                                     usefulness=comparison["means"]["usefulness"],
                                     feasibility=comparison["means"]["feasibility"])
    coding["historical_judge"] = decode(JUDGE / "historical")
