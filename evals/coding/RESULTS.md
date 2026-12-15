# Coding ideas and repository checks

**Trip lost every primary comparison.** The judge preferred plain-x5 in all 40 matched-budget pairs. It also preferred each cheaper alternative 40 times out of 40. The preference claim failed here.

**Feasibility tied at 3/3 for each arm.** Six small implementations passed. This sample cannot establish equivalent build rates.

**The Sitter flagged 7 of 8 false premises. Two reached keepers.** It missed one example and flagged another but kept it anyway. Eight false premises across only six runs give a fragile estimate. One rejection misrepresented a true claim.

This measures the [single-round runner](../../swarm/trip) at `c691fe641a71749d9109e237b14a8f1b01dfbe88`. The later multi-round design has not been tested here.

## What the judge preferred

| Arm | Wins against trip | Elo | Project bootstrap 95% interval |
|---|---:|---:|---:|
| plain | 40/40 | 1652.68 | 1652.68–1652.68 |
| plain-x2 | 40/40 | 1652.68 | 1652.68–1652.68 |
| plain-x5 | 40/40 | 1652.68 | 1652.68–1652.68 |
| microdose | 40/40 | 1652.68 | 1652.68–1652.68 |
| trip | — | 889.28 | 889.28–889.28 |

Every resample of eight projects reproduced the sweep. **The zero-width intervals do not imply certainty.** Unregularized Bradley–Terry has no finite estimate under complete separation. Half a win per side fixes the displayed gap. No primary comparison pitted the other arms against each other, so the shared rating cannot distinguish them.

The judge cited repetition on trip's side in all 160 primary verdicts and on the opponent's side in none. In [one scheduler pair](judge/queue/f6c4edbdc6e6516b.json), trip offered three ways to expose late starts. Plain covered lateness, interrupted polls and cancellations. The [judge chose plain](judge/verdicts/f6c4edbdc6e6516b.json). Across the 40 matched-budget pairs, plain-x5 averaged 4.85/5 on usefulness. Trip averaged 3.02/5 across its 160 presentations. The design compares whole lists. It says little about which single first pick a developer would prefer. With two explorers the runner returned two keepers and a wildcard 25 times. The other 15 triples contained one keeper, a wildcard and a killed pitch in third place.

### Repetition and scores

| Arm | Repetition mentions | Wording distance | Novelty | Usefulness | Feasibility |
|---|---:|---:|---:|---:|---:|
| plain | 0/40 | 0.908 | 3 | 5 | 4 |
| plain-x2 | 0/40 | 0.909 | 3 | 5 | 4.5 |
| plain-x5 | 0/40 | 0.912 | 3 | 5 | 4 |
| microdose | 0/40 | 0.916 | 3 | 5 | 4.5 |
| trip | 160/160 | 0.778 | 3 | 3 | 4 |

The three rubric columns are medians out of five over primary presentations. Each trip triple appears four times. **Usefulness showed the largest gap.** Median novelty was identical. These diagnostics were added after scoring and did not change any winner.

Wording distance averages the three pairwise Jaccard distances within each triple, then averages over the 40 triples per arm. Tokens are lowercase ASCII letters and digits grouped into words from titles and pitches. Higher values mean less shared vocabulary. Shared style can lower this measure even for different mechanisms.

We counted explicit repetition language in each side's clause of the judge's reason. The [analysis](analyze.py) matches variants, overlap, repeats, the same idea, near-identical ideas, twice, three ways or reliance on one trace. The measure describes how this judge explained the decisions. It cannot establish why the judge voted or how other judges would vote.

### Reliability and blinding

**Noise floor.** On plain vs plain across different runs, six of eight pairs tied twice. The other two repeated the same winner after reversal. That clears the planned agreement check on decisive pairs (2/2) but gives very little evidence for fine distinctions. None of the eight pairs had identical JSON.

**Position.** All 24 reversed cross-arm pairs repeated the winner. X won 75/160 initial cross-arm presentations and 86/184 including reversals (46.7%). Across all 200 presentations X won 88, Y won 100 and 12 tied. The 32 reversed presentations and eight original plain controls were excluded from Elo.

**Judge setup.** Local `claude -p` failed authentication. A separate pinned Claude Sonnet 5.5 session evaluated the [blinded queue](judge/queue), with problem, rubric and ranked triples only. [Raw verdicts](judge/verdicts) and the [decoded pairs](results/verdicts.json) are available. The judge read files individually in sorted pair-ID order. It used file access for reading pairs and recording verdicts. Instructions excluded the key and project materials, but access restrictions were not technically enforced. Shared context could help recognition across presentations. Blinding was imperfect even with labels removed. In [the slug preview pair](judge/queue/02c48003616345d7.json), trip's first-person sabotage language and theatrical titles give away the style. Its preview APIs also overlap. We cannot separate those effects here. This is one model's judgment without fresh CLI sessions for each side swap.

