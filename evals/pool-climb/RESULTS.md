# Full trip trials on coding problems

**Keep the original runner. Both changes failed the calibrated gate.** Filling the third slot first eliminated short lists in the sample, but the champion won four of the ten comparisons with two complete triples and the challenger won just one. We stopped after two rounds without a gain.

| Dev arm | Matched plain | Wins / losses / ties | Score vs plain | Short lists | Finished |
| --- | --- | --- | --- | --- | --- |
| [Main baseline](../climb/BASELINE.md) | plain-x53 | 4 / 6 / 6 | 43.75% | 4/16 | 12/16 |
| Pain-point brief | plain-x40 | 5 / 5 / 6 | 50.00% | 3/16 | 13/16 |
| Third keeper before wildcard | plain-x46 | 3 / 1 / 9 on 13 resolved slots | Incomplete | 0/16 | 15/16 |

All 16 plain-x46 triples were generated. Judging stopped to reserve budget for the separate sealed evaluation. The [partial record](ratings/fill/plain-x46/partial-verdicts.json) contains 42 of 46 scheduled votes including controls. Twelve comparison pairs have both orders, one is an automatic loss, and three remain unresolved. All nine ties came from reversed preferences across orders. We report no final plain-x46 score.

The [shared gate](../climb/calibration.json) requires 90% completion, a decisive majority and a lower 95% confidence bound above 87.5% against the frozen champion. Its calibration used eight judgeable pairs across seven problems. The candidate lower bounds were 28.125% and 37.5%. Neither clears even 50%. [Analysis](ANALYSIS.md) covers the saved pitches and trial order. [Reproduction](README.md) covers the full-run protocol. No sealed task was used.

## 1. Pain-point brief

[Prompt diff](pains.diff) · [Token match](pains-sizing.json) · [Scores](ratings/pains/plain-x40/scores.json) · [Blind votes](ratings/pains/plain-x40/verdicts.json)

The brief asked for distinct moments when the user gets stuck, each anchored to a real file. Against plain-x40, the full runner scored **50.0%** (95% cluster interval 31.25–71.88%). There were 5 wins, 5 losses and 6 ties across 16 scheduled pairs. All six ties were order reversals. Three of the losses were automatic because the runner returned two keepers. Each short list had a wildcard. Short-list rate was **3/16 (18.75%)**, leaving 81.25% complete, below the 90% minimum.

On the 13 judged pairs, trip led on novelty (3.73 vs 2.92) and trailed on usefulness (3.65 vs 4.04) and feasibility (3.50 vs 4.23). Its mean within-list word distance was 0.751 vs 0.914 for plain. Median spend was 369,746 vs 387,819 tokens. All 900 generation calls reported usage, totaling 12,564,994 tokens.

Against the [frozen champion](ratings/pains/champion/scores.json), the candidate scored **46.875%** (6 wins, 7 losses, 3 ties). One loss was a double failure. Nine pairs had two complete triples. Four wins were automatic. The 95% interval was 28.125–68.75%.

## 2. Fill before reserving a wildcard

[Prompt diff](fill.diff) · [Token match](fill-sizing.json) · [Champion scores](ratings/fill/champion/scores.json) · [Blind votes](ratings/fill/champion/verdicts.json)

The original brief and generation loop ran unchanged. The Sitter gave the third slot to the best surviving distinct mechanism before reserving a wildcard. It still had to kill unsupported premises, duplicates and boundary crossings. Short-list rate was **0/16**. The runner returned 15 triples (93.75%). A provider outage on integration for ruby-progressbar block 2 counted as a loss.

The candidate scored **53.125%** against the champion (6 wins, 5 losses, 5 ties). Five of its wins were automatic because the champion failed four times with short lists and once on timeout. On the ten pairs with both triples present, the candidate had **1 win, 4 losses and 5 ties**. All five ties were order reversals. On those pairs the candidate trailed on novelty (3.35 vs 3.70), usefulness (3.75 vs 4.00) and feasibility (3.75 vs 3.95). The 95% interval on all slots was 37.5–68.75%. The lower bound cannot clear a hurdle of at least 50%.


## Third-keeper checks

For all 15 saved third keepers the Sitter recorded a grounded pitch, a verified file and no boundary crossing. None appeared in the bad-trip IDs. All round and final citations for those pitches named real files in the pinned checkouts. This checks the Sitter's flags. It cannot establish that every proposal was correct or identify which pitches would have been wildcards under a different prompt. The integration outage left no report for the sixteenth slot.

## Cost

Full trip trials and matched plain used 26,718,160 recorded Codex tokens in 1,936 calls, one without usage. With 300,000 reserved for that outage the charge is **27,018,160 of 35M**. No timed-out call required a retry. The [earlier selection replay](../sitter-climb/RESULTS.md) recorded 10,958,669 plus 5,100,000 reserved. **Combined evaluation generation charged 43,076,829** including 5,400,000 reserved for 18 missing records. Exact usage is unavailable. These totals exclude development, judging and the shared champion's historical calls. The full trip trials recorded 286,051 Sonnet tokens separately.
