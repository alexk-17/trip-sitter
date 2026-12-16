import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, correlation

HERE = Path(__file__).resolve().parent
CODING = HERE.parent / "coding-v2"
JUDGE = CODING / "judge"
REPETITION = re.compile(r"overlap|near[- ](?:duplicate|redundant|variant)|variants? of|same (?:thing|mechanism)|barely distinct|collapse into|truncation variants|throttling variants|sampling variants|suppression variants")


def read(path):
    return json.loads(path.read_text())


def votes():
    by_pool = defaultdict(list)
    swaps = Counter()
    for code, pair in read(JUDGE / "key.json").items():
        if pair["control"] or "trip" not in [pair[s]["arm"] for s in "XY"]:
            continue
        side, other = ("X", "Y") if pair["X"]["arm"] == "trip" else ("Y", "X")
        verdict = read(JUDGE / "verdicts" / f"{code}.json")
        outcome = {side: "win", other: "loss", "tie": "tie"}[verdict["winner"]]
        if pair["reverse_of"]:
            swaps[outcome] += 1
            continue
        ident = f'{pair["project"]}-{pair[side]["block"]}-trip'
        row = read(CODING / "results/ideas" / f"{ident}.json")
        assert row["ideas"] == read(JUDGE / "queue" / f"{code}.json")[side]
        scores = verdict["scores"]
        by_pool[ident].append(dict(
            code=code, opponent=pair[other]["arm"], outcome=outcome,
            judge_usefulness=scores[side]["usefulness"],
            lower_usefulness=scores[side]["usefulness"] < scores[other]["usefulness"],
            lower_feasibility=scores[side]["feasibility"] < scores[other]["feasibility"],
            repetition=bool(REPETITION.search(verdict["reason"].lower()))))
    return by_pool, swaps


def tally(counts, outcomes):
    for vote in outcomes:
        counts[vote["outcome"]] += 1
        if vote["outcome"] == "loss":
            for key in ("lower_usefulness", "lower_feasibility", "repetition"):
                counts[key] += int(vote[key])


def analyze():
    by_pool, swaps = votes()
    summaries = defaultdict(lambda: defaultdict(Counter))
    pools = {}
    paths = sorted((CODING / "results/ideas").glob("*-trip.json"))
    paths += sorted((CODING / "results/failures").glob("*-trip-*.json"))
    paths += sorted((HERE.parent / "reliability/results/failures").glob("*.json"))
    for path in paths:
        report = read(path)["report"]
        outcomes = by_pool.get(path.stem, [])
        cards = report["ideas"] + report.get("graveyard", [])
        if report.get("wildcard"):
            cards.append(report["wildcard"])
        assert sorted(c["id"] for c in cards) == list(range(1, report["rounds_used"] * 8 + 1))
        ranked = [c for c in report["ideas"] if c.get("decision", {}).get("verdict") == "keeper"]
        if outcomes:
            assert len(ranked) == 3
        eligible = [c for c in cards if c["check"]["grounded"] and not c["check"]["crossing"]
                    and c["check"]["file"] != "unverified"]
        info = dict(keepers=[c["id"] for c in ranked], votes=outcomes, pitches=len(cards),
                    eligible=len(eligible), best_check=max(c["check"]["usefulness"] for c in eligible),
                    useful_four=sum(c["check"]["usefulness"] >= 4 for c in eligible),
                    first_usefulness=ranked[0]["decision"]["usefulness"] if ranked else None)
        if outcomes:
            info["keeper_mean"] = mean(c["decision"]["usefulness"] for c in ranked)
            info["judge_mean"] = mean(v["judge_usefulness"] for v in outcomes)
        pools[path.stem] = info
        for card in cards:
            op, round_no = card["operator"], card["round"]
            dose = report["dose_paths"][op][round_no - 1]["dose"]
            for field, value in (("operator", op), ("round", round_no), ("dose", dose)):
                counts = summaries[field][value]
                counts["all"] += 1
                counts["eligible"] += int(card in eligible)
                if not ranked:
                    continue
                counts["pitches"] += 1
                if card not in ranked:
                    continue
                counts["keepers"] += 1
                if outcomes:
                    counts["judged_keepers"] += 1
                    tally(counts, [v for v in outcomes if v["opponent"] == "plain-x18"])
                    if card == ranked[0]:
                        tally(summaries["first_" + field][value], outcomes)
    total = Counter()
    for outcomes in by_pool.values():
        tally(total, outcomes)
        for vote in outcomes:
            tally(summaries["opponent"][vote["opponent"]], [vote])
    judged = [p for p in pools.values() if p["votes"]]
    sitter = [p["keeper_mean"] for p in judged]
    judge = [p["judge_mean"] for p in judged]
    agreement = dict(sitter=mean(sitter), judge=mean(judge),
                     mean_gap=mean(sitter) - mean(judge),
                     correlation=correlation(sitter, judge) if len(set(sitter)) > 1 else None,
                     higher=sum(a > b for a, b in zip(sitter, judge)),
                     equal=sum(a == b for a, b in zip(sitter, judge)),
                     within_half=sum(abs(a - b) <= .5 for a, b in zip(sitter, judge)))
    return dict(summaries=summaries, pools=pools, primary=total, swaps=swaps, agreement=agreement)


if __name__ == "__main__":
    result = analyze()
    (HERE / "analysis.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["summaries"]))
    print(result["primary"], result["swaps"])
    pools = list(result["pools"].values())
    for key in ("best_check", "first_usefulness", "useful_four"):
        print(key, Counter(p[key] for p in pools))
    print(sum(p["pitches"] for p in pools), sum(p["eligible"] for p in pools))
    print([v["code"] for p in pools for v in p["votes"] if v["outcome"] == "loss" and not v["repetition"]])
