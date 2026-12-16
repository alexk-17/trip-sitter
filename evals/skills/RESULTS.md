# One held-out gain on the harder sets

**Set and setting covered 13 more key facts across six held-out briefs.** It was the
only skill edited. Its briefs also made 99 more factual claims. No accepted change
hurt a held-out score. The [first search](one/RESULTS.md) is archived, including the
Sitter edit we dropped after it tied on held-out.

Scores run original → final. Dev uses three-run means. Held uses one independent run
per arm on p-limit, slugify and string-width. Unchanged skills reuse the same dev
calibration, but get fresh calls on held. Their held differences show sampling noise.

| Verdict | Skill and primary score | Dev | Held-out |
|---|---|---:|---:|
| Improved | [Set and setting](rounds/set-and-setting.json) · coverage × fact precision | 56.25% → 72.92% | 43.75% → 70.83% |
| Unchanged | [Tilt](rounds/tilt.json) · complete briefs | 86.11% → 86.11% | 91.67% → 100% |
| Unchanged | [Bad trip](rounds/bad-trip.json) · useful top-three recall | 79.17% → 79.17% | 83.33% → 91.67% |
| Unchanged | [Sitter](rounds/sitter.json) · fully handled piles | 66.67% → 66.67% | 100% → 100% |

## What changed

**Set and setting** now traces an input from entry to output, including skipped
branches, state changes and the empty or missing case. The [briefs](results/set-and-setting.jsonl)
covered 81/144 → 105/144 labeled facts over three dev repeats and 21/48 → 34/48 on held.
Each repo supplied two held asks with eight key facts each.

| Held repo | Key facts covered | Change |
|---|---:|---:|
| p-limit | 9/16 → 10/16 | +1 |
| slugify | 9/16 → 13/16 | +4 |
| string-width | 3/16 → 11/16 | +8 |

The blind grader marked all 258 → 485 dev claims and 88 → 187 held claims supported.
False facts per brief were 0 → 0 on both splits. Code checked 574 parseable citation
ranges across all trials, with none out of bounds. A valid range alone cannot prove a
claim. More than half the held gain came from string-width. Longer answers may explain
part of the improvement. This test puts no price on reading time.

**Tilt** recovered 157/159 labeled requirements in the original dev calibration
with five invented obligations. Pooled recall was 98.74% and precision 96.91%.
[Held briefs](results/tilt.jsonl) recovered 45/46 → 46/46 with 1 → 0 inventions,
so recall and precision both went from 97.83% to 100%. The first arm missed a tab-stop
rule. Dev remained above the 40–80% target. One dev key attaches a missing-ID exit
code to undo, though the wording also permits done. That ambiguity cost two complete
briefs in the baseline. We left the key and scores frozen.

**Bad trip** found 19/24 known failures across dev repeats and 10/12 → 11/12 on held.
All 72 dev and 36 → 36 held risk rows passed the usefulness check, so raw and useful
recall matched. The [critic](results/bad-trip.jsonl) missed the exact CSS selector
breakage in all three dev repeats. Both held arms missed how transliteration can
introduce a spurious case boundary inside a word.

**Sitter** caught 36/36 plants across dev repeats, killed 6/36 clean pitches and
leaked none. Held catch was 18/18 → 18/18, clean kills 0/18 → 0/18 and keeper leaks
0 → 0. The two repeated dev kills concerned teaching examples with true premises.
Killing on merit still costs a point. A rejected wildcard edit flagged a false
signature but kept the pitch anyway. The same pile also had a clean kill, so its
score hid that extra leak. See the [individual decisions](results/sitter.jsonl).

## Search log

[Inputs and rules](PLAN.md) were frozen at 9d2453c before measurement. Dev used toy,
mitt and clsx. All three original scores were reported before the first edit. The
linked logs above give every candidate diff, score, incumbent mean, range and decision.

| Skill | Three original dev scores (%) | Trial means (%) |
|---|---|---|
| Tilt | 83.33, 83.33, 91.67 | 75, 83.33 |
| Bad trip | 75, 75, 87.50 | 62.50, 75 |
| Set and setting | 56.25, 52.08, 60.42 | **72.92 accepted**, 83.33, 68.75 |
| Sitter | 66.67, 66.67, 66.67 | 66.67, 66.67 |

Set and setting's accepted runs covered 33, 34 and 38 of 48 facts. Its next trial
covered 40, exactly the mean of 35 plus the range of five. Acceptance required more.
Every search stopped after two consecutive misses. Final files were frozen at d5024aa
before [held scoring](results/held.json). The small samples limit generalization.

## Cost

**24,114,822 of 30,000,000 tokens used**, leaving 5,885,178. The first search used
12,449,113. The [second ledger](results/usage.json) records 11,665,709 in 512 isolated
Codex calls, including 9,361,939 cached input tokens. Dev cost 7,895,817 and held
cost 3,769,892. There were zero timeouts, retries or calls without usage in round two.
Every invocation requested gpt-6.3-astra at high effort. At most four ran concurrently
during round two. One illustrative script path was shortened to a relative filename
in the archive. [Replay and grading details](README.md).
