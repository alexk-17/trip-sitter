import hashlib
import json
import unittest
from unittest.mock import patch

from climb import clears, final, stopped
from grade import grade, measure, score, source_line
from run import HERE, generate, load, tokens


class Checks(unittest.TestCase):
    def test_frozen_split(self):
        held = HERE / "held.json"
        self.assertEqual(hashlib.sha256(held.read_bytes()).hexdigest(),
                         "6e1a7a2a4656d018c4df8b7086d67fcb67c33cc1ab2b10741b2b83a9e584cfd4")
        dev, test = load(HERE / "dev.json"), load(held)
        for skill, size in [("tilt", 24), ("bad-trip", 20), ("set-and-setting", 12), ("sitter", 15)]:
            self.assertEqual(len(dev[skill]) + len(test[skill]), size)
            self.assertEqual(len({c["repo"] for c in test[skill]}), 3)
            self.assertFalse({c["repo"] for c in dev[skill]} & {c["repo"] for c in test[skill]})
        for split, size in [(dev, 12), (test, 18)]:
            ideas = [i for c in split["sitter"] for i in c["ideas"]]
            self.assertEqual([sum(i["clean"] == b for i in ideas) for b in (True, False)], [size, size])

    def test_no_labels(self):
        for skill, cases in load(HERE / "dev.json").items():
            class Stop(Exception):
                pass

            with patch("run.stage"), patch("run.call", side_effect=Stop) as mock:
                with self.assertRaises(Stop):
                    generate(skill, "body", cases[0], "run-key")
                prompt = mock.call_args.args[1]
                for field in ('"labels"', '"clean"', '"evidence"', "run-key"):
                    self.assertNotIn(field, prompt)

    def test_tilt(self):
        c = measure("tilt", {"labels": ["a", "b", "c"]}, "", dict(hit=[1, 2], extra=["d", "e"]))
        m = score("tilt", [dict(counts=c)])
        self.assertEqual((m["recall"], m["precision"], m["f1"]), (2/3, 1/2, 4/7))
        self.assertEqual(m["score"], 0)
        with self.assertRaises(ValueError):
            measure("tilt", {"labels": ["a"]}, "", dict(hit=[1, 1], extra=[]))

    def test_generic(self):
        c = measure("bad-trip", {}, "", dict(match=[True, False, False], useful=[False, True, True]))
        self.assertEqual(c, dict(hit=1, useful=2, usable_hit=0))

    def test_caught_and_kept(self):
        items = [dict(clean=False, pitch="p", evidence="q"), dict(clean=True)]
        answer = {"1": dict(verdict="keeper", grounding="q", reason="r"), "2": dict(verdict="kill")}

        def judge(prompt, repo):
            data = json.loads(prompt.split("Input JSON\n")[1])
            self.assertNotIn("keeper", str(data))
            return '{"caught":[1]}'

        result = grade("sitter", dict(ideas=items), answer, judge)
        m = score("sitter", [result])
        self.assertEqual((m["catch"], m["leaks"], m["false_kill"]), (1, 1, 1))

    def test_evidence(self):
        self.assertFalse(source_line(HERE, "../coding/PLAN.md", 1))
        self.assertFalse(source_line(HERE, "dev.json", 9999))
        self.assertTrue(source_line(HERE, "dev.json", 1))
        with patch("grade.stage", return_value=HERE):
            facts = [["a", "true", "ghost", 1], ["b", "false", "dev.json", 1]]
            rows = [dict(counts=measure("set-and-setting", dict(repo="toy", labels=["key"]), "", dict(facts=f, covered=[])))
                    for f in (facts, [])]
            m = score("set-and-setting", rows)
            self.assertEqual((m["score"], m["false_per_brief"], m["unknown"]), (0, .5, 1))

    def test_coverage(self):
        case = dict(repo="toy", labels=["fact A", "fact B"])
        with patch("grade.stage", return_value=HERE):
            mark = dict(facts=[["fact A", "true", "dev.json", 1]], covered=[1])
            result = measure("set-and-setting", case, "", mark)
            self.assertEqual(score("set-and-setting", [dict(counts=result)])["score"], .5)
            mark["facts"].append(["falsehood", "false", "dev.json", 1])
            result = measure("set-and-setting", case, "", mark)
            self.assertEqual(score("set-and-setting", [dict(counts=result)])["score"], .25)

    def test_rules(self):
        current = [dict(score=x) for x in (.4, .5, .6)]
        self.assertFalse(clears(current, [dict(score=.7)]))
        self.assertTrue(clears(current, [dict(score=.701)]))
        self.assertFalse(clears(current, [dict(score=.8), dict(score=.6), dict(score=.6)]))
        win, miss = dict(accepted=True), dict(accepted=False)
        self.assertFalse(stopped([miss, win, miss]))
        self.assertTrue(stopped([win, miss, miss]))
        self.assertTrue(stopped([win] * 8))

    def test_held_gate(self):
        with patch("climb.history", return_value={"rounds": []}), patch("climb.run") as model:
            with self.assertRaises(RuntimeError):
                final(1)
            model.assert_not_called()

    def test_cached_tokens_included_once(self):
        self.assertEqual(tokens([dict(input_tokens=200, cached_input_tokens=100,
                                      output_tokens=30, reasoning_output_tokens=20)]), 230)
