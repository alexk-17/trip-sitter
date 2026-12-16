# Sitter selection on fixed coding pitches

**Keep the original Sitter.** Both candidate prompts returned fewer complete triples and scored below 50% against the original on dev. Neither reached the 90% completion minimum. We stopped after two rounds without a gain. The production prompt and skills are unchanged. A fresh [held-out replay](#held-out-repeatability) scored 56.25% against the same prompt.

## Scope

The [frozen split](split.json) uses 26 dev pools from six repositories and eight held-out pools from string-width and tabwriter. Commit `07c782e` records the split before testing any new prompts.

Only the two-keeper string-width report was saved from the 16 reliability attempts. The other 15 records contain call logs without pitches. We kept that report and the 18 completed coding-v2 reports, then substituted 15 coding-v2 attempts on the same repositories. Five timed out during integration after selection. Ten timed out at selection. Each has a complete set of numbered pitches, round checks, and critic feedback on every eligible pitch. This sample includes difficult runs and repeated problems. It cannot measure end-to-end completion or generalization beyond the eight coding repositories.

## Fidelity

We compare original pitch IDs on dev only. Fourteen completed reports and five integration timeouts have saved decisions. One of those five has only two keepers. The remaining seven dev pools have no reference selection. A fresh replay of the original prompt is the champion on every pool. The [replay](README.md) keeps the brief, checks and critiques fixed, drops final decisions and restores ID order. Critic reply order was lost. This tests whether the Sitter picks the same pitches again, independent of paraphrasing.

| Reference group | Pools | Recovered IDs | Same winner | Same set | Same order |
| --- | ---: | ---: | ---: | ---: | ---: |
| Completed coding runs | 14 | 37/42 | 12 | 10 | 8 |
| Integration timeouts | 5 | 12/14 | 5 | 3 | 2 |
| All reference pools | 19 | 49/56 | 17 | 13 | 10 |

The current prompt recovered **87.5% of keeper IDs** and at least two keepers on 18/19 pools. Uniformly sampling the same number of survivors per pool would recover 10.4 IDs in expectation. The two-keeper mitt shortlist stayed at two. Matching an ID says nothing about the quality of its new write-up.

The first batch included queue time in its 120-second deadline. We moved the queue outside the deadline and increased the replay allowance to 300 seconds after further timeouts. Calls without a valid response were retried on the same pool. No short list was retried for length. Seventeen interrupted calls lack usage, including six affected by initial scheduling and eleven full 120-second timeouts. Three further calls reported usage but the runner rejected their replies after provider warnings. We reserve 300,000 tokens each (5.1M total) in addition to reported input including cache hits plus output. This is a budget estimate. Exact spend is unavailable.

Step 1 recorded 2,187,683 tokens and charged 7,287,683 including the missing-call allowance.

## Dev trials

We compare each new prompt against the current champion on the same pitches. Each blind preference uses two orders. A split vote or two ties earn half a point. A short list loses, even when both sides fail. The interval resamples whole repositories. Matched plain uses the marginal cost of replay, excluding the sunk cost of generating the pool. See the [harness](../climb/README.md) for scoring and the acceptance rule.

### 1. Distinct mechanisms — rejected

[Prompt diff](rounds/distinct/dev/prompt.diff) · [Scores](rounds/distinct/dev/scores.json) · [Votes](rounds/distinct/dev/verdicts.json)

Treating settings of one feature as duplicates yielded 23/26 triples (88.5%), below the 90% minimum. Against the original it had 8 wins, 11 losses including one double failure, and 7 ties. Its score was **44.2%** (95% interval 27.8–58.3%). On judged pairs it gained novelty (3.48 vs 3.30) but lost usefulness (3.87 vs 3.98) and feasibility (3.96 vs 4.04). Within-triple word distance rose from 0.759 to 0.767. Different wording can still describe the same mechanism.

Against plain-x3 it scored **42.3%**. Median tokens were 66,257 for the candidate and 59,100 for plain. All 26 candidate calls reported usage, with no retries.

### 2. Usefulness and feasibility — rejected

[Prompt diff](rounds/practical/dev/prompt.diff) · [Scores](rounds/practical/dev/scores.json) · [Votes](rounds/practical/dev/verdicts.json)

Ranking by concrete payoff from a small patch produced only 22/26 triples (84.6%). It had 9 wins, 10 losses including one double failure, and 7 ties against the original. Its score was **48.1%** (95% interval 33.3–67.5%). On judged pairs, novelty was 3.36 vs 3.23, usefulness 3.86 vs 3.84 and feasibility 4.05 vs 3.93. These means exclude short lists. Different pairs were judged in each round.

Against plain-x2 it also scored **48.1%**. Median tokens were 55,665 for the candidate and 51,235 for plain. All 26 candidate calls reported usage, with no retries.

Both trials failed the completion gate and neither had more decisive wins than its opponent. Each interval's lower bound was below 50%, so no nonnegative noise allowance could change the outcome. The harness calibration was still pending at scoring time. We made no acceptance decision using an estimated threshold. The stop rule left the standalone grounding and plainer writing changes untested.

## Held-out repeatability

[Unchanged prompt](prompts/final.txt) · [Scores](rounds/final/held_out/scores.json) · [Votes](rounds/final/held_out/verdicts.json)

Both arms used the same prompt on the eight held-out pools. In this one comparison the final replay won three, the original won one, three tied and one failed on both sides. Under the harness rule that charges a double failure to both arms, the final replay scored **56.25%** (95% interval 40.0–83.3%) and the original scored **31.25%**. The original produced seven complete triples and the final replay six. Five pools returned the same IDs in the same order. Only two repositories contribute to the interval. This variation with an identical prompt gives no evidence of an improvement.

Against plain-x4 the final replay scored **56.25%** (4 wins, 3 losses, 1 tie). On judged pairs it scored higher on novelty (3.83 vs 2.42) and lower on usefulness (3.67 vs 4.00) and feasibility (3.25 vs 4.00). Median tokens were 77,612 for selection and 80,616 for plain. Neither held-out selection arm needed a retry.

## Cost and verification

The replay and plain jobs recorded **10,958,669 Codex tokens** across 319 metered calls. Including the 17 missing records charged at 300,000 each gives a budget estimate of **16,058,669** across 336 calls. The estimate covers evaluation generation, including cached input and all recorded retries. It excludes development and judge calls. The judge logged 573,827 Sonnet tokens across 240 attempts with six missing usage records. We resumed incomplete queues after malformed output. Every required vote is present.

[Reproduce the checks](README.md#checking-the-published-results) from the saved selections and votes without calling a model.
