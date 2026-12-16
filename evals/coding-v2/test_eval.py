import math
import unittest
from collections import Counter
from unittest.mock import patch

import experiment
from score import compare, fit
from verify import group
from stage import counts, matchups, schedule

OPTIONS = ["plain", "microdose", "plain-x13", "trip-old", "trip"]


def fake(pairs):
    scores = dict(novelty=3, usefulness=4, feasibility=5)
    rows = {}
    for code, pair in pairs.items():
        winner = "X" if pair["control"] or pair["X"]["arm"] == "trip" else "Y"
        if pair["reverse_of"]:
            winner = "Y" if rows[pair["reverse_of"]]["winner"] == "X" else "X"
        rows[code] = dict(pair_id=code, winner=winner, scores=dict(X=scores, Y=scores), reason="synthetic")
    return rows


class Tests(unittest.TestCase):
    def test_queue(self):
        pairs = schedule(OPTIONS)
        self.assertEqual(counts(pairs), dict(primary=200, swap=30, control=16))
        for p in pairs.values():
            if original := p["reverse_of"]:
                self.assertEqual([p["X"], p["Y"]], [pairs[original]["Y"], pairs[original]["X"]])
        result = compare(pairs, fake(pairs), OPTIONS)
        self.assertEqual(result["position"]["cross"]["repeat_winner"], 30)
        self.assertEqual(result["position"]["control"]["agreement"], 1)
        self.assertEqual(result["direct"]["trip vs plain"], dict(win=40))
        self.assertEqual(sum(result["direct"]["trip-old vs plain"].values()), 40)
        self.assertEqual(result["decisions"]["trip vs plain-x13"], "win")

    def test_uninformative(self):
        pairs = schedule(OPTIONS)
        rows = fake(pairs)
        for row in rows.values():
            row["winner"] = "tie"
        score = compare(pairs, rows, OPTIONS, 40)
        self.assertFalse(score["noise_floor_passed"])
        self.assertEqual(score["position"]["control"]["repeat_tie"], 8)
        self.assertTrue(all(e["elo"] == 1500 for e in score["elo"].values()))
        self.assertEqual(set(score["decisions"].values()), {"withheld"})
        rows.pop(next(iter(pairs)))
        with self.assertRaises(ValueError):
            compare(pairs, rows, OPTIONS)

    def test_likelihood(self):
        points = {edge: Counter(win=i*9, loss=39-i*9, tie=1)
                  for i, edge in enumerate(matchups(OPTIONS))}
        ratings = fit(points, OPTIONS)
        residual = Counter()
        for (a, b), c in points.items():
            error = c["win"] + 1 - 41 / (1 + 10 ** ((ratings[b] - ratings[a]) / 400))
            residual[a] += error
            residual[b] -= error
        self.assertLess(max(map(abs, residual.values())), .002)
        del points["trip-old", "plain"]
        ratings = fit(points, OPTIONS)
        self.assertAlmostEqual(ratings["trip"] - ratings["plain"], 400 * math.log10(1/40), delta=.01)

    def test_pilot(self):
        with patch("experiment.read", side_effect=[dict(calls=[{}]*9), dict(calls=[{}]*14)]), \
                patch("experiment.records", return_value=[]):
            self.assertEqual(experiment.freeze()["pools"], 11)

    def test_failures(self):
        rows = [dict(attempt=1, calls=[], failure="ShortList"),
                dict(attempt=1, calls=[{}], failure="TimeoutError", detail="sitter"),
                dict(attempt=2, calls=[dict(usage=dict(input_tokens=5, cached_input_tokens=3,
                                                      output_tokens=2, reasoning_output_tokens=1))])]
        result = group(rows)
        self.assertEqual(result["first_pass"], 0)
        self.assertEqual(result["missing_slots"], 1)
        self.assertEqual(result["recovered"], 1)
        self.assertEqual(result["product_failures"], 1)
        self.assertEqual(result["tokens"], 7)
        self.assertEqual(result["missing_usage"], 1)

    def test_disconnected(self):
        pairs = schedule(OPTIONS)
        project = next(iter(experiment.PROJECTS))
        pairs = {k: v for k, v in pairs.items() if v["project"] != project or
                 "trip" not in (v["X"]["arm"], v["Y"]["arm"])}
        self.assertEqual(compare(pairs, fake(pairs), OPTIONS)["withheld"], "disconnected project")

    def test_no_wildcard(self):
        def card(i):
            return dict(decision=dict(verdict="keeper", plain_title=str(i), plain_summary="pitch"))
        report = dict(ideas=[card(i) for i in range(3)], wildcard=card(4))
        self.assertEqual([i["title"] for i in experiment.triple(report)], ["0", "1", "2"])
        report["ideas"].pop()
        with self.assertRaises(experiment.ShortList):
            experiment.triple(report)
