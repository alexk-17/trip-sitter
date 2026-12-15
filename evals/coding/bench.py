import asyncio
import fcntl
import json
import os
import random
import re
import signal
import subprocess
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = Path(os.environ.get("TRIP_CACHE", Path.home() / ".cache/trip-sitter-evals")).resolve()
RUNNER = "c691fe641a71749d9109e237b14a8f1b01dfbe88"


def pinned(path):
    return subprocess.check_output(["git", "show", f"{RUNNER}:{path}"], cwd=ROOT)


CACHE.mkdir(parents=True, exist_ok=True)
with TemporaryDirectory(dir=CACHE) as snapshot:
    package = Path(snapshot) / "trip"
    package.mkdir()
    for filename in ("__init__.py", "backends.py", "pipeline.py", "operators.json", "report.schema.json"):
        (package / filename).write_bytes(pinned(f"swarm/trip/{filename}"))
    sys.path.insert(0, snapshot)
    from trip import backends, pipeline
    sys.path.pop(0)

OUT = HERE / "results"
PROJECTS = json.loads((HERE / "manifest.json").read_text())
CAPACITY = asyncio.Semaphore(4)
ARMS = ["plain", "plain-x2", "plain-x5", "microdose", "trip"]
MODEL = "gpt-6.3-astra"
EFFORT = "high"
SKILL = pinned("skills/microdose/SKILL.md").decode()
FORMAT = """Only plans are requested. Return your top three in ranked order, best first.
Use only a raw JSON array of exactly three objects shaped {"title":"...", "pitch":"..."}.
Include mechanism and payoff in each short pitch. No labels for method or provenance."""
READ = """Inspect relevant files read-only in the current repo. Stay inside it.
Never run project code, change files or access the network."""


def check_public(raw):
    if re.search(r'/(?:home|workspace|Users|tmp|var/lib)/|[\w.+-]+@[\w.-]+\.\w+|(?:sk-|ghp_|github_pat_)[a-zA-Z0-9_-]{20}', raw):
        raise ValueError("unsafe output")


def save(path, value):
    raw = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    check_public(raw)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".part")
    tmp.write_text(raw)
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text())


def checkout(name):
    project = PROJECTS[name]
    repo = CACHE / "repos" / name

    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args], text=True).strip()

    if not repo.exists():
        repo.mkdir(parents=True)
        git("init", "-q")
        git("fetch", "--depth=1", project["url"], project["commit"])
        git("checkout", "--detach", "FETCH_HEAD")
    if git("rev-parse", "HEAD") != project["commit"] or git("status", "--porcelain"):
        raise ValueError(f"wrong or dirty checkout for {name}")
    return repo


@asynccontextmanager
async def slot(reserve=False):
    CACHE.mkdir(parents=True, exist_ok=True)
    if reserve:
        with (CACHE / "slot0").open("a") as handle:
            await asyncio.to_thread(fcntl.flock, handle, fcntl.LOCK_EX)
            yield
            return
    while True:
        for i in range(4):
            with (CACHE / f"slot{i}").open("a") as handle:
                try:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                yield
                return
        await asyncio.sleep(0.25)


async def process(cmd, cwd, env, prompt):
    child = await asyncio.create_subprocess_exec(
        *cmd, cwd=cwd, env=env, stdin=-1, stdout=-1, stderr=-1, start_new_session=True)
    try:
        out, err = await child.communicate(prompt.encode())
    except asyncio.CancelledError:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        await child.wait()
        raise
    if child.returncode:
        print("exit", child.returncode, (err or out)[-300:], flush=True)
        raise RuntimeError("model error")
    return out


