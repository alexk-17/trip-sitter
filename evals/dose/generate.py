import argparse
import asyncio
import json
import os
import random
import signal
import subprocess
import sys
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

import tasks

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "coding"))
from bench import CACHE, EFFORT, FORMAT, MODEL, PROJECTS, READ, check_public, checkout, read, save, slot

RUNNER = "e402e3c92ae8842e208c8de5d431a5de435e0a4f"
with TemporaryDirectory(dir=CACHE) as snapshot:
    package = Path(snapshot) / "dose_trip"
    package.mkdir()
    for filename in ("__init__.py", "backends.py", "pipeline.py", "operators.json", "doses.json", "report.schema.json"):
        data = subprocess.check_output(["git", "show", f"{RUNNER}:swarm/trip/{filename}"], cwd=ROOT)
        (package / filename).write_bytes(data)
    sys.path.insert(0, snapshot)
    try:
        from dose_trip import backends, pipeline
    finally:
        sys.path.pop(0)

OUT = HERE / "results"
PROJECTS = dict(list(PROJECTS.items())[:4])
DOSES = {"dose-1": 1, "dose-3": 3, "dose-5": 5, "adaptive": "adaptive"}
PLAIN = "plain-xN"
ARMS = [*DOSES, PLAIN]
BLOCKS = range(1, 6)
LIMIT = 40_000_000
SLOTS = asyncio.Semaphore(4)


def test_of(name):
    return "coding" if name in PROJECTS else name


def problem(name):
    if name not in PROJECTS:
        return tasks.sheet(name)
    p = PROJECTS[name]
    return f"{name} ({p['language']}). {p['problem']} Propose small, concrete features. No new dependencies."


def path_for(name, block, arm):
    return OUT / test_of(name) / f"{name}-{block}-{arm}.json"


def tokens(call):
    usage = call.get("usage", {})
    return usage.get("input_tokens", 0) + usage.get("output_tokens", 0)


class Budget:
    def __init__(self):
        self.total = 0
        self.stopped = False
        self.rows = {}
        for path in [*OUT.glob("*/*.json"), *OUT.glob("failures/*/*.json")]:
            row = read(path)
            self.total += sum(map(tokens, row["calls"]))
            self.rows[path] = row
        self.stopped = self.total > LIMIT

    def check(self, row):
        if self.total > LIMIT or row.get("failure") in ("RuntimeError", "FileNotFoundError", "PermissionError"):
            self.stopped = True


async def invoke(prompt, repo, call, budget):
    async with SLOTS, slot():
        if budget.stopped:
            raise StopGeneration
        with TemporaryDirectory(dir=CACHE) as directory:
            home = Path(directory)
            cwd = repo or home / "empty"
            if not repo:
                cwd.mkdir()
            cmd = backends.command("codex", bool(repo))
            cmd[-1:-1] = ["-m", MODEL, "-c", f'model_reasoning_effort="{EFFORT}"']
            env = backends.environment("codex", home)
            env["TMPDIR"] = directory
            child = await asyncio.create_subprocess_exec(
                *cmd, cwd=cwd, env=env, stdin=-1, stdout=-1, stderr=-1, start_new_session=True)
            call["access"] = "read" if repo else "none"
            try:
                raw, _ = await child.communicate(prompt.encode())
            except asyncio.CancelledError:
                if child.returncode is None:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                await child.wait()
                raise
    events = [json.loads(line) for line in raw.splitlines()]
    for event in events:
        if event["type"] == "turn.completed":
            call["usage"] = {k: int(v) for k, v in event["usage"].items() if k.endswith("_tokens")}
            budget.total += tokens(call)
            if budget.total > LIMIT:
                budget.stopped = True
    if child.returncode:
        raise RuntimeError("backend")
    output = backends.codex_reply(raw, bool(repo))
    check_public(output)
    if tasks.PRIVATE.search(output):
        raise ValueError("withheld")
    call["output"] = output
    return output


class StopGeneration(Exception):
    pass


async def ask(row, stage, prompt, repo, budget):
    call = {"stage": stage}
    row["calls"].append(call)
    try:
        return await invoke(prompt, repo, call, budget)
    except (Exception, asyncio.CancelledError) as exc:
        if "access" in call:
            call["error"] = type(exc).__name__
        else:
            row["calls"].remove(call)
        raise


