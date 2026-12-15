import random
from collections import Counter

from experiment import JUDGE, OUT, PROJECTS, RUBRIC, arms, key, problem, read, save


def matchups(options):
    return [("trip", a) for a in options if a != "trip"] + [("trip-old", "plain")]


def schedule(options):
    rng = random.Random(375)
    pairs = {}

    def add(name, sides, control=False, reverse_of=None):
        code = f"{rng.getrandbits(64):016x}"
        pairs[code] = dict(project=name, X=sides[0], Y=sides[1], control=control, reverse_of=reverse_of)
        return code

    extra = rng.sample(list(PROJECTS), 6)
    for name in PROJECTS:
        swaps = rng.sample(range(25), 3 + (name in extra))
        cross = [((a, b), (other, b)) for b in range(1, 6) for a, other in matchups(options)]
        for i, pair in enumerate([*cross, (("plain", 1), ("plain", 2))]):
            sides = [dict(arm=arm, block=block) for arm, block in rng.sample(pair, 2)]
            control = i == len(cross)
            code = add(name, sides, control)
            if i in swaps or control:
                add(name, sides[::-1], control, code)
    return pairs


def build(options):
    ideas = {path.stem: read(path)["ideas"] for path in (OUT / "ideas").glob("*.json")}
    pairs, queue, excluded = {}, {}, {}
    for code, pair in schedule(options).items():
        name = pair["project"]
        ids = {s: key(name, **pair[s]) for s in ("X", "Y")}
        missing = [i for i in ids.values() if i not in ideas]
        if missing:
            excluded[code] = missing
            continue
        pairs[code] = pair
        queue[code] = dict(problem=problem(name), rubric=RUBRIC, X=ideas[ids["X"]], Y=ideas[ids["Y"]])
    return pairs, queue, excluded


def counts(pairs):
    return Counter("control" if p["control"] else "swap" if p["reverse_of"] else "primary"
                   for p in pairs.values())


if __name__ == "__main__":
    pairs, queue, excluded = build(arms())
    for code, item in queue.items():
        save(JUDGE / "queue" / f"{code}.json", item)
    save(JUDGE / "key.json", pairs)
    save(JUDGE / "excluded.json", excluded)
    print(counts(pairs), len(queue), "staged,", len(excluded), "missing")
