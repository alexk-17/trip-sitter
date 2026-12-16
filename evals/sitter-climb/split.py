import json
import random
from collections import Counter
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVALS = HERE.parent
SEED = 375


def freeze():
    rng = random.Random(SEED)
    coding = EVALS / "coding-v2/results"
    completed = sorted(coding.glob("ideas/*-trip.json"))
    shortlist = EVALS / "reliability/results/failures/string-width-2.json"
    pools = []

    def add(path):
        row = json.loads(path.read_text())
        report = row["report"]
        status = report.get("stopped_at")
        pools.append(dict(project=row["project"], path=str(path.relative_to(EVALS)),
                          source=f"timeout-{status}" if status else
                          "shortlist" if path == shortlist else "completed"))

    for path in completed + [shortlist]:
        add(path)
    for name in sorted({p["project"] for p in pools}):
        choices = sorted(coding.glob(f"failures/{name}-*-trip-*.json"))
        rng.shuffle(choices)
        eligible = [(json.loads(path.read_text())["report"].get("stopped_at"), path)
                    for path in choices]
        ordered = [path for step in ("integration", "sitter") for stage, path in eligible if stage == step]
        for path in ordered[:1 if name == "string-width" else 2]:
            add(path)
    counts = Counter(p["project"] for p in pools)
    pairs = [pair for pair in combinations(sorted(counts), 2) if sum(counts[k] for k in pair) == 8]
    test = rng.choice(pairs)
    return dict(seed=SEED, dev=[p for p in pools if p["project"] not in test],
                held_out=[p for p in pools if p["project"] in test])


if __name__ == "__main__":
    print(json.dumps(freeze(), indent=2))