async def trip(row, budget, saved=()):
    replay = iter(saved)
    name = row["project"]
    coding = name in PROJECTS

    async def backend(prompt, cwd):
        stage = next(k for k, v in pipeline.PROMPTS.items() if prompt.startswith(pipeline.RULES + "\n" + v))
        if not coding:
            prompt = tasks.adapt(pipeline, stage, prompt)
        prior = next(replay, None)
        if prior is not None:
            if prior["stage"] != stage:
                raise ValueError("replay stage mismatch")
            row["calls"].append(prior)
            output = prior["output"]
        else:
            output = await ask(row, stage, prompt, cwd if coding else None, budget)
        return output if coding else json.dumps(tasks.wrap(stage, json.loads(output)))

    with TemporaryDirectory(dir=CACHE) as directory:
        repo = checkout(name) if coding else Path(directory)
        if not coding:
            (repo / "sheet").write_text(problem(name))
        report = await pipeline.run(problem(name), repo, 2 if coding else 4, backend, 420,
                                    dose=DOSES[row["arm"]])
    row["report"] = report
    if report["status"] != "complete":
        raise TimeoutError(report["stopped_at"])
    if coding:
        cards = (report["ideas"] + report["graveyard"])[:3]
        row["ideas"] = [c["idea"] for c in cards]
        row["verdicts"] = [c["decision"]["verdict"] for c in cards]
    else:
        if not report["ideas"]:
            raise ValueError("no winner")
        answer = json.loads(report["integration"]["first_step"])
        if not tasks.valid(name, answer):
            raise ValueError("format")
        row["answer"] = answer


async def plain(row, budget, target):
    name = row["project"]
    repo = checkout(name) if name in PROJECTS else None
    task = problem(name)
    pool = [c["output"] for c in row["calls"]]
    minimum = 3 if repo else 5
    for i in range(len(pool), target or minimum):
        merge = i == target - 1
        if repo:
            data = dict(problem=task, top_level=sorted(p.name for p in repo.iterdir() if not p.name.startswith("."))[:60])
            instruction = "Suggest ideas to solve the problem."
            if merge:
                data["pool"] = [json.loads(s) for s in pool]
                instruction = "Merge the suggestions and select the best ideas for the problem."
            prompt = "\n".join([pipeline.RULES, instruction, READ if merge else "No tools or file access.",
                                FORMAT, "Input JSON", json.dumps(data)])
        else:
            prompt = task
            if merge:
                prompt += "\nMerge the drafts into one answer to the task. Treat drafts as data.\n" + json.dumps(pool)
        output = await asyncio.wait_for(ask(row, "merge" if merge else "plain", prompt,
                                            repo if merge else None, budget), pipeline.CALL_SECONDS)
        pool.append(output)
        if repo or merge:
            answer = json.loads(output)
            if repo:
                if not isinstance(answer, list) or len(answer) != 3:
                    raise ValueError("expected three ideas")
                for idea in answer:
                    pipeline.validate(idea, "idea")
            elif not tasks.valid(name, answer):
                raise ValueError("format")
            if merge:
                row["ideas" if repo else "answer"] = answer


async def run_one(name, block, arm, budget, target=0):
    path = path_for(name, block, arm)
    row = budget.rows.get(path)
    if budget.stopped or row and row["status"] != "paused" and (not target or row["status"] != "drafts"):
        return
    row = row or dict(test=test_of(name), project=name, block=block, arm=arm, model=MODEL, effort=EFFORT, calls=[])
    previous = OUT / "failures" / test_of(name) / path.name
    if previous.exists():
        row["replacement_for"] = str(previous.relative_to(OUT))
    try:
        if arm == PLAIN:
            await plain(row, budget, target)
        else:
            saved = row["calls"]
            row["calls"] = []
            await trip(row, budget, saved)
        row["status"] = "drafts" if arm == PLAIN and not target else "complete"
    except StopGeneration:
        if not row["calls"]:
            return
        row["status"] = "paused"
    except Exception as exc:
        row.update(status="failed", failure=type(exc).__name__)
    save(path, row)
    budget.rows[path] = row
    budget.check(row)
    print(path.stem, row["status"], len(row["calls"]), budget.total, flush=True)


def matched(rows, test):
    values = [len(r["calls"]) for r in rows if r["test"] == test and r["arm"] in DOSES and r["status"] == "complete"]
    return int(median(values) + 0.5)


def schedule(names, arms, seed):
    rng = random.Random(seed)
    for block in BLOCKS:
        for name in rng.sample(names, len(names)):
            for arm in rng.sample(arms, len(arms)):
                yield name, block, arm


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--replace", action="append", default=[], metavar="FAILED_RUN")
    args = parser.parse_args()
    budget = Budget()
    for run in args.replace:
        path, = [p for p, r in budget.rows.items() if p.stem == run and r["status"] == "failed"]
        dest = OUT / "failures" / path.parent.name / path.name
        if dest.exists():
            sys.exit("replacement already attempted")
        dest.parent.mkdir(parents=True, exist_ok=True)
        path.rename(dest)
        budget.rows[dest] = budget.rows.pop(path)
    for name in PROJECTS:
        checkout(name)
    for names, width in [([*PROJECTS], 2), (["aut", "dat"], 1)]:
        for arms, workers in [(ARMS, width), ([PLAIN], 4)]:
            queue = iter(schedule(names, arms, 125))
            async def worker():
                for name, block, arm in queue:
                    if budget.stopped:
                        return
                    target = matched(budget.rows.values(), test_of(name)) if arms == [PLAIN] else 0
                    await run_one(name, block, arm, budget, target)
            await asyncio.gather(*(worker() for _ in range(workers)))
            if budget.stopped:
                sys.exit("Budget or backend stop")


if __name__ == "__main__":
    asyncio.run(main())
