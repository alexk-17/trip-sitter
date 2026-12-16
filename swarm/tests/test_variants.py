import asyncio
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch

from test_trip import Fake
from trip.backends import command, codex_reply, environment
from trip.cli import main, markdown
from trip.pipeline import PROMPTS, run, validate
from trip.variants import BUILD, candidates, check, classify, judge, repo_venv, sandbox


class Swarm(Fake):
    def __init__(self, winner=1, slow=None):
        super().__init__(slow=slow)
        self.winner = winner
        self.scratch = []
        self.evidence = []
        self.proposals = []

    async def __call__(self, prompt, repo, *, write=False):
        data = json.loads(prompt.split("Input JSON\n")[1])
        if write:
            assert BUILD in prompt
            assert data["brief"]["fact_sheet"][0]["file"] == "todo.py"
            assert "local only" in data["brief"]["boundaries"]
            assert data["candidate"]["proposal"].startswith(("Implement only", "Add a flag."))
            assert (repo / "todo.py").read_text() == "original"
            assert not any((repo / path).exists() for path in ("out", ".git", "link"))
            self.scratch.append(repo)
            self.active += 1
            self.peak = max(self.active, self.peak)
            number = data["candidate"]["id"]
            (repo / "todo.py").write_text(f"variant {number}")
            (repo / "added").write_text(str(number))
            await asyncio.sleep(10 if self.slow == "builder" else 0.03)
            self.active -= 1
            return "done"
        if PROMPTS["proposal"] in prompt:
            assert repo is None
            assert set(data) == {"brief", "problem", "idea"}
            self.proposals.append(data["idea"]["title"])
            title = data["idea"]["title"]
            return json.dumps(dict(plain_title=title, plain_summary=f"Implement only {title}."))
        if PROMPTS["compare"] in prompt:
            assert repo is not None
            assert set(data) == {"brief", "problem", "variant", "test_cmd"}
            row = data["variant"]
            self.evidence.append(row)
            if self.slow == "compare":
                await asyncio.sleep(10)
            return json.dumps(dict(matches=True, crossing=None, fit=5 if row["id"] == self.winner else 4,
                                   reason=f"Implemented {row['title']}."))
        answer = await super().__call__(prompt, repo)
        if PROMPTS["sitter"] in prompt:
            rows = json.loads(answer)
            rows[0]["plain_summary"] = "Implement both features together."
            rows[1].update(plain_title="Wildcard", plain_summary="Show all tasks.")
            return json.dumps(rows)
        return answer


class VariantTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.out = self.repo / "out"
        (self.repo / "todo.py").write_text("original")
        (self.repo / ".git").mkdir()
        (self.repo / "link").symlink_to(self.repo / "todo.py")

    async def trip(self, backend, count=4, test="echo OK", seconds=5):
        return await run("go", self.repo, 2, backend, seconds, variants=count,
                         out=self.out, test_cmd=test)

    async def test_selection(self):
        report = await self.trip(Swarm(), 0)
        self.assertNotIn("comparison", report)
        self.assertFalse(self.out.exists())
        rows = candidates(report, 4)
        self.assertEqual([v["pitch"] for v in rows], [4, 3, 4, 4])
        self.assertEqual(rows[1]["proposal"], "Show all tasks.")
        report["ideas"].extend([dict(report["ideas"][0], id=n) for n in (2, 1)])
        self.assertEqual([v["pitch"] for v in candidates(report, 4)], [4, 2, 1, 3])
        self.assertEqual([v["pitch"] for v in candidates(report, 2)], [4, 2])
        del report["ideas"][1:]
        del report["wildcard"]
        self.assertEqual(len({v["approach"] for v in candidates(report, 4)}), 4)
        self.assertEqual(candidates({"ideas": []}, 4), [])

    @unittest.skipUnless(shutil.which("bwrap"), "needs bubblewrap")
    async def test_parallel_copies_and_comparison(self):
        backend = Swarm()
        report = await self.trip(backend, test=f"echo stdout; echo stderr >&2; touch generated; "
                                             f"! touch '{self.repo}/escape' && grep -v '2' todo.py")
        self.assertEqual(report["comparison"]["winner"], 1)
        self.assertEqual(report["usage"]["calls"], 17)
        self.assertEqual(backend.peak, 4)
        self.assertEqual(len(set(backend.scratch)), 4)
        self.assertEqual([v["tests"] for v in backend.evidence], ["passed", "failed", "passed", "passed"])
        for row, scratch in zip(backend.evidence, backend.scratch):
            self.assertTrue(scratch.is_relative_to(self.out))
            self.assertFalse(scratch.exists())
            folder = self.out / "variants" / str(row["id"])
            self.assertIn("stdout\nstderr", (folder / "test.log").read_text())
            patch_file = folder / "patch.diff"
            self.assertEqual(row["bytes"], patch_file.stat().st_size)
            self.assertIn(f"+variant {row['id']}", row["diff"])
            self.assertIn("added", row["diff"])
            self.assertNotIn("generated", row["diff"])
            subprocess.run(["git", "apply", "--check", str(patch_file)], cwd=self.repo, check=True)
        self.assertEqual((self.repo / "todo.py").read_text(), "original")
        self.assertEqual(set(os.listdir(self.repo)), {"todo.py", ".git", "out", "link"})
        self.assertEqual(markdown(report).count("Cause of death"), 3)
        self.assertIn("variants/1/patch.diff", markdown(report))
        del report["comparison"]["variants"][0]["reason"]
        with self.assertRaises(ValueError):
            validate(report)

    async def test_no_test_command_does_not_kill_the_variant_and_says_so(self):
        backend = Swarm(winner=1)
        report = await self.trip(backend, 1, None)
        self.assertEqual(backend.evidence[0]["tests"], "unavailable")
        self.assertEqual(report["comparison"]["winner"], 1)
        section = markdown(report).split("## Variant comparison")[1]
        self.assertIn("No test suite ran.", section)
        self.assertIn("Tests could not start", section)
        self.assertNotIn("Tests failed", section)
        self.assertIn("--test-cmd", backend.evidence[0]["log"])

    @unittest.skipUnless(shutil.which("bwrap"), "needs bubblewrap")
    async def test_none_survived_when_tests_fail(self):
        backend = Swarm(winner=None)
        report = await self.trip(backend, 1, "false")
        self.assertEqual(backend.evidence[0]["tests"], "failed")
        self.assertIsNone(report["comparison"]["winner"])
        self.assertIn("None survived.", markdown(report).split("## Variant comparison")[1])
        self.assertNotIn("No test suite ran", markdown(report))

    @unittest.skipUnless(shutil.which("bwrap"), "needs bubblewrap")
    async def test_detect_and_timeout(self):
        (self.repo / "Makefile").write_text("test:\n\tsleep 10\n")
        with patch("trip.variants.TEST_SECONDS", 0.1):
            report = await self.trip(Swarm(None), 1, None)
        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["comparison"]["test_cmd"], "make test")
        self.assertEqual(report["comparison"]["variants"][0]["tests"], "timeout")

    @unittest.skipUnless(shutil.which("bwrap"), "needs bubblewrap")
    async def test_budget_during_test(self):
        report = await self.trip(Swarm(None), 1, "echo started; sleep 10", 0.4)
        self.assertEqual(report["stopped_at"], "variants")
        self.assertEqual(report["comparison"]["variants"][0]["tests"], "interrupted")
        self.assertEqual((self.out / "variants/1/test.log").read_text(), "started\n")
        self.assertNotIn("winner", report["comparison"])

    @unittest.skipUnless(shutil.which("bwrap"), "needs bubblewrap")
    async def test_builder_timeout_keeps_and_tests_edits(self):
        with patch("trip.pipeline.CALL_SECONDS", 0.2):
            report = await self.trip(Swarm(None, "builder"), 1, "grep variant todo.py")
        row = report["comparison"]["variants"][0]
        self.assertEqual(row["tests"], "passed")
        self.assertIn("Builder time limit", row["error"])
        self.assertIn("variant 1", (self.out / "variants/1/test.log").read_text())
        self.assertIsNone(report["comparison"]["winner"])

    async def test_partial(self):
        for slow, phase in [("builder", "variants"), ("compare", "compare")]:
            with self.subTest(slow=slow):
                backend = Swarm(None, slow)
                report = await self.trip(backend, 2, None, 0.35)
                self.assertEqual(report["status"], "partial")
                self.assertEqual(report["stopped_at"], phase)
                self.assertIn("integration", report)
                self.assertNotIn("winner", report["comparison"])
                self.assertTrue(all(v["bytes"] for v in report["comparison"]["variants"]))
                self.assertFalse(any(folder.exists() for folder in backend.scratch))

    @unittest.skipUnless(shutil.which("bwrap"), "needs bubblewrap")
    async def test_each_proposal_and_assessment_sees_only_its_pitch(self):
        backend = Swarm(winner=2)
        report = await self.trip(backend)
        comparison = report["comparison"]
        self.assertEqual(comparison["winner"], 2)
        self.assertEqual(comparison["distinct_pitches"], 2)
        self.assertIn("4 variants from 2 distinct pitches", markdown(report))
        self.assertEqual(len(backend.proposals), 2)
        for row in backend.evidence:
            self.assertEqual(row["proposal"], f"Implement only {row['title']}.")
            self.assertIn(f"+variant {row['id']}", row["diff"])
        for row in comparison["variants"]:
            self.assertTrue(row["matches"])
            if row["id"] != 2:
                self.assertIn("Lower proposal fit", row["reason"])
                self.assertNotIn(comparison["variants"][1]["title"], row["reason"])

    def test_ineligible_winner(self):
        row = dict(id=1, tests="passed", bytes=20, fit=5, matches=True, crossing=None, reason="works")
        for field in [dict(tests="failed"), dict(bytes=0), dict(error="broken"),
                      dict(matches=False), dict(crossing="network")]:
            self.assertIsNone(judge([row | field]))
        smaller = row | dict(id=2, bytes=10)
        self.assertEqual(judge([row, smaller]), 2)
        self.assertIn("10 more patch bytes", row["reason"])
        self.assertEqual(judge([row, smaller | dict(fit=4)]), 1)

    async def test_a_proposal_with_line_breaks_is_flattened_not_rejected(self):
        class Wrapped(Swarm):
            async def __call__(self, prompt, repo, *, write=False):
                answer = await super().__call__(prompt, repo, write=write)
                if PROMPTS["proposal"] in prompt:
                    row = json.loads(answer)
                    row["plain_summary"] = "Add a flag.\n\nTest an empty list.\n"
                    return json.dumps(row)
                return answer

        report = await self.trip(Wrapped(winner=1), 1, None)
        self.assertEqual(report["usage"]["retries"], 0)
        self.assertEqual(report["comparison"]["variants"][0]["proposal"], "Add a flag. Test an empty list.")

    def test_infrastructure_failures_are_not_test_failures(self):
        cases = [
            (1, "bwrap: No permissions to creating new namespace, likely because the kernel does not allow non-privileged user namespaces.\n", "unavailable"),
            (127, "/bin/sh: 1: pytest: not found\n", "unavailable"),
            (126, "/bin/sh: 1: ./run: Permission denied\n", "unavailable"),
            (1, "/repo/.venv/bin/python3: No module named pytest\n", "unavailable"),
            (1, "ModuleNotFoundError: No module named 'pytest'\n", "unavailable"),
            (5, "no tests ran in 0.01s\n", "unavailable"),
            (1, "FAILED test_a.py::test_x - assert 1 == 2\n", "failed"),
            (2, "ERROR collecting test_a.py\nModuleNotFoundError: No module named 'numpy'\n", "failed"),
            (0, "1 passed\n", "passed"),
        ]
        for code, text, expected in cases:
            with self.subTest(code=code, text=text[:30]):
                status, reason = classify(code, text)
                self.assertEqual(status, expected)
                self.assertEqual(bool(reason), expected == "unavailable")

    def test_a_patch_is_not_killed_by_tests_that_never_started(self):
        row = dict(id=1, tests="unavailable", bytes=20, fit=4, matches=True, crossing=None, reason="reads well")
        self.assertEqual(judge([row]), 1)
        self.assertNotIn("Tests", row["reason"])
        for field in (dict(tests="failed"), dict(tests="timeout"), dict(matches=False), dict(crossing="x")):
            self.assertIsNone(judge([row | field]), field)

    def test_repo_venv_is_mounted_at_its_real_path_and_first_on_path(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory).resolve()
            self.assertIsNone(repo_venv(repo))
            (repo / ".venv/bin").mkdir(parents=True)
            (repo / ".venv/bin/python").symlink_to(sys.executable)
            venv = repo_venv(repo)
            self.assertEqual(venv, repo / ".venv")
            args, env = sandbox(repo, "pytest -q", venv)
            self.assertIn(["--ro-bind", str(venv), str(venv)], [args[i:i + 3] for i in range(len(args))])
            self.assertTrue(env["PATH"].startswith(f"{venv}/bin:"))
            self.assertEqual(args[-1], "pytest -q")
            _, plain = sandbox(repo, "python3 -m pytest")
            self.assertNotIn(".venv", plain["PATH"])

    @unittest.skipUnless(shutil.which("bwrap"), "needs bubblewrap")
    async def test_tests_run_on_the_repo_own_interpreter(self):
        venv = self.repo / ".venv"
        subprocess.run([sys.executable, "-m", "venv", "--without-pip", str(venv)], check=True)
        scratch = self.repo / "scratch"
        scratch.mkdir()
        log = self.repo / "test.log"
        script = venv / "bin" / "hello"
        script.write_text(f"#!{venv}/bin/python\nimport sys\nprint(sys.prefix)\n")
        script.chmod(0o755)
        status = await check(scratch, "hello && python3 -c 'import sys; print(sys.prefix)'", log, repo_venv(self.repo))
        self.assertEqual(status, "passed")
        self.assertEqual(log.read_text().split(), [str(venv.resolve())] * 2)

    @unittest.skipUnless(shutil.which("bwrap"), "needs bubblewrap")
    async def test_missing_test_runner_reports_could_not_start(self):
        report = await self.trip(Swarm(winner=1), 1, "no-such-test-runner")
        row = report["comparison"]["variants"][0]
        self.assertEqual(row["tests"], "unavailable")
        self.assertEqual(report["comparison"]["winner"], 1)
        self.assertIn("could not start", (self.out / "variants/1/test.log").read_text())

    def test_backend_permissions(self):
        codex = command("codex", True, write=True)
        self.assertIn("--ignore-user-config", codex)
        self.assertIn("--ignore-rules", codex)
        policy = next(a for a in codex if a.startswith("permissions.trip.filesystem"))
        self.assertIn('":workspace_roots"="write"', policy)
        self.assertEqual(policy.count('"write"'), 1)
        claude = command("claude", True, write=True)
        self.assertIn("--restricted", claude)
        self.assertIn("Read,Glob,Grep,Edit,Write", claude)
        events = '{"item":{"type":"file_change"}}\n{"item":{"type":"agent_message","text":"ok"}}'
        self.assertEqual(codex_reply(events, True, write=True), "ok")
        with self.assertRaises(ValueError):
            codex_reply(events, True)

    def test_backend_environment_keeps_proxy_but_not_secrets(self):
        proxy = {"HTTPS_PROXY": "http://proxy.invalid:3128", "no_proxy": "localhost"}
        with patch.dict(os.environ, proxy | {"GITHUB_TOKEN": "secret"}), \
                tempfile.TemporaryDirectory() as root:
            env = environment("claude", Path(root))
        self.assertEqual(env["HTTPS_PROXY"], proxy["HTTPS_PROXY"])
        self.assertEqual(env["no_proxy"], "localhost")
        self.assertNotIn("GITHUB_TOKEN", env)

    def test_cli(self):
        with redirect_stderr(io.StringIO()):
            for args in [["--variants", "5"], ["--variants", "0"], ["--test-cmd", "true"]]:
                with self.assertRaises(SystemExit) as stop:
                    main(["hello", *args])
                self.assertEqual(stop.exception.code, 2)
        backend = Swarm(None)
        with redirect_stdout(io.StringIO()) as output, patch(
            "trip.cli.invoke", lambda name, *args, **kwargs: backend(*args, **kwargs)
        ):
            main(["--variants", "hello", "--repo", str(self.repo), "--out", str(self.out)])
        self.assertEqual(len(backend.scratch), 4)
        self.assertIn("Winner 1 (no test suite ran)", output.getvalue())

    @unittest.skipUnless(shutil.which("bwrap"), "needs bubblewrap")
    def test_cli_winner(self):
        backend = Swarm()
        with redirect_stdout(io.StringIO()) as output, patch(
            "trip.cli.invoke", lambda name, *args, **kwargs: backend(*args, **kwargs)
        ):
            main(["hello", "--repo", str(self.repo), "--out", str(self.out),
                  "--variants", "1", "--test-cmd", "true"])
        self.assertIn(f"git -C {self.repo} apply {self.out}/variants/1/patch.diff", output.getvalue())
        self.assertEqual((self.repo / "todo.py").read_text(), "original")


class SwarmExampleTests(unittest.TestCase):
    def test_saved_run(self):
        out = Path(__file__).resolve().parents[1] / "examples/runs/swarm-python-slugify"
        report = json.loads((out / "trip-report.json").read_text(encoding="utf-8"))
        validate(report)
        self.assertEqual(markdown(report), (out / "trip-report.md").read_text(encoding="utf-8"))
        self.assertEqual(report["status"], "complete")
        self.assertEqual(len(report["comparison"]["variants"]), 4)
        pitches = {row["pitch"] for row in report["comparison"]["variants"]}
        self.assertEqual(report["comparison"]["distinct_pitches"], len(pitches))
        for row in report["comparison"]["variants"]:
            folder = out / "variants" / str(row["id"])
            self.assertEqual((folder / "patch.diff").stat().st_size, row["bytes"])
            self.assertTrue((folder / "test.log").stat().st_size)
