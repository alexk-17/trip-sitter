# Sealed evaluation plan

**A change passes only if the final version finishes at least 22 of 24 problems and its paired 95% lower bound against the current version exceeds 50%.** The only change test is microdose. The [dev calibration](calibration.json) governs climbing. The sealed test uses the 50% threshold specified here.

## Amendment before generation

No trip change was accepted. Final trip is identical to current main, so run one trip arm and one matched plain arm. Removing the duplicate trip, its baseline and the redundant contrasts saves about 23.4M Codex tokens. The 24 problems, microdose change test, failure rules, judging and bootstrap remain as registered.

## Frozen inputs

The [SHA-256 commitment](HELDOUT.sha256) covers the exact private manifest bytes. Eight pinned repositories each have three distinct problems. Verify the digest before use. In manifest order, identify each problem by the repository key and its one-based position in the problems array. Use the repository name, language and problem with the [coding-v2](../coding-v2/experiment.py) suffix. There is one generation slot per arm per problem.

Use current trip and current microdose at `2e86d11b68570d6b8bd44df4e72f0f945b8f3e74`. Final microdose changes only `skills/microdose/SKILL.md`, copied from `b7307d25557015a911119ca68d351c1c2cf1d96a`. The accepted edit asks for a failure case and how each idea handles it. The SHA-256 digests of the two skill files are

- Current `6f44331c4bffa0059cde261e661d09cf0f33f94bf61c0abe809f03bc4c26d13d`
- Final `4c74454480e2b19168369f419bccb654c4193e1534a875b4eb61aa09c3c049ea`

Publish all scheduled outcomes together. No tuning, substitutions or selection among attempts based on sealed results.

## Arms and contrasts

Run three arms and an independent token-matched plain baseline for each, even when the matching budgets coincide. Use the [climb protocol](README.md) for isolated Codex gpt-6.3-astra high calls. Use the shipped trip defaults of four psychonauts, adaptive dose, up to three rounds, 450 seconds overall and 120 seconds per call. Use the single-call skill wrapper for microdose. Shuffle the three arms (trip, current microdose, final microdose) within each problem using seed 125. Run one trip at a time, with at most four concurrent Codex clients.

| Contrast, 24 pairs each | Status |
|---|---|
| Final trip vs its matched plain | Primary performance estimate |
| Final microdose vs its matched plain | Primary performance estimate |
| Final microdose vs current microdose | Primary change test |
| Current microdose vs its matched plain | Descriptive |

The primary plain comparisons estimate performance at matched spend. Only final vs current microdose determines whether the change passes. All other analyses are descriptive.

For each of the three arms, take the median recorded Codex spend over all 24 slots, including failures and replacement work. Count cached input once plus output. Freeze N separately before generating that arm’s plain answers. Use the coding-v2 medians in [the sizing function](run.py). Choose the closest positive integer number of independent tool-free pools at 8,266 tokens each plus one repo-aware merge at 42,461.5, rounding halves up. Also consider one direct call at 45,482.5 when closer. Record the chosen N, measured medians, totals and missing usage. Never reuse dev outputs or select the best baseline after judging.

## Failures and blinding

Apply identical replacement rules to all arms. Keep the runner’s schema retry. Allow one recorded replacement for a timeout, missing usage, server 5xx or a trace confirming a transient provider error. Keep all attempts and charge both. A short list, rule failure, other invalid output or exhausted replacement loses the slot. Require three ranked keepers from trip and exactly three valid ideas from the other methods. Never pad a list. Report first-attempt outcomes separately.

Add eight plain controls, one per repo, on the first problem in each repo. In manifest order, alternate the final trip and final microdose matching budgets, starting with trip. Compare that problem’s existing matched plain output with an independent draw using the same N and prompts. Controls never enter primary results.

Use the unchanged [coding-v2 rubric](../coding/pairs.py) and the [climb judge](judge.py). Assign opaque IDs and randomize first presentation order with seed 375. Shuffle the queue with seed 914. Present every judgeable pair both ways in separate, fresh, tool-free Sonnet CLI processes with the clean environment. Show only the problem, rubric, ranked X and Y triples and response format. Validate all scores and verdicts before decoding. Stop on API failure. An incomplete judge queue cannot support a verdict.

## Scoring and uncertainty

Undo X/Y assignment and sum the two votes from the first arm’s perspective (+1, 0, −1). The sign determines win, tie or loss. Score them 1, 0.5 or 0. Two failed arms both score zero. A sole finisher wins automatically. Divide by all 24 problems. Count each finished slot once for the finish rate, including any eligible recovery.

Use a paired percentile bootstrap with seed 725. Draw 24 problem IDs with replacement 2,000 times, using the same draws for every contrast. Keep arms, failure outcomes and both orders together within each problem. For each contrast sort the 2,000 mean scores and report entries 50 and 1,950, one-based. Apply the pass rule to the unrounded lower endpoint and the final arm’s finish rate. A bound equal to 50% fails. Report intervals per comparison without a joint significance claim.

Report wins, ties, losses, double failures, judged counts, short lists, infrastructure failures, control agreement, order reversals, X preference, dimensions, wording distance and usage. Three problems share each repository. Report repo-level counts and a descriptive sensitivity interval resampling eight whole repositories with their three problems together. The problem bootstrap remains primary.

## Whole-run estimate

The [serial dev measurements](BASELINE.md) and [coding-v2 costs](../coding-v2/RESULTS.md) imply **about 30.1M Codex tokens** for 144 arm slots and eight extra plain draws. This assumes final microdose costs as much as current microdose and uses means per requested slot. The actual matching procedure uses medians.

| Generation | Slots | Mean tokens per slot | Approximate total |
|---|---:|---:|---:|
| Trip | 24 | 476,508 | 11.44M |
| Trip-matched plain including controls | 28 | 499,788 | 13.99M |
| Current and final microdose | 48 | 46,942 | 2.25M |
| Microdose-matched plain including controls | 52 | 45,572 | 2.37M |

Allowing 20% for changes in repo size, missing usage, retries and matching gives a planning figure of **36.1M Codex tokens**. Including 32,795,135 already charged with reserves gives 68.86M projected against 70M total. Check at launch, during generation and after sizing. Use recorded spend for completed slots, reserve 300k per unmetered call and estimate unrun slots from dev costs until matching is frozen. Use the matched cost estimates for remaining plain slots after sizing. Stop and report if the projection exceeds 70M.

Judging is separate. Four contrasts plus eight controls give 104 pairs and up to 208 scheduled Sonnet calls. At the dev mean of 131,676 tokens over 56 calls, that is **about 489k judge tokens** if every pair finishes. Record actual usage, including any failed calls.
