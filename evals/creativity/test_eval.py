import unittest
from pathlib import Path

from metrics import compare, spread


class Decision(unittest.TestCase):
    def test_claim(self):
        self.assertEqual(Path(__file__).with_name("PLAN.md").read_text().splitlines()[0],
                         '"At the same model and call budget, trip scores higher than a plain prompt on DAT, AUT originality and NoveltyBench distinctness."')

    def test_floor(self):
        base = [1, 3, 3, 3, 4]
        floor = spread(base)
        self.assertEqual(floor, 3)
        for delta in (-3, -1, 0, 3):
            self.assertEqual(compare([3 + delta]*5, base, floor), (delta, "no measurable difference"))
        self.assertEqual(compare([7]*5, base, floor), (4, "better"))
        self.assertEqual(compare([-1]*5, base, floor), (-4, "worse"))
        self.assertEqual(compare(base, base, spread(base[:4]))[1], "inconclusive")


class Harness(unittest.IsolatedAsyncioTestCase):
    async def test_budgets(self):
        import json
        from unittest.mock import patch
        from generate import ARMS, sample, schedule

        prompts = []
        async def fake(stage, prompt, instructions="", timeout=120):
            prompts.append((prompt, instructions))
            return dict(stage=stage, output=json.dumps("arm eyes feet hand head leg body cat dog fox".split()))

        self.assertEqual([arm for _, arm in schedule(False)], list(ARMS)*5)
        with patch("generate.call", fake):
            for arm, count in zip(ARMS, (1, 5, 1, 5)):
                row = await sample("dat", arm)
                self.assertNotIn("failure", row)
                self.assertEqual(len(row["calls"]), count)
        self.assertEqual([x[0] for x in prompts[:5]], [prompts[0][0]]*5)
        self.assertIn("# Microdose", prompts[6][1])
        self.assertEqual(len(set(x[0] for x in prompts[7:11])), 4)
        self.assertIn("Sitter", prompts[-1][0])

    def test_format(self):
        from generate import valid, PRIVATE, OBJECTS
        self.assertFalse(valid("dat", ["one"]*9))
        self.assertFalse(valid("dat", ["two words"]*10))
        self.assertFalse(valid("aut", dict.fromkeys(OBJECTS, ["x", "x", "y"])))
        self.assertTrue(valid("aut", dict.fromkeys(OBJECTS, ["x", "y", "z"])))
        self.assertTrue(PRIVATE.search("@example"))

    def test_failures(self):
        from score import score
        self.assertEqual(score("aut", [{"failure": "format"}], None)["score"], None)
        with self.assertRaises(ValueError):
            score("noveltybench", [{}]*9, None)


class Summary(unittest.TestCase):
    def test_scored_files(self):
        import hashlib
        import json
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        import summarize
        from generate import ARMS, CACHE, EFFORT, MODEL, TESTS, save

        CACHE.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=CACHE) as tmp, patch.multiple(
                summarize, CACHE=Path(tmp), RESULTS=Path(tmp)/"results"):
            for test in TESTS:
                for arm in ("calibration", *ARMS):
                    for n in range(1, 6):
                        rel = Path(test) / arm / f"run-{n}.json"
                        raw = summarize.RESULTS / rel
                        name = "plain" if arm == "calibration" else arm
                        call = dict(usage=dict(input_tokens=10, cached_input_tokens=8,
                                               output_tokens=5, reasoning_output_tokens=1))
                        save(raw, dict(test=test, arm=name, run=n, model=MODEL, effort=EFFORT,
                                       samples=[dict(calls=[call])]))
                        value = None if arm == "microdose" and n == 1 else n
                        save(Path(tmp)/"scores"/rel, dict(score=value, sha256=hashlib.sha256(raw.read_bytes()).hexdigest()))
            summarize.summarize(True)
            summarize.summarize()
            result = json.loads((summarize.RESULTS / "summary.json").read_text())["dat"]
            self.assertEqual(result["noise_floor"], 4)
            self.assertEqual(result["microdose"]["failures"], 1)
            self.assertEqual(result["plain"]["tokens"], 75)
            raw.write_text(raw.read_text()+" ")
            with self.assertRaisesRegex(ValueError, "stale score"):
                summarize.summarize()
