import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path

import trial
from match import slots
from yield_analysis import analyze


class PoolTests(unittest.IsolatedAsyncioTestCase):
    def test_analysis(self):
        data = analyze()
        self.assertEqual(len(data["pools"]), 67)
        self.assertEqual(data["agreement"]["higher"], 18)
        self.assertEqual(data["primary"]["loss"], 34)
        self.assertEqual(sum(row["keepers"] for row in data["summaries"]["round"].values()), 77)
        self.assertEqual(len(slots("pains")), 16)

    def test_single_change(self):
        with TemporaryDirectory(dir=trial.run.CACHE) as tmp, patch.object(trial, "HERE", Path(tmp)):
            for arm, stage in [("one", None), ("fill", "sitter"), ("pains", "brief"), ("micro", "psychonaut")]:
                before = trial.pipeline.PROMPTS.copy()
                with patch.dict(trial.pipeline.PROMPTS):
                    trial.configure(arm)
                    changed = [k for k, v in before.items() if v != trial.pipeline.PROMPTS[k]]
                    self.assertEqual(changed, [stage] if stage else [])
                    if arm == "fill":
                        prompt = trial.pipeline.PROMPTS["sitter"]
                        self.assertIn("Only reserve a wildcard from the fourth", prompt)
                        self.assertIn("Kill ideas that depend on unsupported facts.", prompt)
                        self.assertIn("Kill every other member", prompt)

    async def test_one_retry(self):
        async def fail(self, calls, prompt, repo):
            calls.append({"access": "read"})
            raise TimeoutError

        calls = []
        with patch.object(trial.Session, "codex", fail):
            with self.assertRaises(TimeoutError):
                await trial.Trial.codex(object.__new__(trial.Trial), calls, "test")
        self.assertEqual([c["attempt"] for c in calls], [1, 2])
        self.assertTrue(all(c["timeout"] for c in calls))
        self.assertEqual(trial.used([dict(calls=calls)]), 600_000)
