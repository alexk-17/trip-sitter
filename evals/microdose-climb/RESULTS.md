# Microdose against token-matched plain

**Accept round 1 on dev.** Reading the code and a nearby test before proposing fixes beat the original skill in 28 of 48 fresh pairs, with 15 ties and five losses. The score was **73.96%** with a 95% lower bound of **68.75%**. The change then passed the [sealed comparison against the original](../climb/SEALED_RESULTS.md).

## Replication on 48 fresh pairs

| Comparison | Wins | Ties | Losses | Score | 95% interval |
|---|---:|---:|---:|---:|---:|
| Round 1 vs original | 28 | 15 | 5 | 73.96% | 68.75–81.25% |
| Round 1 vs plain | 19 | 15 | 14 | 55.21% | 40.63–70.83% |
| Original vs plain | 5 | 17 | 26 | 28.13% | 16.67–43.75% |

Against the same plain outputs, round 1 gained **27.08 percentage points** over the original (paired 95% interval +7.29 to +48.96). All three arms finished 48/48. Round 1's own interval against plain still includes 50%. The original scored 56.25% in the smaller initial run, so its much lower replication score warrants caution about the size of the gain.

In the direct comparison the judge favored round 1 on novelty (3.49 vs 3.17) and usefulness (4.19 vs 3.88). Feasibility slipped from 4.05 to 3.94. Fourteen of the 15 ties came from opposite votes after reversing the order. On plain controls, 12 of 18 decisive first votes repeated.

### Decision rule

Before the fresh runs we set a microdose-specific rule. The lower endpoint against the original had to exceed 50%, the paired interval for the score difference against plain could not lie entirely below zero, and at least 90% of round 1 slots had to finish. **All three checks passed.**

The [general hurdle](../climb/calibration.json) of 87.5% came from just eight judgeable self-play pairs for the full trip runner. That estimate includes variation from a different, multi-call process. We used the direct replication rule above for this single-call skill. The general hurdle would have rejected the edit. The [score file](replication.json) records both decisions as `replication.passes` and `accept`, respectively.

### How to read the replication

We used the [climb harness](../climb/README.md) at `d46f209` with six blocks per project, three fresh generations for each of the two original dev slots. Neither selection-round outputs nor votes entered the replication. Both skills independently matched one direct plain call. We compared each skill with the same plain triple in each block and with each other, blind in both orders. We resampled eight whole projects 2,000 times with seed 725, keeping all six blocks and both orders together. For the paired difference we subtracted the original's points against plain from round 1's in each block before resampling.

The [slot log](replication.tsv) lists both votes in presentation order from the first named arm's perspective. W, T and L mean win, tie and loss. One win plus a tie wins the pair. Opposite votes or two ties earn half a point. Plain controls compare each odd block with the next even block. In the score file, `candidate` is round 1 and `champion` is the original.

## Initial search on 16 pairs

The initial search stopped after two edits without a gain against plain. Round 1's head-to-head lead motivated the separate replication above.

| Candidate | Wins | Ties | Losses | Score vs plain | 95% interval | Finished |
|---|---:|---:|---:|---:|---:|---:|
| [Original](base.json) | 7 | 4 | 5 | 56.25% | 37.5–78.125% | 16/16 |
| [Read before riffing](r1.json) | 7 | 3 | 6 | 53.125% | 28.125–78.125% | 16/16 |
| [Distinct payoffs](r2.json) | 5 | 7 | 4 | 53.125% | 34.375–68.75% | 16/16 |

A tie earns half a point. Both edits finished just half a point behind the original across 16 pairs. All three intervals include 50%. This dev run gives no clear evidence of an advantage over plain.

### Initial head-to-head results

Calibration was pending during the search, so the initial scores record no acceptance decision. Each challenger faced a fresh run of the unchanged skill. The [round log](ROUNDS.md) gives both diffs and the losing verdicts that motivated them.

| Challenger | Wins | Ties | Losses | Score vs original | 95% interval |
|---|---:|---:|---:|---:|---:|
| Read before riffing | 10 | 4 | 2 | 75% | 53.125–93.75% |
| Distinct payoffs | 8 | 3 | 5 | 59.375% | 31.25–84.375% |

## Measurement and spend

For the initial search we generated and judged with the [climb harness](../climb/README.md) at `275f86c` and replayed all saved votes at `3166a28` with identical scores. We ran two blocks on each of eight [dev problems](../coding-v2/manifest.json). Codex generated ranked triples using gpt-6.3-astra with high reasoning effort. The task asked for plans only. Sonnet 5.5 judged each pair blind in both orders. Intervals resample whole projects. The sealed set stayed untouched.

The judge repeated its first decisive winner on 6/8, 1/6 and 5/7 plain-vs-plain controls respectively. The first challenger's controls were particularly unstable. Three reversed and two became ties. Controls never enter the score.

A single direct plain call was the closest estimated match in every run. Actual tokens varied. Each cell below gives total Codex tokens with the median per slot in parentheses. The original column counts only fresh head-to-head opponents.

| Run | Candidate | Plain | Original | Judge tokens |
|---|---:|---:|---:|---:|
| Start | 727,235 (45,882) | 712,970 (45,129) | — | 92,104 |
| Round 1 | 767,715 (46,316.5) | 734,688 (44,085.5) | 721,421 (46,028.5) | 155,365 |
| Round 2 | 681,795 (42,552.5) | 693,427 (44,007.5) | 681,379 (43,245) | 152,968 |
| Replication | 2,293,941 (45,596) | 2,050,536 (43,356.5) | 2,080,421 (44,481) | 646,975 |

Matching was approximate. In the replication round 1 used 11.9% more tokens in total than plain. The replication used 6,424,898 Codex tokens across 144 calls and 646,975 judge tokens across 336 calls.

**Total including the initial search** was 12,145,528 Codex tokens across 272 calls, counting cached input once, and 1,047,412 judge tokens across 544 calls. At most four Codex calls ran at once. Short lists and format errors counted as losses. All calls finished with usage and valid output. No retries were needed.
