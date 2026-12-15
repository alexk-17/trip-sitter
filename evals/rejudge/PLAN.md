# Rejudging the coding sweep

Trip lost 160 of 160 primary comparisons. The two opponents here account for 80 of those losses, 40 each. This test reuses the published ideas and asks how much of that result survives two changes to presentation. It does not test new generations.

## Decision rule fixed before staging

Report trip wins, ties and losses out of 40 against each opponent in each queue, even when the checks fail. Count a tie as half a point. Exclude controls and reversed copies from all primary scores.

1. Apply the [published noise check](../coding/PLAN.md) separately to each queue. Of controls decisive on first presentation, strictly more than half must pick the same underlying list after swapping. A second-vote tie fails to repeat. No decisive first votes means inconclusive. Report the denominator, double ties, single ties, reversals, repeat winners and X share of decisive votes for both controls and cross-arm pairs. A small passing denominator is weak evidence.
2. Fit the published star Elo model on these three arms only. Give each opponent 400 log10 of its win/loss odds against trip with half a win added to each side, trip zero, then center at 1500. Use 2,000 bootstrap draws of eight whole projects with replacement, seed 725, sorted endpoints 50 and 1,950 (one-based). Overlapping 95% intervals show no measurable difference under this rule.
3. In a passing queue, count **setup explains the sweep** against an opponent if trip reaches at least 20/40 points and wins at least once. Count **trip is weaker** if the opponent's entire interval is above trip's. Report any separated trip advantage too. Otherwise call it inconclusive. Breaking the sweep with a few wins can still be a loss. Ties alone cannot demonstrate a recovery.
4. Call a queue a setup explanation only if it meets that rule against both opponents. If either queue does, report the specific condition where the sweep disappears. Call the weakness persistent only if both queues pass and both show a loss to each opponent. Report mixed, failed or inconclusive results separately without pooling. Keep every loss visible.

## Inputs and judging

Use the published project/block matches for plain and plain-x5 against trip. In each queue randomize IDs and X/Y independently of content. Reverse six of 40 per opponent. Add one plain block 1 vs 2 control per project, both ways. Each queue has 80 primary + 12 reversed + 16 control presentations.

- A keeps the first title and pitch per side unchanged. The rubric stays byte-for-byte identical even though it mentions triples and distinctness. That mismatch is a limitation.
- B keeps all ranks and rewrites each of the 120 distinct lists once in isolation with Codex gpt-6.3-astra high. Reuse the exact rewrite everywhere that list occurs. Save raw replies and usage. Check ten lists (four trip, three plain, three plain-x5, sampled with seed 914) against their originals for semantic additions and omissions, including examples and scope. Record drift without editing or selecting replacements.

Give the judge only individual queue JSON files, in shuffled order with fresh context per presentation. Keep keys, scripts, rewrites and all other context hidden. Use the same judge model and settings in both queues and record the actual setup. Save one verdict per filename in the corresponding verdicts directory using the published winner, scores and reason format. Decode only after completion.

A tests first picks including their original voice. B tests neutralized lists including any remaining repetition. Both change session isolation relative to the original run. Without an unchanged fresh-session arm we cannot attribute recovery to a single cause. Rewriting can change content or leave recognizable style. Results concern these tasks, opponents and judge only.
