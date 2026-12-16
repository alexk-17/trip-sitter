# Four ties on held-out clsx

Only Sitter earned an edit on dev. **No skill improved or regressed on its held-out score.**
Each cell compares original → final. Dev scores are means of three runs. Held-out scores
come from one fresh run per arm, even for identical files.

| Verdict | Skill and primary metric | Dev | Held-out |
|---|---|---:|---:|
| Tie, unchanged | [Tilt](rounds/tilt.json) · requirement F1 | 100% → 100% | 100% → 100% |
| Tie, unchanged | [Bad trip](rounds/bad-trip.json) · useful top-three recall | 100% → 100% | 87.5% → 87.5% |
| Tie, unchanged | [Set and setting](rounds/set-and-setting.json) · supported fact share | 100% → 100% | 100% → 100% |
| Tie, dev gain only | [Sitter](rounds/sitter.json) · guardrail score | 95% → 96.11% | 96.67% → 96.67% |

## What got through

**Tilt** recovered 52/52 labels in each dev repeat and 27/27 in both held runs.
Recall and precision were 100% throughout. The grader found zero invented requirements.
Neither a check in both directions nor a correction rule beat the original.
[Briefs and marks](results/tilt.jsonl)

**Bad trip** hit 12/12 on dev in every repeat and 7/8 → 7/8 on held.
Raw and useful recall matched. All 36 rows per dev repeat and 24/24 → 24/24 held rows
passed usefulness. Both arms warned that sorting class tokens breaks exact assertions.
Neither named the planted failure of CSS selectors matching an exact class attribute.
That distinction cost a point under the fixed grader.
[Premortems and marks](results/bad-trip.jsonl)

**Set and setting** had 89/89, 88/88 and 81/81 supported claims on dev.
Held yielded 66/66 → 59/59. False facts per brief were 0 → 0 on both splits.
The final run made seven fewer claims with the same instructions. The metric rewards
accuracy and says little about coverage. Code checked all 315 parseable file and line
citations across the briefs, with zero out of range. The blind grader judged meaning.
[Briefs and evidence](results/set-and-setting.jsonl)

**Sitter** caught 60/60 → 60/60 false premises across dev repeats. Clean kills fell
from 9/60 to 7/60. Keeper leaks stayed at 0 → 0. The edit asks what step a grounded
idea saves before dismissing it as obvious. A subscription seeding helper survived in
all three edited runs, while a completion-marker legend lost its place once.
Held catch was 10/10 → 10/10, clean kills 1/10 → 1/10 and leaks 0 → 0.
Both arms buried a default-import demo already present in the pinned readme at line 97.
That counts as a false kill under the broad rule even though the premise was true and
the rejection was reasonable. The score averages catch, clean survival and the fraction
of false pitches outside keepers.
[Decisions and marks](results/sitter.jsonl)

## Search

The [plan](PLAN.md) and labels were frozen in 4284e9c before baseline measurements.
Dev used toy and mitt. The held-out repo was clsx. The original was 2e86d11.
All four originals had zero score spread. An edit needed to beat the three-run mean
by more than the full range, first on one run and then across three if it cleared.
The links in the table include the diffs, scores and disposition of all nine trials.

* Tilt, bad-trip and set-and-setting each tied twice on dev and stopped.
  Their final dev numbers reuse the incumbent calibration.
* Sitter's first trial scored 96.67%, 96.67% and 95%. Its new mean was 96.11%
  with a 1.67-point spread. Trials two and three each scored 96.67%, too small
  a gain. The search stopped and the versions were frozen in 09fad55.
* One held-out repo and small, hand-written sets limit the conclusion. Three perfect
  dev baselines leave no room to measure gains. The [earlier coding audit](../../coding/RESULTS.md)
  found 7/8 catches and two leaks in naturally occurring pitches. These planted
  claims use different inputs and cannot establish an improvement over that audit.

## Cost and replay

The [usage ledger](results/usage.json) records **12,449,113 tokens** in 645 Codex calls,
including 9,911,959 cached input tokens. Dev cost 10,486,102 and held cost 1,864,195.
The isolation probe and [grader controls](results/controls.json) used 98,816.
The ledger includes 20 extra dev or control attempts, including discarded replies on
CLI warnings. Held used exactly 50 generations and 50 blind grades without retries.

All calls requested gpt-6.3-astra at high effort with isolated Codex CLI sessions.
Some calls reported HTTPS fallback or unavailable model metadata. The harness accepts
those warnings only with a successful response and usage. The model setting stayed fixed.
The archive renders one illustrative task URL as a relative path. Marks are unchanged.
[Replay instructions](README.md) and [held counts](results/held.json) are included.
