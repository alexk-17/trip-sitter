**Trip scored 43.75% against token-matched plain and missed the 90% finish guardrail.** On 16 dev pairs, main won four, tied six and lost six. Its 95% paired bootstrap interval was 21.88%–68.75%. The [self-play calibration](calibration.json) puts the noise width at **37.5 percentage points**, so a challenger’s lower bound must exceed **87.5%**. This estimate has low coverage. Only eight self-play pairs across seven problems had two valid triples.

# Starting score on main at `2e86d11`

The [eight practice problems](../coding-v2/manifest.json) each ran twice. Both trip arms used the same main code and 450-second default. The candidate arm also faced plain. The [champion snapshot](champion.json) retains all 16 slots, including failures. The [run records](BASELINE.json) contain the other arms, pair key, votes, diagnostics and costs. The sealed test set was never used.

| Candidate against | Wins | Ties | Losses | Judged | All-slot score |
|---|---:|---:|---:|---:|---:|
| Plain, 53 pools and a merge | 4 | 6 | 6 | 12/16 | 43.75% |
| Main, independent champion | 9 | 0 | 7 | 8/16 | 56.25% |

Each tie gives half a point. Four short lists explain four of the six losses to plain. Among the 12 judged pairs the candidate won four, tied six and lost two. All six ties came from opposite verdicts after swapping sides. Sonnet selected X on 18 of 24 presentations. Counting only first attempts, including the initial timeout on mitt as a loss, gives 4 wins, 5 ties and 7 losses against the same plain baseline (40.63%).

## Noise and controls

On the eight judged self-play pairs the candidate won five and lost three. The other eight slots had four automatic wins, three one-sided losses and one double loss. Both arms get zero on a double loss. The two presentation orders agreed on all eight judged self-play winners. On the eight plain block 1 vs block 2 controls, seven decisive first picks repeated and one became a tie.

For the noise width, resample only problems with judgeable self-play pairs and randomly swap the two arms as a unit in each sampled problem. Half the 95th percentile of the absolute win-rate gap gives the width. For the score interval use all scheduled pairs and keep blocks and orders together. Both use 2,000 draws and seed 725. The [acceptance rule](README.md#blind-scoring) also requires a decisive majority and 90% completion. A small self-play sample makes the hurdle coarse.

## Finish rates and failures

| Arm | Finished | Short lists | Infrastructure failures across attempts | Unrecovered timeouts |
|---|---:|---:|---:|---:|
| Candidate trip | 12/16 (75%) | 4/16 (25%) | 1 | 0 |
| Champion trip | 11/16 (68.75%) | 4/16 (25%) | 2 | 1 |
| Plain | 16/16 (100%) | 0 | 0 | 0 |

The candidate timed out at selection on mitt block 1 and finished on its only replacement. The champion on cachetools block 1 timed out at selection, then at integration. All other slots had one attempt. No short list was padded or replaced.

| Short list | Candidate keepers | Champion keepers |
|---|---:|---:|
| string-width, block 1 | 1–2 | 1–2 |
| tabwriter, block 1 | 1–2 | — |
| ruby-progressbar, block 1 | — | 1–2 |
| mitt, block 2 | — | 1–2 |
| log.c, block 2 | — | 2 |
| json.lua, block 2 | 2 | — |
| tabwriter, block 2 | 2 | — |

A dash means no short list. Exact counts were unavailable for five early short lists. Each reached the tool-free integration step after selection, which requires at least one keeper, and failed the three-keeper check.

## Matching and diagnostics

The candidate’s median recorded slot cost including replacement work was 481,331 tokens. The published medians of 8,266 per pool and 42,461.5 per merge gave 53 pools. Plain’s realized median was 494,945.5, about 2.8% higher. The three interrupted serial calls lack usage, so measured trip costs are lower bounds.

| Arm | Recorded tokens | Calls | Novelty | Usefulness | Feasibility | Wording distance |
|---|---:|---:|---:|---:|---:|---:|
| Candidate trip | 7,676,303 | 302 | 3.58 | 3.67 | 3.46 | 0.756 |
| Plain | 7,996,601 | 864 | 2.83 | 3.92 | 4.25 | 0.909 |
| Champion trip | 7,571,937 | 292 | — | — | — | 0.767 |

Dimension means use only the 24 presentations against plain. Wording distance uses every completed triple in the arm. See the run records for self-play and control scores.

## Cost and scope

Serial generation used one trip at a time and at most four concurrent isolated Codex gpt-6.3-astra high calls. Its 1,458 calls recorded 23,244,841 tokens including cached input once. The 56 fresh Sonnet 5.5 judgments used 131,676 tokens. A separate smoke test and connectivity probe add seven Sonnet calls and 12,405 tokens. **Judge total was 63 calls and 144,081 tokens.**

An earlier batch with up to four concurrent trips recorded 3,597,268 tokens in 23 saved attempts. One finished, 11 timed out, two returned short lists and nine raised ValueError without enough detail to assign a cause. Four additional trips were interrupted. Their last live counter adds at least 270,755 tokens. This entire batch is excluded from scoring. The median of five short probes before serial generation was 5.06 seconds.

**Overall recorded Codex use was at least 27,365,890 tokens**, including 178,474 for the skill smoke test and 74,552 for diagnostics. Budget accounting with reserves was 32,795,135 against 45M. This includes 900k for three missing serial calls and 4.8M for the earlier batch (16 unmetered tool-free calls at 25k, seven readers at 200k and four interrupted trips at 750k). The interrupted counter increment is inside that reserve. These estimates cannot establish exact consumption.
