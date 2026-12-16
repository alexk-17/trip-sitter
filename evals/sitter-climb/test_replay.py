import json
import unittest
from pathlib import Path
from unittest.mock import patch

from candidates import CHANGES, candidate

from replay import EVALS, HERE, pipeline, read, replay, restore, saved_ids
from split import freeze


class ReplayTests(unittest.IsolatedAsyncioTestCase):
    def test_split(self):
        split = read(HERE / "split.json")
        self.assertEqual(freeze(), split)
        dev, test = split["dev"], split["held_out"]
        self.assertEqual((len(dev), len(test)), (26, 8))
        self.assertEqual(len({p["path"] for p in dev + test}), 34)
        self.assertTrue({p["project"] for p in dev}.isdisjoint(p["project"] for p in test))
        for pool in dev + test:
            report = read(EVALS / pool["path"])["report"]
            context, cards = restore(report)
            self.assertEqual(context, dict(problem=report["problem"], brief=report["brief"]))
            self.assertEqual([c["id"] for c in cards], sorted(c["id"] for c in cards))
            self.assertTrue(all(pipeline.eligible(c["check"]) and "critique" in c
                                and "decision" not in c for c in cards))

    async def test_saved_reply(self):
        row = read(EVALS / "coding-v2/results/ideas/log.c-1-trip.json")
        report = row["report"]
        context, cards = restore(report)
        call = []

        async def backend(prompt, repo):
            call.append(prompt)
            self.assertIn(pipeline.PROMPTS["sitter"], prompt)
            self.assertIn(pipeline.REPO_CHECK, prompt)
            self.assertEqual(json.loads(prompt.split("Input JSON\n")[1]), dict(**context, ideas=cards))
            selected = report["ideas"] + [report["wildcard"]] + report["graveyard"]
            return json.dumps([dict(c["decision"], best_id=c["id"]) for c in selected if "critique" in c])

        with patch.object(pipeline, "check_files"):
            output = await replay(report, Path("."), backend, pipeline.PROMPTS["sitter"])
        self.assertEqual(len(call), 1)
        self.assertEqual(output["ideas"], row["ideas"])
        self.assertEqual(output["ids"], saved_ids(report))

    def test_candidates(self):
        prompt = pipeline.PROMPTS["sitter"]
        for name in CHANGES:
            changed = candidate(prompt, name)
            self.assertIn("Kill ideas that depend on unsupported facts.", changed)
            self.assertIn("Never pad the list.", changed)
            self.assertIn("Every keeper and", changed)
            self.assertIn("plain_summary", changed)
            self.assertNotEqual(prompt, changed)
            prompt = changed

    def test_incomplete(self):
        report = read(EVALS / "coding-v2/results/ideas/log.c-1-trip.json")["report"]
        del report["ideas"][0]["critique"]
        with self.assertRaises(ValueError):
            restore(report)
        report["ideas"].pop()
        with self.assertRaises(ValueError):
            restore(report)
