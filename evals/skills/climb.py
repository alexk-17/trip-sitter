import argparse
import difflib
from concurrent.futures import ThreadPoolExecutor
from statistics import mean

from run import CACHE, HERE, ROOT, load, original, run, save


def clears(current, trial):
    scores = [m["score"] for m in current]
    return mean(m["score"] for m in trial) - mean(scores) > max(scores) - min(scores) + 1e-12


def stopped(rounds):
    return len(rounds) >= 8 or len(rounds) >= 2 and not any(r["accepted"] for r in rounds[-2:])


def path(skill):
    return ROOT / "skills" / skill / "SKILL.md"


def history(skill):
    file = HERE / "rounds" / f"{skill}.json"
    if file.exists():
        return load(file)
    return dict(baseline=[load(CACHE / "dev" / skill / f"base{i}" / "summary.json")
                          for i in range(3)], rounds=[])


def climb(skill, proposed, jobs):
    log = history(skill)
    rounds = log["rounds"]
    if stopped(rounds):
        raise ValueError("Search already stopped")
    previous = path(skill).read_text()
    patch = "".join(difflib.unified_diff(previous.splitlines(True), proposed.splitlines(True),
                                         "current", "candidate"))
    if not patch:
        raise ValueError("No change")
    incumbent = next((r["runs"] for r in reversed(rounds) if r["accepted"]), log["baseline"])
    scores = [row["score"] for row in incumbent]
    trial = []
    for i in range(3):
        trial.append(run(skill, f"r{len(rounds)+1}-{i}", proposed, "dev", jobs))
        if not i and not clears(incumbent, trial):
            break
    accepted = clears(incumbent, trial)
    rounds.append(dict(diff=patch, incumbent=mean(scores), spread=max(scores) - min(scores),
                       runs=trial, accepted=accepted))
    save(HERE / "rounds" / f"{skill}.json", log)
    if accepted:
        path(skill).write_text(proposed)
    print(skill, "accepted" if accepted else "rejected", "stop" if stopped(rounds) else "continue")


def final(jobs):
    if not 1 <= jobs <= 4:
        raise ValueError("Use one to four workers")
    skills = list(load(HERE / "dev.json"))
    if not all(stopped(history(skill)["rounds"]) for skill in skills):
        raise RuntimeError("Finish every dev search before opening held-out")

    def compare(skill):
        for arm, body in [("original", original(skill)), ("final", path(skill).read_text())]:
            run(skill, arm, body, "held", max(1, jobs // len(skills)))

    with ThreadPoolExecutor(min(jobs, len(skills))) as pool:
        list(pool.map(compare, skills))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("skill")
    parser.add_argument("candidate", nargs="?")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    if args.skill == "final":
        final(args.jobs)
    else:
        with open(args.candidate) as f:
            climb(args.skill, f.read(), args.jobs)
