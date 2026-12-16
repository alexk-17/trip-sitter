import random

from generate import BLOCKS, DOSES, HERE, PLAIN, PROJECTS, path_for, problem, read, save
from pairs import RUBRIC

JUDGE = HERE / "judge"


def schedule():
    rng = random.Random(1375)
    for name in PROJECTS:
        swaps = rng.sample(range(20), 3)
        cross = [((arm, b), (PLAIN, b)) for b in BLOCKS for arm in DOSES]
        for i, matchup in enumerate([*cross, ((PLAIN, 1), (PLAIN, 2))]):
            x, y = [dict(arm=a, block=b) for a, b in rng.sample(matchup, 2)]
            control = i == len(cross)
            code = f"{rng.getrandbits(64):016x}"
            yield code, dict(project=name, X=x, Y=y, control=control, reverse_of=None)
            if i in swaps or control:
                yield f"{rng.getrandbits(64):016x}", dict(project=name, X=y, Y=x, control=control, reverse_of=code)


def historical():
    rng = random.Random(2375)
    slots = [(name, b) for name in PROJECTS for b in BLOCKS]
    swaps = rng.sample(slots, 3)
    for name, b in slots:
        x, y = [dict(arm=a, block=b) for a in rng.sample(["old-trip", PLAIN], 2)]
        code = f"{rng.getrandbits(64):016x}"
        yield code, dict(project=name, X=x, Y=y, control=False, reverse_of=None)
        if (name, b) in swaps:
            yield f"{rng.getrandbits(64):016x}", dict(project=name, X=y, Y=x, control=False, reverse_of=code)


def stage(folder, pairs):
    key = {}
    for code, pair in pairs.items():
        name = pair["project"]
        item = dict(problem=problem(name), rubric=RUBRIC)
        for side in ("X", "Y"):
            path = path_for(name, **pair[side])
            if pair[side]["arm"] == "old-trip":
                source = HERE.parent / "coding/results/ideas" / f"{name}-{pair[side]['block']}-trip.json"
                item[side] = read(source)["ideas"]
                continue
            if not path.exists() or read(path)["status"] != "complete":
                break
            item[side] = read(path)["ideas"]
            if len(item[side]) != 3:
                raise ValueError(path)
        else:
            key[code] = pair
            save(folder / "queue" / f"{code}.json", item)
    if {p.stem for p in (folder / "queue").glob("*.json")} != key.keys():
        raise ValueError("stale queue")
    save(folder / "key.json", key)
    print(len(key), "of", len(pairs))


if __name__ == "__main__":
    stage(JUDGE, dict(schedule()))
    stage(JUDGE / "historical", dict(historical()))