async def codex(calls, prompt, repo=None, write=False):
    async with CAPACITY, slot(write):
        with TemporaryDirectory(dir=CACHE) as directory:
            home = Path(directory)
            cwd = repo or home / "empty"
            if not repo:
                cwd.mkdir()
            cmd = backends.command("codex", bool(repo))
            cmd[-1:-1] = ["-m", MODEL, "-c", f'model_reasoning_effort="{EFFORT}"']
            if write:
                idx = next(i for i, arg in enumerate(cmd) if arg.startswith("permissions.trip.filesystem"))
                cmd[idx] = cmd[idx].replace('":workspace_roots"="read"', '":workspace_roots"="write"')
            call = {"access": "write" if write else "read" if repo else "none"}
            calls.append(call)
            start = time.monotonic()
            try:
                task = process(cmd, cwd, backends.environment("codex", home), prompt)
                out = await asyncio.wait_for(task, 300 if write else 180)
            finally:
                call["seconds"] = round(time.monotonic() - start, 2)
            events = [json.loads(line) for line in out.splitlines()]
            call["usage"] = next(e["usage"] for e in events if e["type"] == "turn.completed")
            if write:
                return
            return backends.codex_reply(out, bool(repo))


async def generate(name, arm, calls, reports):
    repo = checkout(name)
    project = PROJECTS[name]
    problem = f"{name} ({project['language']}). {project['problem']} Propose small, concrete features. No new dependencies."
    if arm == "trip":
        async def backend(prompt, cwd):
            reply = await codex(calls, prompt, cwd)
            if pipeline.PROMPTS["explorer"] in prompt:
                reports.setdefault("explorers", []).append(json.loads(reply))
            return reply
        trip = await pipeline.run(problem, repo, 2, backend, 420)
        reports["report"] = trip
        if trip["status"] != "complete":
            raise TimeoutError(trip["stopped_at"])
        reports.pop("explorers")
        return [c["idea"] for c in trip["ideas"][:3]]

    data = {"problem": problem, "top_level": sorted(p.name for p in repo.iterdir() if not p.name.startswith("."))[:60]}

    async def propose(instruction, cwd):
        prompt = "\n".join([pipeline.RULES, instruction, READ if cwd else "No tools or file access.",
                            FORMAT, "Input JSON", json.dumps(data)])
        ideas = json.loads(await asyncio.wait_for(codex(calls, prompt, cwd), 120))
        if not isinstance(ideas, list) or len(ideas) != 3:
            raise ValueError("expected three ideas")
        for idea in ideas:
            pipeline.validate(idea, "idea")
        return ideas

    plain = "Suggest ideas to solve the problem."
    if arm.startswith("plain-x"):
        reports["pool"] = []
        for _ in range(int(arm[-1])):
            reports["pool"].append(await propose(plain, None))
        data["pool"] = reports["pool"]
        return await propose("Merge the suggestions and select the best ideas for the problem.", repo)
    return await propose(SKILL if arm == "microdose" else plain, repo)


def key(name, block, arm):
    return f"{name}-{block}-{arm}"


async def run_one(name, block, arm):
    run = key(name, block, arm)
    path = OUT / "ideas" / f"{run}.json"
    if path.exists():
        return
    result = dict(project=name, block=block, arm=arm, model=MODEL, effort=EFFORT, calls=[])
    try:
        result["ideas"] = await generate(name, arm, result["calls"], result)
        save(path, result)
        print("done", run, flush=True)
    except Exception as exc:
        print("failed", run, type(exc).__name__, str(exc)[:180], flush=True)
        result["failure"] = type(exc).__name__
        save(OUT / "failures" / f"{run}-{time.time_ns()}.json", result)


async def main():
    for name in PROJECTS:
        checkout(name)
    queue = asyncio.Queue()
    rng = random.Random(125)
    for block in range(1, 6):
        for name in PROJECTS:
            for arm in rng.sample(ARMS, len(ARMS)):
                queue.put_nowait((name, block, arm))

    async def worker():
        while not queue.empty():
            await run_one(*queue.get_nowait())
    await asyncio.gather(*(worker() for _ in range(4)))


if __name__ == "__main__":
    asyncio.run(main())
