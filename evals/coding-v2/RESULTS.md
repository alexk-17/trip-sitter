# Coding ideas on eight held-out repositories

**No measurable difference between trip and plain-x18.** Each won eight times and two pairs tied. Trip beat the published runner, but it produced only 18 of 40 requested triples. The judge could compare proposals only when both arms finished.

| Verdict for the first arm | Comparison | Wins | Ties | Losses | Judged / planned |
|---|---|---:|---:|---:|---:|
| No measurable difference | **trip vs plain-x18** | 8 | 2 | 8 | 18 / 40 |
| Win | trip vs trip-old | 17 | 0 | 1 | 18 / 40 |
| No measurable difference | trip vs plain | 7 | 1 | 10 | 18 / 40 |
| No measurable difference | trip vs microdose | 3 | 0 | 15 | 18 / 40 |
| Loss | trip-old vs plain | 0 | 0 | 40 | 40 / 40 |

The [preregistered rule](PLAN.md) requires non-overlapping 95% Elo intervals and a passing control. Microdose won 15 of 18 direct comparisons, but its interval overlaps trip's from 1666.15 to 1700.63. The rule leaves that contrast unresolved. Overlap does not establish equivalence.

## Reliability and cost

**Trip returned three keepers on 13 of 40 first attempts.** One replacement for each of 26 timeouts recovered five more triples. Across 66 attempts, 46 timed out and two returned only two keepers. We retained all [failed attempts](results/failures). Neither short list was replaced or padded with a wildcard. Every other arm completed all 40 slots on its first attempt.

| Arm | Valid triples | Attempts | Calls | Median calls per valid triple | Recorded tokens |
|---|---:|---:|---:|---:|---:|
| trip | 18/40 | 66 | 1,117 | 14 | ≥24,825,642 |
| plain-x18 | 40/40 | 40 | 760 | 19 | 7,714,615 |
| plain | 40/40 | 40 | 40 | 1 | 1,822,882 |
| microdose | 40/40 | 40 | 40 | 1 | 1,877,664 |
| trip-old | 40/40 | 40 | 240 | 6 | 4,151,746 |

**46 of 1,117 trip calls timed out (4.1%), ending 46 of 66 attempts (69.7%).** The Sitter ran out of time during final selection 38 times, integration ran out six times and the critic twice. All 46 interrupted calls ran for less than 120 seconds. The shared 300-second deadline expired before the individual call limit. This was the default at `81ef2c8`. Separate defaults of 450 seconds for Codex and 600 seconds for Claude landed later in `24eab3a`. This experiment does not measure reliability under those budgets. Trip-old retained its published 420-second limit.

All generation used isolated Codex gpt-6.3-astra with high reasoning effort. Both [pilots](sizing.json) took 19 calls, fixing plain-x18 at 18 independent pools and one merge. Among successful main trips, four took nine calls, eight took 14 and six took 19. Matching the pilots gave plain-x18 five more calls than the median completed trip. Trip's 18 successful runs used 5,838,693 tokens. The table includes all main attempts.

The two pilots added 38 calls and 820,629 tokens. [Generation totals](results/costs.json) were 2,235 calls and **at least 41,213,178 tokens**, including cached input once and excluding judging. The 46 interrupted calls returned no usage, so the recorded total cannot establish compliance with the 45M ceiling.

## Coverage and judge controls

We treated 22 missing trip triples as missing observations. Each removed four primary comparisons. The [101 exclusions](judge/excluded.json) comprise 88 primaries and 13 planned swaps. The remaining [145 presentations](judge/queue) comprise 112 primaries, 17 cross-arm swaps and 16 plain controls. Only primaries enter the ratings.

| Project | Pairs per trip contrast | Trip-old vs plain |
|---|---:|---:|
| mitt | 3 | 5 |
| go-humanize | 2 | 5 |
| cachetools | 1 | 5 |
| log.c | 5 | 5 |
| json.lua | 2 | 5 |
| string-width | 1 | 5 |
| ruby-progressbar | 1 | 5 |
| tabwriter | 3 | 5 |

Every project connects all five arms. Three projects contribute just one triple each to every trip contrast, while log.c contributes five. Timeouts can favor runs that stop early. The observed preferences apply only to completed triples and cannot predict how the missing ones would have scored.

**Noise floor passed.** On eight plain-vs-plain controls, seven first presentations were decisive. Six repeated the same winner after reversal (85.7%), above the required majority. One became a tie and the one initial tie became decisive. No control reversed its winner or tied twice.

Claude Sonnet 5.5 judged each file in a fresh subagent without access to the key or results. All 145 [verdicts](judge/verdicts) matched the queue one-to-one. Among 17 cross-arm swaps, 13 repeated a winner, three reversed it and one tied in only one order. Agreement was 13/16 on decisive first presentations. X won 69 of 109 decisive primaries (63.3%), 78 of 126 decisive cross-arm presentations including swaps (61.9%) and six of 14 decisive control presentations (42.9%). Side imbalance and recognizable writing styles remain possible sources of bias.

## Ratings and wording

| Arm | Elo | Project bootstrap 95% interval | Wording distance | Change from published trip (0.778) |
|---|---:|---:|---:|---:|
| trip | 1539.01 | 1388.16–1700.63 | 0.761 | −0.017 |
| plain-x18 | 1539.01 | 1415.52–1642.82 | 0.903 | +0.125 |
| plain | 1619.41 | 1498.98–1766.63 | 0.906 | +0.128 |
| microdose | 1797.51 | 1666.15–2086.56 | 0.908 | +0.130 |
| trip-old | 1005.07 | 838.97–1139.35 | 0.805 | +0.027 |

The [scoring script](score.py) fits Bradley–Terry across the five observed matchups, counts ties as half and adds half a win per side per matchup. It centers Elo at 1500 and resamples whole projects 2,000 times. See [scores by project](results/scores.json).

Wording distance averages the three pairwise Jaccard distances within each valid triple, then averages over triples. Tokens are lowercase ASCII alphanumeric words from titles and pitches. Trip shared more vocabulary than the [published baseline](../coding/RESULTS.md) and trip-old on these problems. Shared proposal structure can lower distance even when mechanisms differ. The published tasks differ, and trip-old here has 40 triples against trip's 18.

## Grounding and premise checks

The 18 successful trip reports contain 304 original pitches. The Sitter flagged 22 as ungrounded and recorded 13 boundary crossings. The final reports contain 54 keepers, 18 wildcards and 232 kills. Only the 54 keeper titles and summaries went to the judge. Trip-old's 120 judged pitches contained 58 keepers, 40 wildcards and 22 killed fillers under the published selection rule. The before-and-after comparison includes changes in selection, presentation and call budget, so it cannot isolate the effect of scouting.

We [checked 24 existing-code premises](results/claims.json) in the first ranked original pitches from block one against the [pinned source](manifest.json). Four trip and eight trip-old reports qualified. All 24 premises were true. The Sitter supported 17 and left seven unverified. **False-claim detection remains untested.** This small sample covers selected original pitches and does not audit every final summary.
