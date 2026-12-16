import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import AsyncMock, patch

import generate
import judge
import metrics
import run
from generate import CACHE, Session, key, read, v2


def triple(title):
    return [dict(title=title, pitch=p) for p in ("first", "second", "third")]


def rows():
    return {key("mitt", b, arm): dict(project="mitt", block=b, arm=arm, ideas=triple(arm), calls=[])
            for b in (1, 2) for arm in ("candidate", "champion", "plain")}


def verdict(code, side):
    scores = dict(novelty=4, usefulness=3, feasibility=5)
    return dict(pair_id=code, winner=side, reason="sample", scores=dict(X=scores, Y=scores))


class Scoring(unittest.TestCase):
    def test_calibration_coverage(self):
        data = rows()
        pairs, queue = judge.stage(["mitt"], data, ["champion"])
        votes = {code: verdict(code, "X") for code in queue}
        pairs = pairs[:2]
        self.assertTrue(metrics.comparison(pairs, votes, data, True)["low_coverage"])
        full = [dict(p, project=str(i)) for i in range(6) for p in pairs]
        self.assertEqual(metrics.comparison(full, votes, data, True)["hurdle"], .5)
        self.assertFalse(metrics.comparison(full, votes, data, True)["low_coverage"])

    def test_orders_and_blinding(self):
        data = rows()
        pairs, queue = judge.stage(["mitt"], data, ["plain", "champion"])
        self.assertEqual(len(queue), 10)
        self.assertEqual([p["group"] for p in pairs].count("control"), 1)
        for pair in pairs:
            a, b = pair["orders"]
            self.assertEqual(set(queue[a]), {"problem", "rubric", "X", "Y"})
            self.assertEqual(queue[a]["rubric"], v2.RUBRIC)
            self.assertEqual(queue[a]["X"], queue[b]["Y"])
            self.assertNotEqual(pair["orders"][a], pair["orders"][b])
        votes = {c: verdict(c, side) for p in pairs for c, side in p["orders"].items()}
        result = metrics.score(data, pairs, votes, .625)
        self.assertTrue(result["accept"])
        self.assertEqual(result["plain"]["wins"], 2)
        self.assertEqual(result["plain"]["dimensions"][0]["novelty"], 4)
        self.assertEqual(result["control"]["positions"]["agreement"], 1)
        self.assertAlmostEqual(result["arms"]["candidate"]["wording_distance"], 2/3)
        votes.pop(a)
        with self.assertRaises(ValueError):
            metrics.score(data, pairs, votes, .625)

    def test_variable_blocks_before_calibration(self):
        data = rows()
        for arm in ("candidate", "champion", "plain"):
            data[key("mitt", 3, arm)] = dict(data[key("mitt", 1, arm)], block=3)
        pairs, queue = judge.stage(["mitt"], data, ["plain", "champion"], {"mitt": [1, 2, 3]})
        self.assertEqual(len(queue), 14)
        votes = {c: verdict(c, side) for p in pairs for c, side in p["orders"].items()}
        result = metrics.score(data, pairs, votes)
        self.assertIsNone(result["accept"])
        self.assertEqual(result["champion"]["wins"], 3)
        self.assertTrue(metrics.score(data, pairs, votes, .625)["accept"])

    def test_reversals_and_tie(self):
        data = rows()
        pairs, queue = judge.stage(["mitt"], data, ["plain"])
        votes = {code: verdict(code, "X") for code in queue}
        a, b = pairs[0]["orders"]
        votes[a]["winner"] = "tie"
        votes[b]["winner"] = pairs[0]["orders"][b]
        result = metrics.score(data, pairs, votes)["plain"]
        self.assertEqual(result["win_rate"], .75)
        self.assertEqual(result["positions"]["one_tie"], 1)
        self.assertEqual(result["positions"]["reversal"], 1)
        self.assertEqual(result["interval"], [.75, .75])

    def test_failures(self):
        data = rows()
        for k in ("mitt-1-candidate", "mitt-1-plain", "mitt-2-plain"):
            del data[k]["ideas"]
            data[k]["failure"] = "ShortList"
        pairs, queue = judge.stage(["mitt"], data, ["plain"])
        self.assertFalse(queue)
        result = metrics.score(data, pairs, {})["plain"]
        self.assertEqual((result["losses"], result["both_failed"], result["wins"]), (1, 1, 1))
        self.assertEqual(result["win_rate"], .5)

    def test_hurdle(self):
        result = dict(wins=10, losses=4, both_failed=0, interval=[.7, 1])
        self.assertTrue(metrics.accepts(result, .9, .69))
        self.assertFalse(metrics.accepts(result, .89, .69))
        self.assertFalse(metrics.accepts(result, 1, .7))
        self.assertFalse(metrics.accepts(dict(result, wins=4), 1, .6))
        groups = {str(i): [(1, 0), (1, 0)] for i in range(8)}
        self.assertEqual(metrics.interval(groups, True), .375)
        groups["0"] = [(0, 1), (0, 1)]
        self.assertEqual(metrics.interval(groups), [.625, 1])
        self.assertEqual(metrics.interval({"mitt": [(0, 0)]}, True), 0)

    def test_sizing(self):
        def arm(tokens):
            return run.size([dict(calls=[dict(usage=dict(input_tokens=n))]) for n in tokens])["arm"]
        self.assertEqual(arm([190000, 191620, 900000]), "plain-x18")
        self.assertEqual(arm([44000]), "plain")

    def test_judge_environment(self):
        with patch.dict(os.environ, dict(PATH="bin", HOME="root", OTHER="bad", HTTPS_PROXY="proxy"), clear=True):
            env = judge.clean_env("temp")
            self.assertEqual(env, dict(PATH="bin", HOME="root", TMPDIR="temp", HTTPS_PROXY="proxy"))


