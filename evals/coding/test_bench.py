import unittest

from analyze import compare
from pairs import schedule


class BenchmarkTests(unittest.TestCase):
    def test_swaps(self):
        pairs = schedule()
        self.assertEqual(len(pairs), 200)
        for pair in pairs.values():
            if orig := pair["reverse_of"]:
                self.assertEqual(pairs[orig]["X"], pair["Y"])
                self.assertEqual(pairs[orig]["Y"], pair["X"])
        results = compare(pairs, {code: {"winner": "X"} for code in pairs})
        self.assertEqual(results["position"]["control"]["reversal"], 8)
        self.assertEqual(results["position"]["cross"]["reversal"], 24)
        self.assertEqual(results["position"]["control"]["agreement"], 0)

    def test_ties(self):
        pairs = schedule()
        results = compare(pairs, {code: {"winner": "tie"} for code in pairs})
        for entry in results["elo"].values():
            self.assertEqual(set(entry.values()), {1500})

    def test_sweep(self):
        pairs = schedule()
        results = compare(pairs, {code: {"winner": "X" if pair["X"]["arm"] == "trip" else "Y"}
                                  for code, pair in pairs.items()})
        self.assertGreater(results["elo"]["trip"]["lower"], results["elo"]["plain"]["upper"])
        self.assertEqual(results["position"]["cross"]["repeat_winner"], 24)
        for row in results["against_trip"].values():
            self.assertEqual(row, {"loss": 40})
