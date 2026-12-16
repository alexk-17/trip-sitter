import json
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import generate as g
import stage
from summarize import references


class Design(unittest.IsolatedAsyncioTestCase):
    def test_schedule(self):
        runs = list(g.schedule(list(g.PROJECTS), g.ARMS, 125))
        self.assertEqual(len(set(runs)), 100)
        self.assertEqual([b for n, b, a in runs], sorted(b for n, b, a in runs))
        pairs = dict(stage.schedule())
        self.assertEqual(len(pairs), 100)
        self.assertEqual(sum(p["control"] for p in pairs.values()), 8)
        self.assertEqual(sum(bool(p["reverse_of"]) for p in pairs.values()), 16)
        for pair in pairs.values():
            if pair["reverse_of"]:
                original = pairs[pair["reverse_of"]]
                self.assertEqual([original["X"], original["Y"]], [pair["Y"], pair["X"]])
            if not pair["control"]:
                self.assertEqual(pair["X"]["block"], pair["Y"]["block"])
                self.assertIn(g.PLAIN, [pair["X"]["arm"], pair["Y"]["arm"]])

    def test_reference(self):
        self.assertEqual(round(references()["trip"]["all_eight"]["mean"], 3), 0.778)

    async def test_loop(self):
        for test in ("aut", "dat"):
            answer = (dict.fromkeys(g.tasks.OBJECTS, ["a", "b", "c"]) if test == "aut" else list("abcdefghij"))
            for arm, count in zip(g.DOSES, (19, 19, 9, 19)):
                async def fake(prompt, repo, call, budget):
                    self.assertIsNone(repo)
                    data = json.loads(prompt.split("\nInput JSON\n")[1])
                    phase = call["stage"]
                    if phase == "brief":
                        return json.dumps(dict(goal="x", constraints="x", success="x", boundaries=[],
                                               starting_doses=data["starting_doses"]))
                    if phase == "psychonaut":
                        self.assertIn(g.pipeline.DOSES[str(data["dose"])], prompt)
                        return json.dumps([answer, answer])
                    if phase == "integration":
                        return json.dumps(answer)
                    self.assertNotIn(g.pipeline.REPO_CHECK, prompt)
                    out = []
                    for c in data["ideas"]:
                        i = c["id"]
                        base = dict(id=i, novelty=2, usefulness=3, feasibility=4, grounding="ok", file="sheet")
                        if phase == "check":
                            out.append(dict(base, grounded=True, crossing="limit" if i == 2 else None, feedback="x"))
                        elif phase == "critic":
                            out.append(dict(id=i, failure="x", check="x"))
                        else:
                            out.append(dict(base, best_id=i, verdict="keeper" if i == 1 else "kill", reason="x"))
                    return json.dumps(out)

                with patch.object(g, "invoke", fake):
                    row = dict(project=test, calls=[], arm=arm)
                    await g.trip(row, None)
                self.assertEqual(row["answer"], answer)
                self.assertEqual(row["report"]["bad_trips"], [2])
                self.assertEqual(len(row["calls"]), count)
                if arm == "adaptive":
                    self.assertEqual([p["dose"] for p in row["report"]["dose_paths"]["inversion"]], [2, 1, 2])

    async def test_plain(self):
        async def fake(prompt, repo, call, budget):
            call["output"] = json.dumps(list("abcdefghij"))
            return call["output"]
        with TemporaryDirectory(dir=g.CACHE) as d, patch.object(g, "OUT", Path(d)), patch.object(g, "invoke", fake):
            budget = g.Budget()
            for target in [0, 0, 19, 19]:
                await g.run_one("dat", 1, g.PLAIN, budget, target)
            row = next(iter(budget.rows.values()))
            self.assertEqual(Counter(c["stage"] for c in row["calls"]), {"plain": 18, "merge": 1})
            self.assertEqual(row["status"], "complete")

    async def test_failure_stop(self):
        with TemporaryDirectory(dir=g.CACHE) as d, patch.object(g, "OUT", Path(d)), patch.object(
                g, "invoke", side_effect=RuntimeError) as mock:
            budget = g.Budget()
            await g.run_one("aut", 1, g.PLAIN, budget)
            self.assertTrue(budget.stopped)
            await g.run_one("aut", 1, g.PLAIN, budget)
            self.assertEqual(mock.await_count, 1)


class Evidence(unittest.TestCase):
    def test_judge(self):
        import decode
        for folder, cases in [(stage.JUDGE, stage.schedule), (stage.JUDGE / "historical", stage.historical)]:
            if not (folder / "key.json").exists():
                self.skipTest("queue pending")
            key = g.read(folder / "key.json")
            planned = dict(cases())
            self.assertEqual(set(key), {p.stem for p in (folder / "queue").glob("*.json")})
            for code, pair in key.items():
                self.assertEqual(pair, planned[code])
                item = g.read(folder / "queue" / f"{code}.json")
                self.assertEqual(set(item), {"problem", "rubric", "X", "Y"})
                name = pair["project"]
                self.assertEqual(item["problem"], g.problem(name))
                for side in ("X", "Y"):
                    arm, block = pair[side]["arm"], pair[side]["block"]
                    source = (g.HERE.parent / "coding/results/ideas" / f"{name}-{block}-trip.json"
                              if arm == "old-trip" else g.path_for(name, block, arm))
                    self.assertEqual(item[side], g.read(source)["ideas"])
                    self.assertEqual(len(item[side]), 3)
                    self.assertTrue(all(set(x) == {"title", "pitch"} for x in item[side]))
            if results := decode.decode(folder):
                self.assertEqual(results["primary"], sum(not (p["control"] or p["reverse_of"]) for p in key.values()))
                opponents = [s["preference"] for a, s in results["arms"].items() if a != g.PLAIN]
                self.assertEqual(sum(c["wins"] for c in opponents), results["arms"][g.PLAIN]["preference"]["losses"])

    def test_costs(self):
        for test in ("coding", "aut", "dat"):
            paths = list((g.OUT / test).glob("*.json"))
            if not paths:
                self.skipTest("generation pending")
            rows = [g.read(p) for p in paths]
            n = g.matched(rows, test)
            for r in rows:
                self.assertEqual((r["model"], r["effort"]), (g.MODEL, g.EFFORT))
                if r["status"] != "complete":
                    continue
                if r["arm"] == g.PLAIN:
                    self.assertEqual([c["stage"] for c in r["calls"]], ["plain"] * (n-1) + ["merge"])
                else:
                    g.pipeline.validate(r["report"])
                    if r["arm"] == "dose-5":
                        self.assertEqual(r["report"]["rounds_used"], 1)
                if test != "coding":
                    self.assertEqual(r["answer"], json.loads(r["calls"][-1]["output"]))
                    self.assertTrue(g.tasks.valid(test, r["answer"]))
                    self.assertTrue(all(c["access"] == "none" for c in r["calls"]))