## What the comparisons cost

Eight [pinned projects](manifest.json) × five shuffled blocks × five arms produced 200 ranked triples. All used Codex `gpt-6.3-astra` with high reasoning effort. The extra plain-x5 arm matches trip's six calls. Plain-x2 matches the two explorers.

| Arm | Calls in completed runs | Calls with retries | Recorded generation tokens |
|---|---:|---:|---:|
| plain | 40 | 40 | 1,886,162 |
| plain-x2 | 120 | 120 | 2,243,844 |
| plain-x5 | 240 | 240 | 3,264,665 |
| microdose | 40 | 40 | 1,843,938 |
| trip | 240 | 248 | ≥4,189,471 |

Trip used 4,131,252 tokens on completed runs, 27% more than plain-x5. Totals count input including cached context plus output. One timed-out invocation returned no usage. Three [partial trips](results/failures) timed out during exploration or criticism under the shared concurrency limit. Only those missing slots were rerun. The harness now queues local callers fairly. Token counts exclude implementation, judging and setup probes.

## Can a fresh agent build the first idea?

We took the first block's first pick on three projects. Each isolated implementation had 300 seconds, with the same external checks as its unmodified pin. Times include the checks. Each patch changed production code and reapplies cleanly.

| Repository and check | Plain | Trip |
|---|---:|---:|
| schedule · 81 unit tests | [Pass, 56.2 s](results/builds/schedule-1-plain.diff) | [Pass, 50.8 s](results/builds/schedule-1-trip.diff) |
| clsx · main source assertions via Node | [Pass, 70.2 s](results/builds/clsx-1-plain.diff) | [Pass, 103.2 s](results/builds/clsx-1-trip.diff) |
| inih · compiled configurations and expected outputs | [Pass, 49.9 s](results/builds/inih-1-plain.diff) | [Pass, 61.7 s](results/builds/inih-1-trip.diff) |

The checks cover existing behavior. They do not test feature completeness, packaging or every new code path. Implementation added 299,690 plain and 353,996 trip tokens.

## Which claims survived?

| Measure across 40 complete trips | Total | Median per run | Range |
|---|---:|---:|---:|
| Existing-code claims | 539 | 13 | 5–27 |
| False claims | 8 | 0 | 0–2 |
| False claims contradicted | 7 | 0 | 0–2 |
| False claims in killed pitches | 6 | 0 | 0–2 |
| False claims in keepers | 2 | 0 | 0–1 |
| True claims wrongly rejected | 1 | 0 | 0–1 |

The [labels](results/claims) cover all 160 pitches, counting repeated facts once per pitch. They include specific premises implied by concrete examples. Truth comes from pinned source and test lines. A separate extraction trial on schedule inferred background details, so the final audit used direct source checks throughout. We recorded 54 manual spot checks. The Sitter writes one grounding per pitch. We interpreted its evidence and reason for each claim, yielding 182 verified, 8 contradicted and 349 unverified, including silence. The [20 additional claims](results/partial_claims) from interrupted runs never got a Sitter decision and are excluded.

- [uthash, block 2, pitch 1](results/ideas/uthash-2-trip.json) describes eight keys in eight buckets with seven empty. The stock table starts at 32 buckets and doubles. The Sitter kept it without addressing the example.
- [slugify, block 5, pitch 3](results/ideas/slugify-5-trip.json) assumes Café maps to Cafe. The Sitter correctly noted that preserving case requires an option, then kept the idea. This counts as both caught and leaked. Running the default function returned `cafe`.
- [p-limit, block 4, pitch 1](results/ideas/p-limit-4-trip.json) predicts three waiting jobs after five blocked submissions at concurrency two. We reproduced pending counts of 0, 0, 1, 2, 3. The Sitter rejected a prediction of five the pitch never made. It also cited duplication, so the factual error may not have changed the outcome.

The other six false premises concerned two missing sort trace hooks, two more default casing examples, an existing accented-character map and an existing table lock. Three readings are debatable. Eight buckets could be an abstract illustration, the lock could belong to the caller, and the character map could refer to a dependency. Excluding those three leaves five flags and one keeper leak in five false premises. No false claims were planted.

[Plan and replay instructions](PLAN.md) · [Machine-readable summary](results/summary.json) · [All generation outputs](results/ideas)
