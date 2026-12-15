import asyncio
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from functools import partial
from pathlib import Path
from unittest.mock import Mock, patch

from jsonschema import Draft202012Validator

from trip.backends import codex_reply, invoke
from trip.cli import main, markdown
from trip.pipeline import OPERATORS, PROMPTS, SCHEMA, run, validate

REPO = Path(__file__).resolve().parents[1] / "examples/toy-repo"


class Fake:
    def __init__(self, slow=None, change=None):
        self.calls = []
        self.slow = slow
        self.change = change
        self.active = self.peak = 0

    async def __call__(self, prompt, repo):
        phase = next(key for key, text in PROMPTS.items() if text in prompt)
        data = json.loads(prompt.split("Input JSON\n")[1])
        self.calls.append((phase, repo, data))
        if phase == self.slow:
            await asyncio.sleep(10)
        if phase == "brief":
            reply = dict(goal="ship", constraints="local", success="it works")
        elif phase == "explorer":
            self.active += 1
            self.peak = max(self.peak, self.active)
            await asyncio.sleep(0)
            self.active -= 1
            name = next(name for name, text in OPERATORS.items() if text in prompt)
            reply = [dict(title=f"{name} {n}", pitch="try it") for n in (1, 2)]
        elif phase == "critic":
            reply = [dict(id=c["id"], failure="oops", check="try twice") for c in data["ideas"]]
        elif phase == "sitter":
            reply = [
                dict(id=c["id"], novelty=1, usefulness=5, feasibility=3,
                     verdict=["keeper", "wildcard"][i] if i < 2 else "kill",
                     reason=f"reason {c['id']}", file="todo.py", grounding="stores JSON")
                for i, c in enumerate(reversed(data["ideas"]))
            ]
        else:
            reply = dict(experiment="try one run", first_step="wire a flag")
        if self.change:
            self.change(phase, reply)
        return json.dumps(reply)


class PipelineTests(unittest.IsolatedAsyncioTestCase):
    async def test_full_trip(self):
        fake = Fake()
        report = await run("weird", REPO, 8, fake, 5)
        self.assertEqual(fake.peak, 8)
        self.assertEqual([stage for stage, *_ in fake.calls],
                         ["brief"] + ["explorer"] * 8 + ["critic", "sitter", "integration"])
        self.assertEqual([r for _, r, _ in fake.calls if r], [REPO])
        self.assertEqual(fake.calls[0][2]["top_level"], ["todo.py"])
        self.assertIn("critique", fake.calls[-2][2]["ideas"][0])
        self.assertEqual(fake.calls[-1][2]["winner"]["id"], 16)
        self.assertEqual(len({c["operator"] for c in report["ideas"]}), 8)
        self.assertEqual(report["status"], "complete")
        graveyard = markdown(report).split("## Graveyard")[1].split("## Integration")[0]
        for i, card in enumerate(report["ideas"][2:]):
            self.assertEqual(card["id"], 14 - i)
            self.assertIn(card["idea"]["title"], graveyard)
            self.assertIn(f"**reason {14-i}**", graveyard)
        self.assertEqual(graveyard.count("### "), 14)

    async def test_schema(self):
        Draft202012Validator.check_schema(SCHEMA)
        report = await run("weird", REPO, 2, Fake(), 5)
        report["ideas"][2]["decision"]["verdict"] = "wildcard"
        with self.assertRaises(ValueError):
            validate(report)
        for stage, value in [("explorer", []), ("critic", [{}]), ("integration", None)]:
            with self.assertRaises(ValueError):
                validate(value, stage)

    async def test_bad_sitter(self):
        for field, value, error in [
            ("novelty", 6, "novelty"), ("usefulness", True, "usefulness"),
            ("feasibility", 0, "feasibility"), ("reason", "two\nlines", "reason"),
            ("file", "../toy-repo/../../pyproject.toml", "real repo file"),
            ("file", "fantasy.py", "real repo file"), ("verdict", "kill", "wildcard"),
            ("id", 1, "exactly once"),
        ]:
            def change(stage, rows):
                if stage == "sitter":
                    rows[1][field] = value

            with self.subTest(field=field), self.assertRaisesRegex(ValueError, error):
                await run("weird", REPO, 2, Fake(change=change), 5)

    async def test_missing_critique(self):
        def omit(stage, rows):
            if stage == "critic":
                rows.pop()

        with self.assertRaisesRegex(ValueError, "exactly once"):
            await run("weird", REPO, 2, Fake(change=omit), 5)

    async def test_global_timeout_keeps_ideas(self):
        fake = Fake(slow="critic")
        report = await run("weird", REPO, 2, fake, 0.1)
        self.assertEqual(report["stopped_at"], "critic")
        self.assertEqual(len(report["ideas"]), 4)
        self.assertEqual(fake.calls[-1][0], "critic")
        self.assertIn("Still in orbit", markdown(report))

    async def test_per_call_timeout(self):
        with patch("trip.pipeline.CALL_SECONDS", 0.1):
            report = await run("weird", REPO, 2, Fake(slow="integration"), 10)
        self.assertEqual(report["stopped_at"], "integration")
        self.assertIn("**reason 1**", markdown(report))

    async def test_subprocess_timeout(self):
        with patch("trip.backends.command", return_value=[sys.executable, "-c", "import time; time.sleep(10)"]):
            report = await run("weird", REPO, 2, lambda p, r: invoke("claude", p, r), 0.1)
        self.assertEqual(report["stopped_at"], "brief")


