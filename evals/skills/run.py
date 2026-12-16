import argparse
import os
import json
import subprocess
import sys
import signal
import time
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from sources import BASE, CACHE, HERE, ROOT, stage

sys.path.insert(0, str(ROOT / "swarm"))
from trip import backends, pipeline

MODEL = "gpt-6.3-astra"
LEDGER = CACHE / "usage.jsonl"
LOCK = threading.Lock()
LIMIT = 30_000_000 - 12_449_113
RESERVE = 200_000
active = 0


def load(file):
    return json.loads(file.read_text())


def save(file, value):
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def usage():
    return [json.loads(row) for row in LEDGER.read_text().splitlines()] if LEDGER.exists() else []


def tokens(rows):
    return sum(row["input_tokens"] + row["output_tokens"] for row in rows)


def call(key, prompt, repo=None):
    for attempt in range(2):
        try:
            return request(key, prompt, repo, attempt)
        except subprocess.TimeoutExpired:
            if attempt:
                raise


def request(key, prompt, repo, attempt):
    global active
    with LOCK:
        if tokens(usage()) + RESERVE * (active + 1) > LIMIT:
            raise RuntimeError("Stop before the token ceiling")
        active += 1
    read = repo is not None
    cmd = backends.command("codex", read)
    cmd[-1:-1] = ["-m", MODEL, "-c", 'model_reasoning_effort="high"']
    with TemporaryDirectory(dir=CACHE) as directory:
        root = Path(directory)
        empty = root / "empty"
        empty.mkdir()
        with subprocess.Popen(cmd, cwd=repo or empty, stdin=subprocess.PIPE, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              env=backends.environment("codex", root), start_new_session=True) as p:
            try:
                stdout, stderr = p.communicate(prompt, timeout=600)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                p.communicate()
                with LOCK, LEDGER.open("a") as fp:
                    print(json.dumps(dict(key=key, timeout=True, retry=attempt,
                                          input_tokens=RESERVE, output_tokens=0)), file=fp)
                    active -= 1
                raise
    counts = [e["usage"] for e in map(json.loads, stdout.splitlines()) if e.get("usage")]
    if not counts:
        with LOCK, LEDGER.open("a") as fp:
            print(json.dumps(dict(key=key, missing=True, retry=attempt,
                                  input_tokens=RESERVE, output_tokens=0)), file=fp)
            active -= 1
        raise RuntimeError(f"Missing usage for {key}: {stderr[-300:]} {stdout[-300:]}")
    with LOCK, LEDGER.open("a") as fp:
        for count in counts:
            print(json.dumps(dict(key=key, retry=attempt, **count)), file=fp)
        active -= 1
    if p.returncode:
        raise RuntimeError(stderr[-300:])
    events = []
    for line in stdout.splitlines():
        item = json.loads(line).get("item", {})
        if item.get("type") == "error" and item["message"].startswith((
            "Falling back from WebSockets to HTTPS", f"Model metadata for `{MODEL}` not found."
        )):
            continue
        events.append(line)
    return backends.codex_reply("\n".join(events), read)


def original(skill):
    return subprocess.check_output(["git", "show", f"{BASE}:skills/{skill}/SKILL.md"],
                                   cwd=ROOT, text=True)


def generate(skill, body, case, key):
    repo = stage(case["repo"])
    if skill != "sitter":
        read = skill == "set-and-setting"
        policy = pipeline.REPO_READ if read else "No tools. Work only from the supplied input."
        prompt = f"{body}\n{policy}\n{skill} ({case['repo']}): {case['ask']}"
        if skill == "bad-trip":
            description = {
                "toy": "Python todo CLI with a local JSON task list and integer IDs.",
                "mitt": "Small event emitter with on, off, emit and a public handler map.",
                "clsx": "Conditional CSS class string builder with full and lite entry points.",
                "p-limit": "Promise concurrency limiter with a waiting queue.",
                "slugify": "URL slug generator with an optional stateful counter.",
                "string-width": "Terminal column measurement for styled Unicode strings.",
            }
            prompt += "\nProject: " + description[case["repo"]]
        return call(key, prompt, repo if read else None)
    cards = [{"id": i, "idea": {"title": f"Pitch {i}", "pitch": row["pitch"]}}
             for i, row in enumerate(case["ideas"], 1)]
    data = {"problem": "Improve this project for its users.", "boundaries": [], "ideas": cards}
    prompt = "\n".join([body, "Standalone pile. Use the following runner output contract.",
                        pipeline.RULES, pipeline.PROMPTS["sitter"], pipeline.REPO_READ,
                        pipeline.REPO_CHECK, "Input JSON", json.dumps(data)])
    for attempt in range(2):
        raw = call(key, prompt, repo)
        try:
            rows = pipeline.parse_reply(raw, "sitter", [c["id"] for c in cards])
            keep, wild, dead = pipeline.rank(cards, rows, repo)
            return {str(c["id"]): c["decision"] for c in keep + ([wild] if wild else []) + dead}
        except ValueError as exc:
            if attempt:
                raise
            prompt += f"\nFix this response error and return valid JSON: {exc}"


def run(skill, name, body, split, jobs, generate_only=False):
    if not 1 <= jobs <= 4:
        raise ValueError("Use one to four workers")
    cases = load(HERE / f"{split}.json")[skill]
    folder = CACHE / split / skill / name
    version = folder / "SKILL.md"
    folder.mkdir(parents=True, exist_ok=True)
    if version.exists() and version.read_text() != body:
        raise ValueError("Run names must be unique")
    version.write_text(body)
    for project in {case["repo"] for case in cases}:
        stage(project)

    def task(i):
        key = f"{split}/{skill}/{name}/{i}"
        output = folder / f"{i}.json"
        if not output.exists():
            save(output, generate(skill, body, cases[i], key))
        if generate_only:
            return
        from grade import grade
        result = folder / f"{i}.grade.json"
        if not result.exists():
            save(result, grade(skill, cases[i], load(output), lambda p, r: call(key + "/judge", p, r)))
        return load(result)

    before = len(usage())
    try:
        with ThreadPoolExecutor(jobs) as pool:
            results = list(pool.map(task, range(len(cases))))
    finally:
        calls = [row for row in usage()[before:] if row["key"].startswith(f"{split}/{skill}/{name}/")]
        if sum(bool(row.get("timeout")) for row in calls) * 4 > len(calls):
            time.sleep(1200)
            raise RuntimeError("Excess timeouts, paused without scoring")
    if not generate_only:
        from grade import score
        metrics = score(skill, results)
        save(folder / "summary.json", metrics)
        print(skill, name, metrics, tokens(usage()), flush=True)
        return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("skills", nargs="+")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--generate-only", action="store_true")
    args = parser.parse_args()
    for n in range(3):
        for skill in args.skills:
            run(skill, f"base{n}", original(skill), "dev", args.jobs, args.generate_only)
