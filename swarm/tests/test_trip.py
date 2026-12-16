import asyncio
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from functools import partial
from pathlib import Path
from unittest.mock import Mock, patch

from jsonschema import Draft202012Validator

from trip.backends import codex_reply, environment, invoke
from trip.cli import main, markdown
from trip.pipeline import DOSES, FACT_SHEET_CHARS, OPERATORS, PROMPTS, SCHEMA, run, validate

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
            reply = dict(goal="ship", constraints="local", success="it works",
                         fact_sheet=[dict(file="todo.py", fact="has a CLI")],
                         boundaries=["local only"], starting_doses=data["starting_doses"])
        elif phase == "psychonaut":
            assert DOSES[str(data["dose"])] in prompt
            self.active += 1
            self.peak = max(self.peak, self.active)
            await asyncio.sleep(0)
            self.active -= 1
            name = next(name for name, text in OPERATORS.items() if text in prompt)
            reply = [dict(title=f"{name} {n}", pitch="try it") for n in (1, 2)]
        elif phase == "check":
            reply = [dict(id=c["id"], novelty=5, usefulness=4, feasibility=3,
                          grounded=True, crossing=None, file="todo.py",
                          grounding="stores JSON", feedback=f"push idea {c['id']}")
                     for c in reversed(data["ideas"])]
        elif phase == "critic":
            reply = [dict(id=c["id"], failure="oops", check="try twice") for c in data["ideas"]]
        elif phase == "sitter":
            reply = [
                dict(id=c["id"], best_id=c["id"], novelty=1, usefulness=5, feasibility=3,
                     verdict=["keeper", "wildcard"][i] if i < 2 else "kill",
                     reason=f"reason {c['id']}", file="todo.py", grounding="stores JSON")
                for i, c in enumerate(reversed(data["ideas"]))
            ]
        else:
            reply = dict(experiment="try one run", first_step="wire a flag")
        if self.change:
            self.change(phase, reply)
        if phase == "sitter":
            for row in reply:
                if row["verdict"] == "keeper":
                    row.update(plain_title=f"Change {row['id']}",
                               plain_summary="Add a filter in todo.py. Test an empty list.")
        return json.dumps(reply)


