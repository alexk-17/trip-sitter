import argparse
import asyncio
import sys
from difflib import unified_diff
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "climb"))
import run
from generate import RESERVE, Session, costs, pipeline, read, save, schedule, v2

LIMIT = 34_500_000
CALL = 120
PROJECTS = list(v2.PROJECTS)
CHANGES = {
    "fill": ("sitter", """Pick three keepers ranked best first whenever three grounded, in-bounds
mechanisms survive. Give the third chair to the best remaining survivor,
even if it's a testable long shot. Only reserve a wildcard from the fourth
mechanism onward. Never pad with duplicates, unsupported claims or boundary
crossings. If fewer than three mechanisms survive, return just those and
no wildcard. Kill the rest."""),
    "pains": ("brief", """Look for distinct moments where the user gets stuck on this task.
In the fact sheet, anchor each in an observed behavior, limitation or
edge case in a real file. Cover different user needs before adding detail
on any one. Don't claim evidence of complaints or prescribe solutions."""),
    "micro": ("psychonaut", """Privately sketch three small fixes that work by different mechanisms or
change where the work happens. Bend one around a temporary constraint of
your own. Drop that constraint. Pick the two most useful distinct fixes,
including the twist only if it earns a place. Keep all real boundaries."""),
}


def configure(arm):
    if arm == "one":
        (HERE / "one.diff").write_text("--- original/settings\n+++ one/settings\n@@ -1 +1 @@\n-max_rounds=3\n+max_rounds=1\n")
        return
    stage, instruction = CHANGES[arm]
    prompt = pipeline.PROMPTS[stage]
    if arm == "fill":
        modified = prompt[:prompt.index("Pick up to 3")] + instruction + "\n" + prompt[prompt.index("Give each a sharp"):]
    else:
        i = prompt.rindex("Return ")
        modified = prompt[:i] + instruction + "\n" + prompt[i:]
    pipeline.PROMPTS[stage] = modified
    diff = unified_diff((prompt + "\n").splitlines(True), (modified + "\n").splitlines(True),
                        f"original/{stage}", f"{arm}/{stage}")
    (HERE / f"{arm}.diff").write_text("".join(diff))


class Trial(Session):
    def pending(self, ident):
        return ident not in self.rows

    plain_call_seconds = 2 * CALL + 10

    async def codex(self, calls, prompt, repo=None):
        stage = next((s for s, text in pipeline.PROMPTS.items() if text in prompt), "plain")
        for attempt in (1, 2):
            local = []
            try:
                result = await asyncio.wait_for(super().codex(local, prompt, repo), CALL)
                return result
            except TimeoutError:
                if local:
                    local[0]["timeout"] = True
                if attempt == 2:
                    raise
            except asyncio.CancelledError:
                if local:
                    local[0]["cancelled"] = True
                raise
            finally:
                for call in local:
                    calls.append(dict(call, step=stage, attempt=attempt))

    async def candidate(self, row, config, repo):
        report = await pipeline.run(v2.problem(row["project"]), repo, 4,
                                    lambda text, cwd: self.codex(row["calls"], text, cwd), 450,
                                    max_rounds=1 if row["arm"] == "one" else 3)
        row["report"] = report
        if report["status"] != "complete":
            raise TimeoutError(report["stopped_at"])
        return v2.triple(report)


def used(rows):
    totals = costs(rows)
    return totals["tokens"] + RESERVE * totals["missing_usage"]


async def generate(arm):
    pipeline.CALL_SECONDS = Trial.plain_call_seconds
    session = Trial(HERE, LIMIT)
    configure(arm)
    await session.batch(schedule(PROJECTS, 2, [arm]), {})
    rows = [r for r in session.rows.values() if r["arm"] == arm]
    sizing = run.size(rows)
    save(HERE / f"{arm}-sizing.json", sizing)
    print(sizing, "total charge", used(session.rows.values()), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("arm", choices=["one", *CHANGES])
    args = parser.parse_args()
    asyncio.run(generate(args.arm))
