import asyncio
import argparse
import hashlib
import random
from collections import Counter, defaultdict
from datetime import datetime, timezone

from generate import CACHE, HERE, ROOT, RESERVE, Session, costs, key, read, save, spend, v2
from judge import arrange, judge, usage
from metrics import interval, score
from run import config, size

PRIOR = 32_795_135
CAP = 84_000_000
ARMS = ("trip", "current", "final")
DEV = dict(trip=476507.5, current=46941.6, final=46941.6)
PLAIN = dict(trip=499787.5625, current=45572.05, final=45572.05)
OUT = CACHE / "sealed"
MICRO_START = 25_804_888
MICRO_LIMIT = 7_000_000
SKILLS = {
    ROOT / "skills/microdose/SKILL.md": "6f44331c4bffa0059cde261e661d09cf0f33f94bf61c0abe809f03bc4c26d13d",
    ROOT / ".scratch/holdout/SKILL.md": "4c74454480e2b19168369f419bccb654c4193e1534a875b4eb61aa09c3c049ea",
}


def verified(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("unexpected digest")
    return path


def manifest():
    path = ROOT / "sealed/heldout.json"
    projects = read(verified(path, (HERE / "HELDOUT.sha256").read_text().strip()))
    if len(projects) != 8 or any(len(p["problems"]) != 3 for p in projects.values()):
        raise ValueError("expected 24 problems")
    return projects


def select(projects, name, block):
    project = projects[name]
    v2.PROJECTS[name] = dict(project, problem=project["problems"][block - 1])


def schedules(projects):
    rng = random.Random(125)
    main = [(name, block, arm) for name in projects for block in (1, 2, 3)
            for arm in rng.sample(ARMS, 3)]
    plain = {(name, block, "matched-" + arm): arm
             for block in (1, 2, 3) for name in projects for arm in ARMS}
    for index, name in enumerate(projects):
        plain[name, 1, "control"] = "trip" if index % 2 == 0 else "final"
    return main, plain


class PendingMerge(Exception):
    pass


class Pools:
    plain_call_seconds = v2.Session.plain_call_seconds

    def __init__(self, session, ident, prefill):
        self.session = session
        self.path = session.out / "pools" / f"{ident}.json"
        self.saved = read(self.path) if self.path.exists() else []
        self.prefill = prefill

    async def codex(self, calls, prompt, repo):
        if self.prefill and repo:
            raise PendingMerge
        index = len(calls)
        digest = hashlib.sha256(prompt.encode()).hexdigest()
        if index < len(self.saved):
            saved = self.saved[index]
            if repo or saved["prompt"] != digest:
                raise RuntimeError("pool prompt changed")
            calls.append(saved["call"])
            return saved["raw"]
        raw = await self.session.codex(calls, prompt, repo)
        if self.prefill:
            self.saved.append(dict(prompt=digest, raw=raw, call=calls[-1]))
            save(self.path, self.saved)
        return raw


class Sealed(Session):
    def include_pools(self):
        for path in (self.out / "pools").glob("*.json"):
            if path.stem not in self.rows:
                self.tokens += costs([dict(calls=[i["call"] for i in read(path)])])["tokens"]

    async def attempt(self, name, block, arm, config):
        select(self.projects, name, block)
        await super().attempt(name, block, arm, config)

    async def candidate(self, row, cfg, repo):
        if isinstance(cfg, str):
            ident = key(row["project"], row["block"], row["arm"])
            proxy = Pools(self, ident, cfg.startswith("prefill-"))
            if ident in self.rows:
                proxy.saved = []
            return await v2.Session.generate(proxy, dict(row, arm=cfg.removeprefix("prefill-")))
        return await super().candidate(row, cfg, repo)

    def check(self, main, plain, sizing=None):
        future = sum(DEV[slot[2]] for slot in main if self.pending(key(*slot)))
        future += sum((sizing[a]["estimated"] if sizing and a in sizing else PLAIN[a])
                      for slot, a in plain.items() if self.pending(key(*slot)))
        completed = sum(spend(r) for r in self.rows.values())
        charged = PRIOR + completed + RESERVE * self.missing
        projection = round(charged + max(self.tokens - completed, future * 1.2))
        print("slots", len(self.rows), "usage", self.tokens, "missing", self.missing,
              "projected", projection, flush=True)
        if projection > CAP:
            self.stop = "projected over budget"
            raise RuntimeError(self.stop)


async def generate():
    projects = manifest()
    current, final = [config(verified(p, d)) for p, d in SKILLS.items()]
    configs = dict(trip={}, current=current, final=final)
    main, plain = schedules(projects)
    session = Sealed(OUT, CAP - PRIOR)
    session.projects = projects
    session.capacity = asyncio.Semaphore(8)
    session.include_pools()
    pending = defaultdict(list)
    for slot in main:
        if session.pending(key(*slot)):
            pending[slot[:2]].append(slot)
    ready = asyncio.Event()
    done = asyncio.Event()
    sizing = {}
    session.check(main, plain)
    checkpoint = OUT / "switch.json"
    if not checkpoint.exists():
        save(checkpoint, dict(utc=datetime.now(timezone.utc).isoformat(), slots=list(session.rows), trips=[]))
    switch = read(checkpoint)
    first_six = switch["trips"]
    order = iter(pending.values())

    async def worker(second=False):
        while not (second and switch.get("serial")):
            group = next(order, None)
            if not group:
                return
            for slot in group:
                await session.batch([slot], configs)
                ident = key(*slot)
                if slot[2] == "trip" and len(first_six) < 6:
                    first_six.append(ident)
                    exhausted = sum(session.rows[i].get("failure") == "TimeoutError" for i in first_six)
                    if exhausted >= 2 and not switch.get("serial"):
                        switch["serial"] = datetime.now(timezone.utc).isoformat()
                        print("return to serial", switch, flush=True)
                    save(checkpoint, switch)
                session.check(main, plain, sizing)
                ready.set()

    async def ballots():
        while True:
            await ready.wait()
            ready.clear()
            complete = done.is_set()
            pairs, queue = arrange(session.rows, matches(projects, plain), streaming=True)
            await judge(OUT / "judge", pairs, queue, workers=4, capacity=session.capacity)
            if complete:
                return

    async def fill():
        for slot, arm in plain.items():
            if done.is_set():
                break
            if key(*slot) in session.rows or not all(
                    key(*slot[:2], a) in session.rows for a in ARMS):
                continue
            rows = [r for r in session.rows.values() if r["arm"] == arm]
            lower = size(rows + [dict(calls=[])] * (24 - len(rows)))["arm"]
            if lower == "plain":
                continue
            try:
                await session.attempt(*slot, "prefill-" + lower)
            except PendingMerge:
                pass
            session.check(main, plain)

    async def source():
        await asyncio.gather(worker(), worker(True))
        sizing.update({arm: size(r for r in session.rows.values() if r["arm"] == arm) for arm in ARMS})
        save(OUT / "sizing.json", sizing)
        session.check(main, plain, sizing)
        done.set()
        ready.set()

    await asyncio.gather(source(), fill(), ballots())

    async def draw(slot):
        await session.batch([slot], {slot[2]: sizing[plain[slot]]["arm"]})
        session.check(main, plain, sizing)
        ready.set()

    slots = iter(s for s in plain if session.pending(key(*s)))

    async def draws():
        for slot in slots:
            await draw(slot)

    done.clear()

    async def baselines():
        await asyncio.gather(*(draws() for _ in range(8)))
        done.set()
        ready.set()

    await asyncio.gather(baselines(), ballots())


def matches(projects, plain):
    for index, name in enumerate(projects, 1):
        for block in (1, 2, 3):
            select(projects, name, block)
            prompt = v2.problem(name)
            ident = f"R{index:02d}.{block}"
            for arm in ARMS:
                yield (ident, arm, key(name, block, arm), key(name, block, "matched-" + arm), prompt)
            yield (ident, "change", key(name, block, "final"), key(name, block, "current"), prompt)
            if block == 1:
                arm = plain[name, block, "control"]
                yield (ident, "control", key(name, block, "matched-" + arm), key(name, block, "control"), prompt)


def summarize(rows, pairs, votes):
    results = score(rows, pairs, votes)
    for label in sorted({pair["group"] for pair in pairs}):
        result = results[label]
        repos = defaultdict(list)
        for ident, points in result["by_problem"].items():
            repos[ident.split(".")[0]].extend(points)
        result["repo_interval"] = interval(repos)
        result["repos"] = {repo: Counter("W" if a == 1 else "T" if a == .5 else "L"
                                         for a, b in points) for repo, points in repos.items()}
    results["pass"] = (results["change"]["interval"][0] > .5
                       and results["arms"]["final"]["finished"] >= 22)
    return results


async def evaluate():
    projects = manifest()
    main, plain = schedules(projects)
    session = Sealed(OUT, CAP - PRIOR)
    if set(session.rows) != {key(*s) for s in [*main, *plain]} or any(map(session.pending, session.rows)):
        raise ValueError("incomplete sealed run")
    session.check(main, plain, read(OUT / "sizing.json"))
    pairs, queue = arrange(session.rows, matches(projects, plain), streaming=True)
    folder = OUT / "judge"
    votes = await judge(folder, pairs, queue, workers=4)
    results = summarize(session.rows, pairs, votes)
    initial = {k: r.get("first", r) for k, r in session.rows.items()}
    results.update(first=summarize(initial, pairs, votes), judge=usage(folder), sizing=read(OUT / "sizing.json"))
    save(OUT / "scores.json", results)
    print("pass", results["pass"], "judge", results["judge"])


def micro_queue(projects, rows, plain):
    pairs, queue = arrange(rows, matches(projects, plain), streaming=True)
    pairs = [p for p in pairs if p["group"] != "trip"
             and (p["group"] != "control" or p["left"].endswith("-matched-final"))]
    return pairs, {code: queue[code] for p in pairs for code in p["orders"]}


async def microdose():
    projects = manifest()
    main_slots, plain = schedules(projects)
    sizing = read(OUT / "sizing.json")
    session = Sealed(OUT, MICRO_START + MICRO_LIMIT + 12 * RESERVE)
    session.projects = projects
    session.include_pools()
    if session.tokens < MICRO_START or any(session.pending(key(*s)) for s in main_slots):
        raise ValueError("expected the completed source schedule")
    slots = [slot for slot, arm in plain.items() if arm != "trip" and session.pending(key(*slot))]
    folder = OUT / "judge"

    async def ballots():
        pairs, queue = micro_queue(projects, session.rows, plain)
        return await judge(folder, pairs, queue, workers=4)

    voting = asyncio.create_task(ballots())
    while slots:
        available = (session.limit - session.tokens) // RESERVE - session.missing
        if available < 1:
            await voting
            raise SystemExit("recorded token limit")
        width = min(4, available)
        group, slots = slots[:width], slots[width:]
        await asyncio.gather(*(session.batch([slot], {slot[2]: sizing[plain[slot]]["arm"]})
                               for slot in group))
        await voting
        voting = asyncio.create_task(ballots())
    votes = await voting
    pairs, queue = micro_queue(projects, session.rows, plain)
    if len(pairs) != 76 or queue.keys() != votes.keys():
        raise ValueError("incomplete microdose comparisons")
    rows = {k: r for k, r in session.rows.items() if r["arm"] != "matched-trip"}
    results = summarize(rows, pairs, votes)
    initial = {k: r.get("first", r) for k, r in rows.items()}
    results.update(first=summarize(initial, pairs, votes), judge=usage(folder), sizing=sizing,
                   recorded=session.tokens, additional=session.tokens - MICRO_START)
    save(OUT / "microdose.json", results)
    print("pass", results["pass"], "judge", results["judge"])


async def main():
    await generate()
    await evaluate()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--microdose-only", action="store_true")
    asyncio.run(microdose() if parser.parse_args().microdose_only else main())
