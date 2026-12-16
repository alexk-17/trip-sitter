# Which pitches survive?

**Give the generators different user problems to solve.** Every tested operator contributed to a win, so pruning one on the evidence would be premature. First-round pitches supplied 60 of 77 keepers. Every pool already had a pitch that the Sitter rated 5 for usefulness. Yet the judge preferred the opponent on usefulness in all eight losses to plain-x18.

## What we can observe

[Recompute](yield_analysis.py) with `python evals/pool-climb/yield_analysis.py` for the [pool and vote records](analysis.json). We used the 18 completed coding-v2 reports, 48 failed attempts and one saved reliability shortlist, excluding pilots and the old runner. There are 1,456 pitches in 67 pools. Of those, 1,296 passed the Sitter's round checks. The other 15 reliability attempts have no saved pitches.

Only 27 reports reached a recorded selection. Those include six integration timeouts and three short lists, with 496 pitches and 77 keepers. We exclude the other 40 from keeper rates because unfinished selection isn't a rejection. The 18 judged reports have 54 keepers. The judge compared **lists**. We cannot tell which individual idea won a vote.

## Yield and judged outcomes

The table counts pitches from the 27 ranked pools. The last three columns count keepers in winning, tied and losing triples against plain-x18. Each of 18 primary votes contributes three keeper appearances. Each section partitions the same pitches. Plain-x18 matched historical call counts. The new climb matches token spend.

| Pitch source | Pitches | Kept | Yield | Win | Tie | Loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Inversion | 124 | 32 | 25.8% | 11 | 2 | 9 |
| Recombination | 124 | 17 | 13.7% | 8 | 1 | 5 |
| Constraint removal | 124 | 15 | 12.1% | 2 | 1 | 5 |
| Cross-domain analogy | 124 | 13 | 10.5% | 3 | 2 | 5 |
| Dose 1 | 6 | 0 | 0% | 0 | 0 | 0 |
| Dose 2 | 390 | 73 | 18.7% | 23 | 6 | 23 |
| Dose 3 | 90 | 4 | 4.4% | 1 | 0 | 1 |
| Dose 4 | 10 | 0 | 0% | 0 | 0 | 0 |
| Round 1 | 216 | 60 | 27.8% | 20 | 5 | 19 |
| Round 2 | 176 | 15 | 8.5% | 4 | 1 | 5 |
| Round 3 | 104 | 2 | 1.9% | 0 | 0 | 0 |

No dose 5 or other operator was tried. Dose changes follow earlier weak pitches or boundary crossings. Later rounds occur when the run has yet to reach its stopping criterion. These associations cannot establish the effect of changing a dose or round count.

Counting each primary comparison once by **first keeper**, inversion led 14 wins, 1 tie and 13 losses. Recombination led 10 wins and 10 losses. Analogy led 6 wins, 2 ties and 4 losses. Constraint removal led 5 wins and 7 losses. The four opponents and repo mix differ in difficulty. Only two judged triples had a first keeper from a later round.

## Why lists lost

| Opponent | Wins | Ties | Losses | Lower usefulness in losses | Lower feasibility in losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain-x18 | 8 | 2 | 8 | 8 | 3 |
| Plain | 7 | 1 | 10 | 9 | 7 |
| Microdose | 3 | 0 | 15 | 9 | 10 |
| Old trip | 17 | 0 | 1 | 1 | 1 |
| Total | 35 | 3 | 34 | 27 | 21 |

The loss columns can overlap. Reversals of presentation order add three losing votes and six winning votes on the same lists. We exclude them from the totals. A broad search of reasons for explicit overlap, variants, duplication and equivalent phrasing flagged all 34 primary losses. This is a whole-reason flag, which can also match the opponent. It uses a broader definition than a literal duplicate count.

- On [log.c](../coding-v2/judge/verdicts/7d241569cadfbdce.json) the judge saw three ways to suppress routine output. A bounded context buffer before errors served another need. In a [win on the same repo](../coding-v2/judge/verdicts/0b31022b5e7ceb1d.json) the same family of ideas won on urgent-event bypass, memory bounds and exact tests. Overlap alone doesn't determine a vote.
- On [json.lua](../coding-v2/judge/verdicts/afe516bc1797d12f.json) two single-field edits overlapped and the remaining codec bundled several changes. On [mitt](../coding-v2/judge/verdicts/7dfb195e75ae46e8.json) a scoped subscription and a solution for late attachment directly addressed two different lifecycle failures.

The maximum usefulness among eligible pitches was 5 in **67/67 pools**. The median pool had 15 eligible pitches rated at least 4. The Sitter's first keeper scored 5 in **27/27 ranked reports**. Its own scores leave no room to detect better coverage of user needs.

## Usefulness agreement on the same lists

On each of the 18 judged lists, average the Sitter's three final keeper usefulness scores. Compare that to the judge's mean whole-list usefulness across four primary opponents. **The Sitter was higher on 18/18 lists**, averaging 4.80 against 3.76, a gap of 1.03 points before rounding. Only 4/18 list means were within half a point. Pearson correlation was −0.12. The Sitter's means range from 4.33 to 5, and several lists come from the same repository. The narrow range and small sample limit interpretation. List scores may penalize repetition that individual scores miss. Individual judge scores are unavailable.

## Order of trials

1. Change the brief alone. Ask for distinct observable pain points anchored in the repository, leaving solution choice to the psychonauts.
2. Fill the three keeper slots before reserving a wildcard. This priority follows a new observation during the first trial. Each of the first three short lists contained two keepers and a wildcard. The trial tests whether the strongest grounded long shot can take the third slot without relaxing the checks.
3. Cap generation at one round. This tests how much the first eight pitches can do against a correspondingly cheaper plain arm.
4. Try the microdose method inside each tool-free generator call, holding the number of calls per round, dose rules, checks, critic and selection fixed. Single-call microdose won 15 of its 18 direct comparisons.
5. If the stop rule allows, test operator allocation and round allocation separately. No operator had zero wins and the third round supplied only two keepers, so these have weaker support.

Use the shared harness's eight dev problems, two blocks per repo, with both orders judged and failures charged. Stop after two rounds without a gain or eight rounds. No trial can advance without the calibrated acceptance rule and at least 90% completion.