class PipelineTests(unittest.IsolatedAsyncioTestCase):
    async def test_full_trip(self):
        fake = Fake()
        report = await run("weird", REPO, 8, fake, 5)
        self.assertEqual(fake.peak, 8)
        self.assertEqual([stage for stage, *_ in fake.calls],
                         ["brief"] + ["psychonaut"] * 8 + ["check", "critic", "sitter", "integration"])
        self.assertEqual([r for _, r, _ in fake.calls if r], [REPO, REPO, REPO])
        self.assertEqual(fake.calls[0][2]["top_level"], ["todo.py"])
        self.assertIn("critique", fake.calls[-2][2]["ideas"][0])
        self.assertEqual(fake.calls[-1][2]["winner"]["id"], 16)
        self.assertEqual(len({c["operator"] for c in report["ideas"] + [report["wildcard"]] + report["graveyard"]}), 8)
        self.assertEqual(report["status"], "complete")
        graveyard = markdown(report).split("## Graveyard")[1].split("## Integration")[0]
        for i, card in enumerate(report["graveyard"]):
            self.assertEqual(card["id"], 14 - i)
            self.assertIn(card["idea"]["title"], graveyard)
            self.assertIn(f"**reason {14-i}**", graveyard)
        self.assertEqual(graveyard.count("### "), 14)

    async def test_scout_caps_whole_facts_and_shares_them_without_tools(self):
        facts = [dict(file="todo.py", fact=f"Fact {n} " + "é" * 50) for n in range(20)]

        def change(stage, reply):
            if stage == "brief":
                reply["fact_sheet"] = facts

        fake = Fake(change=change)
        report = await run("weird", REPO, 2, fake, 5)
        sheet = report["brief"]["fact_sheet"]
        self.assertTrue(0 < len(sheet) < len(facts))
        self.assertEqual(sheet, facts[:len(sheet)])
        self.assertLessEqual(len(json.dumps(sheet)), FACT_SHEET_CHARS)
        self.assertIn(sheet[0]["fact"], markdown(report))
        for stage, repo, data in fake.calls:
            if stage == "psychonaut":
                self.assertIsNone(repo)
                self.assertEqual(data["brief"]["fact_sheet"], sheet)

    async def test_scout_requires_real_files_inside_repo(self):
        for file in ("fantasy.py", "unverified", ".", "../toy-repo/todo.py", str(REPO / "todo.py")):
            def change(stage, reply):
                if stage == "brief":
                    reply["fact_sheet"][0]["file"] = file

            fake = Fake(change=change)
            with self.subTest(file=file), self.assertRaises(ValueError):
                await run("weird", REPO, 1, fake, 5)
            self.assertTrue(all(stage == "brief" for stage, *_ in fake.calls))

    async def test_one_mechanism_cannot_fill_keeper_or_wildcard_slots(self):
        def duplicates(stage, rows):
            if stage == "sitter":
                for row, verdict in zip(rows, ["keeper", "keeper", "wildcard", "kill"]):
                    row.update(best_id=3, verdict=verdict)

        fake = Fake(change=duplicates)
        report = await run("weird", REPO, 2, fake, 5)
        self.assertEqual([c["id"] for c in report["ideas"]], [3])
        self.assertEqual(fake.calls[-1][2]["winner"]["id"], 3)
        self.assertEqual([c["id"] for c in report["graveyard"]], [4, 2, 1])
        for card in report["graveyard"]:
            self.assertEqual(card["decision"]["verdict"], "kill")
            self.assertEqual(card["decision"]["reason"], "duplicate of #3")
        text = markdown(report)
        self.assertIn("Pitch #3", text.split("## Wildcard")[0])
        self.assertIn("## Wildcard\n\nNone survived.", text)
        self.assertEqual(text.split("## Graveyard")[1].count("duplicate of #3"), 3)

    async def test_short_ranking_does_not_pad_with_kills(self):
        report = await run("weird", REPO, 2, Fake(), 5)
        self.assertEqual([c["decision"]["verdict"] for c in report["ideas"][:3]],
                         ["keeper"])
        self.assertEqual(report["wildcard"]["decision"]["verdict"], "wildcard")
        keepers = markdown(report).split("## Keepers")[1].split("## Wildcard")[0]
        self.assertEqual(keepers.count("### "), 1)
        for card in report["graveyard"]:
            self.assertNotIn(card["idea"]["title"], keepers)

    async def test_plain_top_three_and_separate_wildcard(self):
        def change(stage, rows):
            if stage == "sitter":
                for row, verdict in zip(rows, ["keeper"] * 3 + ["wildcard"]):
                    row["verdict"] = verdict

        report = await run("weird", REPO, 2, Fake(change=change), 5)
        self.assertEqual([c["id"] for c in report["ideas"]], [4, 3, 2])
        self.assertEqual(report["wildcard"]["id"], 1)
        self.assertEqual(report["graveyard"], [])
        log, rest = markdown(report).split("## Keepers")
        keepers, wildcard = rest.split("## Wildcard")
        for rank, card in enumerate(report["ideas"], 1):
            self.assertIn(card["idea"]["title"], log)
            self.assertNotIn(card["idea"]["title"], keepers)
            self.assertIn(f"{rank}. Change {card['id']}", keepers)
            self.assertIn(card["decision"]["plain_summary"], keepers)
        self.assertIn(report["wildcard"]["idea"]["title"], wildcard)
        self.assertIn("Try to disprove Change 4", wildcard)
        for key in ("plain_title", "plain_summary"):
            decision = report["ideas"][0]["decision"]
            value = decision.pop(key)
            with self.assertRaises(ValueError):
                validate(report)
            decision[key] = value
        report["ideas"][1] = report.pop("wildcard")
        with self.assertRaises(ValueError):
            validate(report)

    async def test_no_keeper_after_critique(self):
        def reject(stage, rows):
            if stage == "sitter":
                for row in rows:
                    row["verdict"] = "kill"

        fake = Fake(change=reject)
        report = await run("weird", REPO, 1, fake, 5)
        self.assertEqual(report["ideas"], [])
        self.assertEqual(len(report["graveyard"]), 2)
        self.assertEqual(fake.calls[-1][0], "sitter")
        self.assertNotIn("integration", report)

    async def test_invalid_mechanism_groups_and_rankings(self):
        for verdicts, best_ids in [
            (["keeper", "kill"], [3, 4]),
            (["wildcard", "kill"], [4, 3]),
            (["keeper", "wildcard", "keeper"], [4, 3, 2]),
            (["keeper"] * 4, [4, 3, 2, 1]),
        ]:
            def change(stage, rows):
                if stage == "sitter":
                    for row, verdict, best in zip(rows, verdicts, best_ids):
                        row.update(verdict=verdict, best_id=best)

            with self.subTest(verdicts=verdicts), self.assertRaisesRegex(ValueError, "best_id|wildcard"):
                await run("weird", REPO, 2, Fake(change=change), 5)

    async def test_independent_steers(self):
        def change(stage, rows):
            if stage == "check":
                for row in rows:
                    if row["id"] == 1:
                        row["crossing"] = "Respect no writes. This writes to disk."
                    elif row["id"] <= 4:
                        row["usefulness"] = 1
                    elif row["id"] <= 6:
                        row["novelty"] = 3

        fake = Fake(change=change)
        report = await run("weird", REPO, 3, fake, 5, boundaries=["no writes", "no network"])
        validate(report)
        self.assertEqual(report["rounds_used"], 2)
        self.assertEqual(report["stop_reason"], "novel_keeper")
        self.assertEqual(report["bad_trips"], [1])
        self.assertEqual(report["brief"]["boundaries"][:2], ["no writes", "no network"])
        paths = list(report["dose_paths"].values())
        self.assertEqual([[s["dose"] for s in path] for path in paths], [[2, 1], [2, 3], [2, 2]])
        pitches = [data for stage, _, data in fake.calls if stage == "psychonaut"]
        for path, action, data in zip(paths, ["sober up", "trip more", "hold"], pitches[3:]):
            self.assertTrue(path[0]["steer"].startswith(action))
            self.assertEqual(data["steer"], path[0]["steer"])
            self.assertEqual(data["dose"], path[1]["dose"])
            self.assertEqual(data["previous"], [
                {"title": f"{name} {n}", "pitch": "try it"} for name in list(OPERATORS)[:3] for n in (1, 2)
            ])
            self.assertNotIn("stores JSON", json.dumps(data))
        self.assertIn("no writes", paths[0][0]["steer"])
        self.assertIn("writes to disk", markdown(report))
        self.assertEqual(report["graveyard"][-1]["decision"]["verdict"], "kill")
        self.assertEqual(sorted(c["id"] for c in report["ideas"] + [report["wildcard"]] + report["graveyard"]), list(range(1, 13)))
        for stage, _, data in fake.calls:
            if stage in ("critic", "sitter"):
                self.assertNotIn(1, [c["id"] for c in data["ideas"]])

    async def test_dose_ceiling_and_fixed(self):
        def boring(stage, rows):
            if stage == "brief":
                rows["starting_doses"]["inversion"] = 4
            if stage == "check":
                for row in rows:
                    row["novelty"] = 1

        for dose, expected, stop in [("adaptive", [4, 5], "max_dose"), (2, [2, 2, 2], "max_rounds")]:
            report = await run("weird", REPO, 1, Fake(change=boring), 5, dose=dose)
            path = report["dose_paths"]["inversion"]
            self.assertEqual([s["dose"] for s in path], expected)
            self.assertEqual(report["stop_reason"], stop)
            self.assertTrue(all(s["steer"].startswith("trip more") for s in path))

    async def test_bad_trips_hit_floor_and_stay_buried(self):
        def cross(stage, rows):
            if stage == "check":
                for row in rows:
                    row["crossing"] = "leaks data"

        fake = Fake(change=cross)
        report = await run("weird", REPO, 1, fake, 5)
        self.assertEqual([s["dose"] for s in report["dose_paths"]["inversion"]], [2, 1, 1])
        self.assertEqual(report["stop_reason"], "max_rounds")
        self.assertEqual(len(report["bad_trips"]), 6)
        self.assertEqual(report["ideas"], [])
        self.assertEqual(len(report["graveyard"]), 6)
        self.assertTrue(all(c["decision"]["verdict"] == "kill" for c in report["graveyard"]))
        self.assertNotIn("critic", [stage for stage, *_ in fake.calls])
        self.assertIn("No keeper survived", markdown(report))

    async def test_one_survivor(self):
        def change(stage, rows):
            if stage == "check":
                rows[0]["crossing"] = "needs network"

        report = await run("weird", REPO, 1, Fake(change=change), 5)
        self.assertEqual(report["stop_reason"], "novel_keeper")
        self.assertEqual([c["decision"]["verdict"] for c in report["ideas"]], ["keeper"])
        self.assertEqual([c["id"] for c in report["graveyard"]], [2])
        self.assertTrue(report["dose_paths"]["inversion"][0]["steer"].startswith("sober up"))
        report["ideas"][0].pop("critique")
        with self.assertRaises(ValueError):
            validate(report)

    async def test_novel_but_unsupported(self):
        def unsupported(stage, rows):
            if stage == "check":
                rows[0]["grounded"] = False
                rows[1]["file"] = "unverified"

        report = await run("weird", REPO, 1, Fake(change=unsupported), 5, max_rounds=2)
        self.assertEqual(report["rounds_used"], 2)
        self.assertEqual(report["stop_reason"], "max_rounds")
        self.assertFalse(report["bad_trips"])
        self.assertNotIn("integration", report)

    async def test_check_timeout(self):
        report = await run("weird", REPO, 1, Fake(slow="check"), 0.1)
        self.assertEqual(report["stop_reason"], "time_budget")
        self.assertEqual(report["stopped_at"], "check")
        self.assertEqual(len(report["ideas"]), 2)
        self.assertIn("awaiting check", markdown(report))

    async def test_loop_schema(self):
        report = await run("weird", REPO, 1, Fake(), 5)
        self.assertEqual(report["stop_reason"], "novel_keeper")
        self.assertEqual(report["rounds_used"], 1)
        for key in ("rounds_used", "stop_reason", "bad_trips", "dose_paths"):
            with self.assertRaises(ValueError):
                validate({k: v for k, v in report.items() if k != key})
        for key, value in [("dose", 0), ("dose", 6), ("steer", "two\nlines")]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                step = dict(round=1, dose=2, steer="hold")
                step[key] = value
                validate(step, "step")

    async def test_schema(self):
        Draft202012Validator.check_schema(SCHEMA)
        report = await run("weird", REPO, 2, Fake(), 5)
        card = report["graveyard"].pop()
        report["ideas"].append(card)
        with self.assertRaises(ValueError):
            validate(report)
        card["decision"]["verdict"] = "wildcard"
        with self.assertRaises(ValueError):
            validate(report)
        for stage, value in [("psychonaut", []), ("critic", [{}]), ("integration", None)]:
            with self.assertRaises(ValueError):
                validate(value, stage)

    async def test_bad_round_check(self):
        for field, value, error in [
            ("id", 1, "exactly once"), ("file", "fantasy.py", "real repo file"),
            ("grounded", "yes", "grounded"), ("feedback", "  ", "feedback"),
            ("crossing", "", "crossing"), ("novelty", 6, "novelty"),
        ]:
            def change(stage, rows):
                if stage == "check":
                    rows[0][field] = value

            with self.subTest(field=field), self.assertRaisesRegex(ValueError, error):
                await run("weird", REPO, 1, Fake(change=change), 5)

    async def test_bad_starting_dose(self):
        for doses in [{}, {"inversion": 6}, {"absurd": 2}]:
            def change(stage, data):
                if stage == "brief":
                    data["starting_doses"] = doses

            with self.subTest(doses=doses), self.assertRaisesRegex(ValueError, "brief"):
                await run("weird", REPO, 1, Fake(change=change), 5)

    async def test_normalize_one_line_fields(self):
        def change(stage, rows):
            if stage == "sitter":
                rows[0]["reason"] = "  Works\r\n  with\tthis file. "
            if stage == "check":
                rows[1]["feedback"] = "Go\nfurther"

        report = await run("weird", REPO, 1, Fake(change=change), 5)
        self.assertEqual(report["ideas"][0]["decision"]["reason"], "Works with this file.")
        self.assertEqual(report["dose_paths"]["inversion"][0]["steer"], "hold — Go further")
        self.assertEqual(report["usage"]["retries"], 0)

    async def test_retry_malformed_reply_once(self):
        fake = Fake()
        attempts = 0

        async def broken(prompt, repo):
            nonlocal attempts
            result = await fake(prompt, repo)
            if PROMPTS["psychonaut"] in prompt:
                attempts += 1
                if attempts == 1 or attempts > 2:
                    return '[{"title":'
            return result

        report = await run("weird", REPO, 1, broken, 5)
        self.assertEqual(report["usage"], {"calls": len(fake.calls), "retries": 1})
        self.assertEqual(attempts, 2)
        self.assertEqual(fake.calls[1], fake.calls[2])
        self.assertEqual(len(report["dose_paths"]["inversion"]), 1)
        with self.assertRaisesRegex(ValueError, "inversion"):
            await run("weird", REPO, 1, broken, 5)
        self.assertEqual(attempts, 4)

    async def test_text_after_the_json_value_is_ignored_without_a_retry(self):
        fake = Fake()

        async def chatty(prompt, repo):
            return await fake(prompt, repo) + "\n\nLet me know if you want more."

        report = await run("weird", REPO, 2, chatty, 5)
        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["usage"], {"calls": len(fake.calls), "retries": 0})

    async def test_trailing_text_does_not_excuse_a_bad_value(self):
        fake = Fake()
        attempts = 0

        async def extra_key(prompt, repo):
            nonlocal attempts
            reply = await fake(prompt, repo)
            if PROMPTS["brief"] in prompt:
                attempts += 1
                reply = reply[:-1] + ', "assumptions": []}'
            return reply + "\nDone."

        with self.assertRaisesRegex(ValueError, "assumptions"):
            await run("weird", REPO, 1, extra_key, 5)
        self.assertEqual(attempts, 2)

    async def test_leading_prose_is_still_malformed(self):
        fake = Fake()

        async def preamble(prompt, repo):
            return "Here you go: " + await fake(prompt, repo)

        with self.assertRaisesRegex(ValueError, "brief"):
            await run("weird", REPO, 1, preamble, 5)

    async def test_wrong_id_list_gets_one_counted_repair_in_every_id_stage(self):
        for stage in ("check", "critic", "sitter"):
            fake = Fake()
            prompts = []
            broken = []

            async def reply(prompt, repo):
                text = await fake(prompt, repo)
                if PROMPTS[stage] in prompt:
                    prompts.append(prompt)
                    if not broken:
                        broken.append(1)
                        value = json.loads(text)
                        value[0]["id"] = value[1]["id"]
                        return json.dumps(value)
                return text

            with self.subTest(stage=stage):
                report = await run("weird", REPO, 2, reply, 5)
                self.assertEqual(report["status"], "complete")
                self.assertEqual(report["usage"], {"calls": len(fake.calls), "retries": 1})
                self.assertEqual(len(prompts), 2)
                self.assertIn("exactly once", prompts[1].split("Input JSON")[0])
                self.assertIn("[1, 2, 3, 4]", prompts[1].split("Input JSON")[0])
                self.assertNotIn("exactly once", prompts[0].split("Input JSON")[0])

    async def test_second_wrong_id_list_still_fails(self):
        def omit(stage, rows):
            if stage == "check":
                rows.pop()

        fake = Fake(change=omit)
        with self.assertRaisesRegex(ValueError, "check: expected every idea id exactly once"):
            await run("weird", REPO, 2, fake, 5)
        self.assertEqual(sum(1 for stage, *_ in fake.calls if stage == "check"), 2)

    async def test_id_repair_respects_the_time_budget(self):
        fake = Fake()
        clock = {"slow": False}

        async def late(prompt, repo):
            text = await fake(prompt, repo)
            if PROMPTS["check"] in prompt:
                clock["slow"] = not clock["slow"]
                if clock["slow"]:
                    await asyncio.sleep(0.2)
                    return json.dumps(json.loads(text)[:1])
            return text

        report = await run("weird", REPO, 2, late, 0.1)
        self.assertEqual(report["stopped_at"], "check")

    async def test_unrankable_sitter_reply_gets_one_corrective_retry(self):
        fake = Fake()
        seen = []

        async def reorder(prompt, repo):
            text = await fake(prompt, repo)
            if PROMPTS["sitter"] in prompt:
                seen.append(prompt)
                if len(seen) == 1:
                    rows = json.loads(text)
                    rows[0]["verdict"] = "wildcard"
                    rows[1].update(verdict="keeper", plain_title="Late keeper", plain_summary="Filter todo.py.")
                    return json.dumps(rows)
            return text

        report = await run("weird", REPO, 2, reorder, 5)
        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["usage"]["retries"], 1)
        self.assertIn("broke a rule", seen[1].split("Input JSON")[0])
        self.assertIn("ranked keepers", seen[1].split("Input JSON")[0])
        self.assertNotIn("broke a rule", seen[0])

    async def test_unrankable_sitter_reply_twice_still_fails(self):
        def always(stage, rows):
            if stage == "sitter":
                rows[0]["verdict"] = "wildcard"
                rows[1].update(verdict="keeper", plain_title="Late keeper", plain_summary="Filter todo.py.")

        fake = Fake(change=always)
        with self.assertRaisesRegex(ValueError, "sitter: expected up to three ranked keepers"):
            await run("weird", REPO, 2, fake, 5)
        self.assertEqual(sum(1 for stage, *_ in fake.calls if stage == "sitter"), 2)

    async def test_ungrounded_check_file_gets_one_corrective_retry(self):
        fake = Fake()
        seen = []

        async def fantasy(prompt, repo):
            text = await fake(prompt, repo)
            if PROMPTS["check"] in prompt:
                seen.append(prompt)
                if len(seen) == 1:
                    rows = json.loads(text)
                    rows[0]["file"] = "fantasy.py"
                    return json.dumps(rows)
            return text

        report = await run("weird", REPO, 1, fantasy, 5, max_rounds=1)
        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["usage"]["retries"], 1)
        self.assertIn("real repo file", seen[1].split("Input JSON")[0])

    async def test_bad_sitter(self):
        for field, value, error in [
            ("novelty", 6, "novelty"), ("usefulness", True, "usefulness"),
            ("feasibility", 0, "feasibility"), ("reason", "  ", "reason"),
            ("file", "../toy-repo/../../pyproject.toml", "real repo file"),
            ("file", "fantasy.py", "real repo file"), ("verdict", "bogus", "verdict"),
            ("best_id", 99, "representative"),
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


class BriefPromptTests(unittest.TestCase):
    def test_every_instruction_has_a_field_in_the_strict_schema(self):
        fields = SCHEMA["$defs"]["briefFields"]["properties"]
        self.assertNotIn("assumptions", fields)
        self.assertIn("assumptions in constraints", PROMPTS["brief"])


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
                sitter = any(PROMPTS[k] in prompt for k in ("brief", "check", "sitter"))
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
        self.assertEqual(len(homes), 7 if name == "codex" else 0)
        self.assertEqual(len(empty_dirs), 4)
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

    def test_claude_keeps_the_provider_variables_it_needs_and_codex_gets_none(self):
        provider = {
            "ANTHROPIC_BASE_URL": "https://gateway.invalid", "ANTHROPIC_MODEL": "m",
            "CLAUDE_CODE_USE_BEDROCK": "1", "CLAUDE_CODE_USE_VERTEX": "1",
            "AWS_PROFILE": "p", "AWS_REGION": "r", "AWS_SECRET_ACCESS_KEY": "s",
            "ANTHROPIC_VERTEX_PROJECT_ID": "v", "CLOUD_ML_REGION": "c",
            "GOOGLE_APPLICATION_CREDENTIALS": "/creds.json",
        }
        with tempfile.TemporaryDirectory() as directory, \
                patch.dict(os.environ, {**provider, "UNRELATED_SECRET": "x", "AWSOME": "x",
                                        "ANTHROPIC_VERTEX": "x", "CODEX_HOME": directory}):
            (Path(directory) / "auth.json").write_text("{}")
            claude = environment("claude", Path(directory))
            self.assertEqual({k: v for k, v in claude.items() if k in provider}, provider)
            self.assertNotIn("UNRELATED_SECRET", claude)
            self.assertNotIn("AWSOME", claude)
            self.assertNotIn("ANTHROPIC_VERTEX", claude)
            root = Path(directory) / "codex-root"
            root.mkdir()
            self.assertFalse(set(provider) & set(environment("codex", root)))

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

    def test_flags(self):
        for flag in ("--psychonauts", "--explorers"):
            fake = Fake()
            with tempfile.TemporaryDirectory() as directory, redirect_stdout(io.StringIO()):
                with patch("trip.cli.invoke", lambda backend, prompt, repo: fake(prompt, repo)):
                    main(["problem", "--repo", str(REPO), flag, "1", "--dose", "3",
                          "--boundary", "one", "--boundary", "two", "--max-rounds", "1",
                          "--out", directory])
                report = json.loads((Path(directory) / "trip-report.json").read_text())
                self.assertEqual(report["brief"]["starting_doses"], {"inversion": 3})
                self.assertEqual(report["brief"]["boundaries"][:2], ["one", "two"])

    def test_default_backend_follows_what_is_installed(self):
        for found, expected in (({"codex", "claude"}, "codex"), ({"claude"}, "claude"),
                                ({"codex"}, "codex"), (set(), "codex")):
            seen = []
            with tempfile.TemporaryDirectory() as directory, redirect_stdout(io.StringIO()):
                with patch("trip.cli.shutil.which", lambda name: name if name in found else None), \
                        patch("trip.cli.invoke", lambda backend, prompt, repo: seen.append(backend) or Fake()(prompt, repo)):
                    main(["problem", "--repo", str(REPO), "--psychonauts", "1", "--max-rounds", "1",
                          "--out", directory])
            self.assertEqual(set(seen), {expected}, found)

    def test_default_budget_fits_the_measured_run_on_each_backend(self):
        for backend, variants, expected in (("claude", [], 600), ("codex", [], 450),
                                            ("claude", ["--variants", "2"], 840),
                                            ("codex", ["--variants", "2"], 690)):
            seen = []

            async def fake_run(problem, repo, psychonauts, call, budget, **kwargs):
                seen.append(budget)
                return {"status": "complete", "usage": {}, "problem": problem, "ideas": [],
                        "dose_mode": "adaptive", "dose_paths": {}, "rounds_used": 0, "bad_trips": [],
                        "stop_reason": "max_rounds", "graveyard": [],
                        "comparison": {"variants": [], "test_cmd": None, "distinct_pitches": 0, "winner": None}}

            with self.subTest(backend=backend, variants=variants), tempfile.TemporaryDirectory() as directory, \
                    redirect_stdout(io.StringIO()), patch("trip.cli.run", fake_run):
                main(["problem", "--repo", str(REPO), "--backend", backend, *variants, "--out", directory])
                main(["problem", "--repo", str(REPO), "--backend", backend, *variants,
                      "--budget-seconds", "77", "--out", directory])
            self.assertEqual(seen, [expected, 77])

    def test_help_states_the_defaults(self):
        out = io.StringIO()
        with redirect_stdout(out), self.assertRaises(SystemExit):
            main(["--help"])
        text = " ".join(out.getvalue().split())
        self.assertIn("600 on claude, 450 on codex, plus 240 with --variants", text)

    def test_bad_args(self):
        for args in [["--brief", "also"], ["--explorers", "9"], ["--budget-seconds", "nan"],
                     ["--psychonauts", "0"], ["--dose", "6"], ["--dose", "0"],
                     ["--max-rounds", "4"], ["--max-rounds", "0"], ["--boundary", " "]]:
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stop:
                main(["problem", *args])
            self.assertEqual(stop.exception.code, 2)


class ExampleTests(unittest.TestCase):
    def test_saved_loops(self):
        for base in (REPO.parent / "runs").glob("loop-*"):
            with self.subTest(run=base.name):
                report = json.loads((base / "trip-report.json").read_text(encoding="utf-8"))
                validate(report)
                self.assertEqual((base / "trip-report.md").read_text(encoding="utf-8"), markdown(report))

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