class Generation(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        tmp = TemporaryDirectory(dir=CACHE)
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)

    async def test_short_list_saved_once(self):
        session = Session(self.out, 500000)
        with patch.object(generate.bench, "checkout", return_value=self.out), patch.object(
                session, "candidate", AsyncMock(return_value=triple("test")[:2])) as attempt:
            for _ in range(2):
                await session.attempt("mitt", 1, "candidate", {})
            attempt.assert_awaited_once()
        row = read(self.out / "runs/mitt-1-candidate.json")
        self.assertEqual(row["failure"], "ShortList")
        self.assertNotIn("ideas", row)

    async def test_budget_stops_before_call(self):
        session = Session(self.out, 299999)
        with self.assertRaises(v2.Outage):
            await session.codex([], "prompt")
        self.assertEqual(session.stop, "token limit")

    async def test_replacement_policy(self):
        session = Session(self.out, 500000)
        slots = [("mitt", 1, "candidate"), ("mitt", 2, "candidate"), ("mitt", 1, "champion")]
        results = iter([TimeoutError(), triple("test"), v2.ServerError(), v2.MissingUsage(), ValueError()])

        async def fake(row, config, repo):
            row["calls"].append(dict(usage=dict(input_tokens=120)))
            item = next(results)
            if isinstance(item, Exception):
                raise item
            return item

        with patch.object(generate.bench, "checkout", return_value=self.out), patch.object(
                session, "candidate", side_effect=fake) as attempt:
            await session.batch(slots, {})
            await session.batch(slots, {})
            self.assertEqual(attempt.await_count, 5)
        resumed = Session(self.out, 500000)
        self.assertEqual(resumed.tokens, 600)
        result = metrics.summarize(list(resumed.rows.values()))
        self.assertEqual(result["infrastructure_failures"], 3)
        self.assertEqual(result["skill_failures"], 1)
        self.assertEqual(result["finished"], 1)
        self.assertEqual(result["median_tokens"], 240)

    async def test_provider_error_requires_backend_trace(self):
        row = dict(failure="ValueError", detail="HTTP 503", calls=[{}])
        self.assertFalse(generate.infrastructure(row))
        row["calls"][0]["reply_error"] = "ValueError"
        self.assertTrue(generate.infrastructure(row))
        row["detail"] = "invalid JSON"
        self.assertFalse(generate.infrastructure(row))

    async def test_reuse_verdicts(self):
        pairs, queue = judge.stage(["mitt"], rows(), ["plain"])

        async def fake(folder, code, item):
            return verdict(code, "tie")

        with patch.object(judge, "sonnet", side_effect=fake) as ask:
            for _ in range(2):
                await judge.judge(self.out, pairs, queue)

    async def test_frozen_champion(self):
        path = self.out / "champion.json"
        data = rows()
        projects = {"mitt": v2.PROJECTS["mitt"]}
        for row in data.values():
            row.update(model=v2.MODEL, effort=v2.EFFORT, calls=[dict(usage=dict(input_tokens=10))])
        del data["mitt-2-champion"]["ideas"]
        data["mitt-2-champion"]["failure"] = "ShortList"
        generate.save(path, dict(projects=run.pins(projects), runs=data))
        frozen = run.load_champion(path, projects)
        self.assertEqual(len(frozen), 2)
        data.update(frozen)
        pairs, queue = judge.stage(projects, data, ["plain", "champion"])
        scores = metrics.score(data, pairs, {k: verdict(k, "tie") for k in queue})
        self.assertEqual(scores["champion"]["wins"], 1)
        self.assertIsNone(scores["accept"])
        self.assertEqual(scores["codex"]["tokens"], 40)
        with self.assertRaises(ValueError):
            run.load_champion(path, {"mitt": dict(projects["mitt"], problem="changed")})
            self.assertEqual(ask.await_count, 6)
            queue[next(iter(queue))]["problem"] = "changed"
            with self.assertRaises(ValueError):
                await judge.judge(self.out, pairs, queue)


if __name__ == "__main__":
    unittest.main()