class BackendTests(unittest.IsolatedAsyncioTestCase):
    async def test_role_isolation(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)
            auth = source / "auth.json"
            auth.write_text("{}")
            (source / "AGENTS.md").touch()
            (source / "config.toml").touch()
            with patch.dict(os.environ, CODEX_HOME=directory, UNRELATED_SECRET="private"):
                for name in ("codex", "claude"):
                    with self.subTest(name=name):
                        await self.check_backend(name, auth)

    async def check_backend(self, name, auth):
        fake = Fake()
        homes = set()
        empty_dirs = set()

        async def spawn(*args, cwd, env, **kwargs):
            async def communicate(data):
                prompt = data.decode()
                sitter = PROMPTS["sitter"] in prompt
                self.assertNotIn("UNRELATED_SECRET", env)
                if sitter:
                    self.assertEqual(cwd, REPO)
                else:
                    self.assertEqual(list(cwd.iterdir()), [])
                    empty_dirs.add(cwd)
                if name == "codex":
                    home = Path(env["CODEX_HOME"])
                    homes.add(home)
                    copy = home / "auth.json"
                    self.assertEqual(list(home.iterdir()), [copy])
                    self.assertFalse(copy.samefile(auth))
                    self.assertEqual(copy.read_text(), "{}")
                    self.assertEqual(copy.stat().st_mode & 0o777, 0o400)
                    self.assertFalse(home.is_relative_to(cwd))
                    self.assert_codex(args, sitter)
                else:
                    self.assert_claude(args, env, sitter)
                answer = await fake(prompt, cwd if sitter else None)
                if name == "codex":
                    answer = json.dumps({"item": {"type": "agent_message", "text": answer}})
                return answer.encode(), b""

            return Mock(returncode=0, communicate=communicate)

        with patch("trip.backends.asyncio.create_subprocess_exec", spawn):
            await run("test", REPO, 2, partial(invoke, name), 5)
        self.assertEqual(len(homes), 6 if name == "codex" else 0)
        self.assertEqual(len(empty_dirs), 5)
        for directory in homes | empty_dirs:
            self.assertFalse(directory.exists())

    def assert_codex(self, args, sitter):
        self.assertEqual(args[:2], ("codex", "exec"))
        for flag in ("--ignore-user-config", "--ignore-rules", "--ephemeral",
                     "--skip-git-repo-check", "project_doc_max_bytes=0"):
            self.assertIn(flag, args)
        disabled = {args[i + 1] for i, arg in enumerate(args) if arg == "--disable"}
        self.assertEqual("shell_tool" in disabled, not sitter)
        if sitter:
            self.assertNotIn("--sandbox", args)
            self.assertIn('default_permissions="trip"', args)
            policy = next(a for a in args if a.startswith("permissions.trip.filesystem="))
            self.assertIn('":workspace_roots"="read"', policy)
            self.assertNotIn('":root"', policy)
            self.assertNotIn('"write"', policy)
        else:
            self.assertEqual(args[args.index("--sandbox") + 1], "read-only")
            self.assertIn("code_mode_host", disabled)

    def assert_claude(self, args, env, sitter):
        self.assertEqual(args[:2], ("claude", "-p"))
        self.assertNotIn("CODEX_HOME", env)
        for flag in ("--restricted", "--safe-mode", "--strict-mcp-config",
                     "--no-session-persistence"):
            self.assertIn(flag, args)
        self.assertEqual(args[args.index("--setting-sources") + 1], "")
        self.assertEqual(args[args.index("--permission-mode") + 1], "dontAsk")
        self.assertEqual(args[args.index("--tools") + 1], "Read,Glob,Grep" if sitter else "")

    async def test_codex_start_failure_cleans_up(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / ".codex" / "auth.json"
            source.parent.mkdir()
            source.write_text("{}")
            with patch.dict(os.environ, CODEX_HOME="", HOME=directory):
                with patch("trip.backends.asyncio.create_subprocess_exec", side_effect=OSError) as spawn:
                    with self.assertRaises(OSError):
                        await invoke("codex", "test", None)
            kwargs = spawn.call_args.kwargs
            self.assertFalse(Path(kwargs["env"]["CODEX_HOME"]).exists())
            self.assertFalse(kwargs["cwd"].exists())
            self.assertTrue(source.exists())


class CliTests(unittest.TestCase):
    def test_tool_limits(self):
        with self.assertRaisesRegex(ValueError, "tool activity"):
            codex_reply('{"item":{"type":"command_execution"}}', False)
        with self.assertRaisesRegex(ValueError, "no answer"):
            codex_reply('{"item":{"type":"error","message":"code-mode host is disabled"}}', False)

    def test_partial_files(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            brief = path / "ask.txt"
            brief.write_text("make it weird")
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stop:
                main(["--brief", str(brief), "--budget-seconds", "1e-12", "--out", directory])
            self.assertEqual(stop.exception.code, 1)
            self.assertIn("Partial trip", (path / "trip-report.md").read_text())
            report = json.loads((path / "trip-report.json").read_text())
            self.assertEqual(report["problem"], "make it weird")
            validate(report)

    def test_bad_args(self):
        for args in [["--brief", "also"], ["--explorers", "9"], ["--budget-seconds", "nan"]]:
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stop:
                main(["problem", *args])
            self.assertEqual(stop.exception.code, 2)


class ExampleTests(unittest.TestCase):
    def test_saved_runs(self):
        for name, root in [("todo", REPO), ("trip-sitter", REPO.parents[2])]:
            with self.subTest(name=name):
                base = REPO.parent / "runs" / name
                report = json.loads((base / "trip-report.json").read_text(encoding="utf-8"))
                validate(report)
                self.assertEqual(report["status"], "complete")
                self.assertEqual((base / "trip-report.md").read_text(encoding="utf-8"), markdown(report))
                self.assertEqual(sorted(c["id"] for c in report["ideas"]), list(range(1, 9)))
                for card in report["ideas"]:
                    self.assertEqual(card["id"], card["critique"]["id"])
                    self.assertEqual(card["id"], card["decision"]["id"])
                    file = card["decision"]["file"]
                    if file != "unverified":
                        self.assertTrue((root / file).is_file(), file)
