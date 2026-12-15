# Both queues were inconclusive

Trip won most first-pick comparisons but lost 38 of 40 neutral-list comparisons to plain and 39 of 40 to plain-x5. **Both queues failed the [precommitted noise check](PLAN.md).** Neither qualifies as evidence that the judge setup explains the [original 160 losses](../coding/RESULTS.md), and the rule for persistent weakness was also unmet.

## A · First picks in the original voice

Only **1 of 3** decisive plain controls repeated its winner after reversal. Two became ties. Trip cleared the 20-point threshold against each opponent and its Elo interval lay entirely above both opponents’ intervals. The failed control check makes both comparisons inconclusive.

| Opponent | Trip wins | Ties | Trip losses | Trip points / 40 | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| plain | 28 | 6 | 6 | 31 | Inconclusive |
| plain-x5 | 32 | 4 | 4 | 34 | Inconclusive |

## B · Neutral voice, whole lists

Only **2 of 4** decisive plain controls repeated their winner. One became a tie and one reversed. Exactly half falls short of the required strict majority. Both opponents’ Elo intervals lay entirely above trip’s. The losses remain visible even though the control check prevents a finding of weakness.

| Opponent | Trip wins | Ties | Trip losses | Trip points / 40 | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| plain | 1 | 1 | 38 | 1.5 | Inconclusive |
| plain-x5 | 0 | 1 | 39 | 0.5 | Inconclusive |

## Separate Elo estimates

Each queue uses its own three-arm fit and 95% percentile intervals from 2,000 whole-project bootstrap draws. Ties count as half a point. Only the first presentation of each cross-arm pair contributes.

| Queue | Trip | Plain | Plain-x5 |
| --- | ---: | ---: | ---: |
| A | 1666.1 (1569.4–1819.0) | 1457.8 (1310.6–1537.1) | 1376.1 (1312.0–1425.8) |
| B | 1114.4 (991.1–1173.3) | 1630.4 (1474.2–1836.9) | 1755.2 (1589.5–1894.6) |

## Reversals and position

Repeat rates use only pairs with a decisive first vote. A repeat means the same underlying entry won after swapping sides. The tie columns cover all swapped pairs, including those that tied first. X share covers all decisive presentations in that row, including reversed copies.

| Queue and type | Repeat winners / decisive first | Double ties | One tie | Reversals | X share |
| --- | ---: | ---: | ---: | ---: | ---: |
| A controls | 1/3 | 4 | 3 | 0 | 1/5 (20.0%) |
| A cross-arm | 11/12 | 0 | 0 | 1 | 46/82 (56.1%) |
| B controls | 2/4 | 2 | 3 | 1 | 3/9 (33.3%) |
| B cross-arm | 11/12 | 0 | 0 | 1 | 46/90 (51.1%) |

The high cross-arm repeat rates do not override the plain-control requirement. On initial cross-arm presentations alone X won 41 of 70 decisive votes in A and 39 of 78 in B.

## What changed

Claude Sonnet 5.5 judged all 216 files. Each presentation went to a fresh subagent that saw only its own file. The judge coordinator shuffled sorted (queue, filename) pairs with Python’s Random(31), then dispatched batches of at most 20. Keys and previous decisions were hidden. The [A verdicts](A/verdicts/) and [B verdicts](B/verdicts/) reproduce these figures with `python analyze.py` from this directory.

Fresh sessions replaced the original shared session at the same time presentation changed. A retained the original rubric about triples and distinctness despite showing one idea per side. B kept all three ideas and their order, but the [rewrite checks](CHECKS.md) found possible changes in meaning and residual style cues. The sharp difference is consistent with a problem in the alternatives offered alongside the first pick. These comparisons cannot isolate list size, voice or shared context as the cause.
