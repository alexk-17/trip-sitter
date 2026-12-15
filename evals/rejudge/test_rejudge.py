import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import analyze
import prepare as p


class QueueTest(unittest.TestCase):
    def test_rewrite_coverage(self):
        names = {p.ident(pair, side) for pair in p.published().values() for side in p.SIDES}
        folder = p.HERE / "rewrites"
        self.assertEqual(len(names), 120)
        self.assertEqual({f.stem for f in folder.glob("*.json")}, names)
        for name in names:
            record = p.read(folder / f"{name}.json")
            self.assertEqual((record["model"], record["effort"]), ("gpt-6.3-astra", "high"))
            self.assertGreater(record["usage"]["output_tokens"], 0)

    def test_published_matches(self):
        expected = p.published()
        seen = set()
        for label in ("A", "B"):
            folder = p.HERE / label
            pairs = p.read(folder / "key.json")
            self.assertEqual(set(pairs), {f.stem for f in (folder / "queue").iterdir()})
            self.assertFalse(seen.intersection(pairs) or set(pairs).intersection(p.read(p.JUDGE / "key.json")))
            seen.update(pairs)
            matches = {}
            swaps = Counter()
            for code, pair in pairs.items():
                item = p.read(folder / "queue" / f"{code}.json")
                self.assertEqual(set(item), {"problem", "rubric", "X", "Y"})
                self.assertEqual(item["rubric"], p.RUBRIC)
                for side in p.SIDES:
                    name = p.ident(pair, side)
                    ideas = p.original(name)[:1] if label == "A" else p.rewritten(name)
                    self.assertEqual(item[side], ideas)
                if first := pair["reverse_of"]:
                    self.assertFalse(pairs[first]["reverse_of"])
                    self.assertEqual(pair, dict(pairs[first], X=pairs[first]["Y"], Y=pairs[first]["X"],
                                                reverse_of=first))
                    arm = "control" if pair["control"] else next(
                        pair[s]["arm"] for s in p.SIDES if pair[s]["arm"] != "trip")
                    swaps[arm] += 1
                else:
                    match = tuple(sorted(p.ident(pair, s) for s in p.SIDES))
                    self.assertNotIn(match, matches)
                    matches[match] = item["problem"], pair["control"]
            self.assertEqual(swaps, {"control": 8, "plain": 6, "plain-x5": 6})
            self.assertEqual(matches, {
                tuple(sorted(p.ident(pair, s) for s in p.SIDES)):
                (p.read(p.JUDGE / "queue" / f"{code}.json")["problem"], pair["control"])
                for code, pair in expected.items()
            })


class FakeVotesTest(unittest.TestCase):
    def test_files_and_decisions(self):
        with tempfile.TemporaryDirectory(dir=p.HERE) as temp:
            root = Path(temp)
            for label in ("A", "B"):
                pairs = p.read(p.HERE / label / "key.json")
                p.save(root / label / "key.json", pairs)
                for code, pair in pairs.items():
                    winner = "X" if not pair["reverse_of"] else "Y"
                    if not pair["control"]:
                        trip = "X" if pair["X"]["arm"] == "trip" else "Y"
                        if pair["reverse_of"]:
                            winner = "tie"
                        elif label == "A" and pair[trip]["block"] == 3:
                            winner = "tie"
                        elif label == "A" and pair[trip]["block"] < 3:
                            winner = trip
                        else:
                            winner = "X" if trip == "Y" else "Y"
                    path = root / label / "verdicts" / f"{code}.json"
                    p.save(path, dict(pair_id=code, winner=winner))
            result = analyze.analyze(root)
            self.assertEqual(result["setup_explains_in"], ["A"])
            self.assertFalse(result["persistent_weakness"])
            a, b = result["queues"].values()
            self.assertEqual(a["position"]["control"]["repeat_winner"], 8)
            self.assertEqual(b["position"]["cross"]["one_tie"], 12)
            for arm in p.OPPONENTS:
                row = a["trip_against"][arm]
                self.assertEqual((row["wins"], row["ties"], row["losses"], row["points"]), (16, 8, 16, 20))
                self.assertEqual(b["trip_against"][arm]["losses"], 40)
                self.assertEqual(b["trip_against"][arm]["conclusion"], "trip is weaker")
            for row in (dict(winner="Z"), dict(winner="X", pair_id="wrong")):
                p.save(path, row)
                with self.assertRaises(ValueError):
                    analyze.decode(root / "B")
            path.unlink()
            with self.assertRaises(ValueError):
                analyze.decode(root / "B")

    def test_noise_floor(self):
        pairs = p.read(p.HERE / "A" / "key.json")
        swaps = [k for k, v in pairs.items() if v["control"] and v["reverse_of"]]
        votes = dict.fromkeys(pairs, "tie")
        result = analyze.compare(pairs, votes)
        self.assertFalse(result["noise_check_passed"])
        self.assertEqual(result["position"]["control"]["repeat_tie"], 8)
        for k in swaps:
            votes[pairs[k]["reverse_of"]] = "X"
            votes[k] = "Y" if k in swaps[:4] else "X"
        self.assertFalse(analyze.compare(pairs, votes)["noise_check_passed"])
        votes[swaps[4]] = "Y"
        result = analyze.compare(pairs, votes)
        self.assertTrue(result["noise_check_passed"])
        self.assertEqual(result["trip_against"]["plain"]["conclusion"], "inconclusive")
