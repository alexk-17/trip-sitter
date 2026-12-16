import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from generate import HERE, bench, read
from heldout import CACHE, CAP, PRIOR, Pools, Sealed, arrange, key, matches, micro_queue, schedules, summarize, v2, verified
from judge import usage, validate
from test_climb import triple, verdict


class SealedTests(unittest.TestCase):
    def setUp(self):
        self.projects = {f"demo{i}": dict(language="L", problems=[f"task{j}" for j in range(3)])
                         for i in range(8)}
        self.main, self.plain = schedules(self.projects)
        self.rows = {key(name, b, arm): dict(project=name, arm=arm, ideas=triple(arm), calls=[])
                     for name, b, arm in [*self.main, *self.plain]}

    def evaluate(self):
        with patch.dict(v2.PROJECTS):
            pairs, queue = arrange(self.rows, matches(self.projects, self.plain))
        votes = {c: verdict(c, side) for p in pairs for c, side in p["orders"].items()}
        self.assertEqual(set(queue), set(votes))
        return pairs, summarize(self.rows, pairs, votes)

    def test_design(self):
        pairs, results = self.evaluate()
        self.assertEqual(len(self.rows), 152)
        self.assertEqual(len(pairs), 104)
        self.assertEqual(results["control"]["judged"], 8)
        self.assertEqual(len(results["change"]["by_problem"]), 24)
        self.assertEqual(len(results["change"]["repos"]), 8)
        self.assertTrue(results["pass"])

    def test_microdose_queue_is_stable_during_generation(self):
        with patch.dict(v2.PROJECTS):
            partial = {k: r for k, r in self.rows.items() if r["arm"] in ("current", "final")}
            _, before = arrange(partial, matches(self.projects, self.plain), streaming=True)
            pairs, after = micro_queue(self.projects, self.rows, self.plain)
        self.assertEqual(len(before), 48)
        self.assertEqual(len(after), 152)
        self.assertEqual([after[k] for k in before], list(before.values()))
        self.assertEqual(sum(p["group"] == "control" for p in pairs), 4)
        self.assertFalse(any(p["group"] == "trip" for p in pairs))

    def test_tie_is_not_a_pass(self):
        pairs, _ = self.evaluate()
        votes = {c: verdict(c, "tie") for p in pairs for c in p["orders"]}
        result = summarize(self.rows, pairs, votes)
        self.assertEqual(result["change"]["interval"][0], .5)
        self.assertFalse(result["pass"])

    def test_sealed_archive(self):
        archive = HERE / "sealed-data"
        for path in archive.rglob("*.json"):
            bench.check_public(path.read_text())
        projects = read(verified(archive / "heldout.json", (HERE / "HELDOUT.sha256").read_text().strip()))
        data = read(HERE / "SEALED_RESULTS.json")
        session = Sealed(archive, CAP)
        session.include_pools()
        self.assertEqual(session.tokens, data["recorded_codex"])
        rows = {k: r for k, r in session.rows.items() if r["arm"] != "matched-trip"}
        main, plain = schedules(projects)
        expected = main + [slot for slot, arm in plain.items() if arm != "trip"]
        self.assertEqual(set(rows), {key(*slot) for slot in expected})
        with patch.dict(v2.PROJECTS):
            pairs, queue = micro_queue(projects, rows, plain)
        folder = archive / "judge"
        self.assertEqual(pairs, read(folder / "key.json"))
        self.assertEqual(queue, {p.stem: read(p) for p in (folder / "queue").glob("*.json")})
        votes = {p.stem: read(p) for p in (folder / "verdicts").glob("*.json")}
        self.assertEqual(queue.keys(), votes.keys())
        for code, vote in votes.items():
            validate(code, vote)
        self.assertEqual(usage(folder), data["judge"])
        result = summarize(rows, pairs, votes)
        for group, contrast in data["contrasts"].items():
            self.assertEqual(json.loads(json.dumps(result[group])), contrast)
        self.assertEqual(result["pass"], data["change_pass"])

    def test_published_votes(self):
        data = json.loads(Path(__file__).with_name("SEALED_RESULTS.json").read_text())
        pairs, votes = [], {}
        rows = {}
        for slot in data["slots"]:
            outcome = slot["attempts"][-1]["outcome"]
            row = dict(arm=slot["arm"], calls=[])
            if outcome == "finished":
                row["ideas"] = triple("sample")
            else:
                row["failure"] = outcome
            rows[slot["problem"], slot["arm"]] = row
        for comparison in data["comparisons"]:
            group = comparison["contrast"]
            problem = comparison["problem"]
            left, right = {"change": ("final", "current"), "control": ("matched-final", "control")
                           }.get(group, (group, "matched-" + group))
            orders = {}
            for presentation in comparison["presentations"]:
                code = str(len(votes))
                orders[code] = presentation["left"]
                votes[code] = presentation
            self.assertCountEqual(orders.values(), ["X", "Y"])
            pairs.append(dict(project=problem, group=group, orders=orders,
                              left=(problem, left), right=(problem, right)))
        result = summarize(rows, pairs, votes)
        for group, contrast in data["contrasts"].items():
            self.assertEqual(json.loads(json.dumps(result[group])), contrast)
        self.assertEqual(result["pass"], data["change_pass"])
        total = sum(a["tokens"] for slot in data["slots"] for a in slot["attempts"])
        self.assertEqual(total + data["unfinished_trip_plain"], data["recorded_codex"])

    def test_finish_guard(self):
        for i in range(3):
            row = self.rows[key(f"demo{i}", 1, "final")]
            del row["ideas"]
            row["failure"] = "ShortList"
            if i:
                _, result = self.evaluate()
                self.assertEqual(result["pass"], i == 1)
                self.assertEqual(result["change"]["losses"], i + 1)

    def test_budget(self):
        session = object.__new__(Sealed)
        session.rows = {}
        session.tokens = CAP - PRIOR
        session.missing = 1
        with self.assertRaises(RuntimeError):
            session.check(self.main, self.plain)


class PoolTests(unittest.IsolatedAsyncioTestCase):
    async def test_replay_is_prompt_bound_and_charged_once(self):
        async def codex(calls, prompt, repo):
            calls.append(dict(usage=dict(input_tokens=81)))
            return "sample"

        with TemporaryDirectory(dir=CACHE) as directory:
            session = SimpleNamespace(out=Path(directory), codex=codex)
            await Pools(session, "slot", True).codex([], "first", None)
            resumed = Sealed(session.out, 1000000)
            resumed.include_pools()
            calls = []
            proxy = Pools(resumed, "slot", False)
            self.assertEqual(await proxy.codex(calls, "first", None), "sample")
            self.assertEqual(resumed.tokens, 81)
            with self.assertRaises(RuntimeError):
                await proxy.codex([], "different", None)
