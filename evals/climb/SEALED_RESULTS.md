**PASS on the preregistered microdose change test.** Final microdose finished 24/24 and scored **72.92% against current microdose**. The paired 95% interval was **56.25%–87.50%**. Its lower endpoint cleared 50%, and the finish rate cleared 90%. All 24 pairs were judged in both orders.

**Against token-matched plain, final microdose scored 64.58% and current microdose scored 52.08%.** Both problem-level intervals include 50%. The evidence supports the change over the previous skill. Superiority over plain remains uncertain.

## Blind comparisons

| First side vs opponent | Wins | Ties | Losses | Score | 95% by problem | 95% by repo |
|---|---:|---:|---:|---:|---:|---:|
| Final vs current microdose | 15 | 5 | 4 | 72.92% | 56.25–87.50% | 56.25–89.58% |
| Final microdose vs plain-x3 | 12 | 7 | 5 | 64.58% | 47.92–79.17% | 56.25–72.92% |
| Current microdose vs plain-x2 | 9 | 7 | 8 | 52.08% | 35.42–68.75% | 41.67–60.42% |

The [plan at efc3091](SEALED_PLAN.md) specifies final vs current microdose as the only change test. The wider schedule was amended during execution, as detailed below. All three microdose contrasts have complete judge queues. Both skills and both matched plain arms finished every slot on the first attempt, so there were no automatic or double losses in these comparisons.

One paired observation combines the two orders. A split gives a tie worth half a point. A win and a tie give a win. The primary bootstrap used seed **725**, 2,000 draws of 24 problem IDs with replacement and sorted entries 50 and 1,950, counting from one. Both orders and all arms stayed together. Repo intervals resample eight whole repos with three problems each and are descriptive. The [votes and attempt costs](SEALED_RESULTS.json) use manifest order. The [raw archive](sealed-data/) includes every run record, judge input and verdict. Only 22 of 132 plain proposal replies used in completed runs were cached.

| Repo | Final vs current | Final vs plain | Current vs plain |
|---|---|---|---|
| R01 | TWL | TWL | TLW |
| R02 | LTW | WLW | WTT |
| R03 | TTW | LWW | WWL |
| R04 | WWT | WTL | LWW |
| R05 | LWL | TWL | LWT |
| R06 | WWW | TWT | TLT |
| R07 | WWW | WTW | TWL |
| R08 | WWW | WTW | LLW |

Each letter gives the result for one problem in order, from the first side’s perspective. W means win, T tie and L loss.

## Skill and matching

Current microdose came from `2e86d11`. Final changed only the skill file, using `b7307d2`. It asks the model to read relevant code and a nearby test, find a failure case and explain how each idea handles it. Both versions used isolated Codex gpt-6.3-astra high.

| Arm | Finished | Median tokens | Total recorded | Wording distance |
|---|---:|---:|---:|---:|
| Final microdose | 24/24 | 67,706 | 1,714,502 | 0.892 |
| Plain-x3 | 24/24 | 73,246.5 | 1,863,174 | 0.901 |
| Current microdose | 24/24 | 57,822 | 1,550,833 | 0.907 |
| Plain-x2 | 24/24 | 64,023.5 | 1,573,228 | 0.898 |

Each plain selector merged independent pools at the N chosen from the corresponding skill’s full median spend. Realized plain medians were 8.2% higher for final and 10.7% higher for current. Wording distance is the average within-triple word-set Jaccard distance.

| Comparison | Novelty | Usefulness | Feasibility | Reversals | X / Y / tie votes |
|---|---:|---:|---:|---:|---:|
| Final vs current | 3.67 / 3.17 | 4.08 / 3.83 | 4.06 / 4.08 | 5/24 | 22 / 25 / 1 |
| Final vs plain-x3 | 3.69 / 3.25 | 4.06 / 3.88 | 4.00 / 3.98 | 7/24 | 23 / 25 / 0 |
| Current vs plain-x2 | 3.46 / 3.31 | 3.96 / 4.10 | 4.00 / 4.17 | 7/24 | 19 / 29 / 0 |

Scores are means over 48 presentations per row, in comparison order. Four plain-x3 controls ran in both orders. Both decisive first picks repeated. The other two first votes tied and became decisive on reversal. Across controls there were three X picks, three Y picks and two ties. Two decisive first picks give limited evidence about judge consistency.

## Trip completion only

Main trip finished **13/24 (54.17%)**, including two recoveries. It finished 11/24 on first attempts. Across seven replacements, six followed timeouts and one followed an interrupted call with missing usage.
On [path problem 1](sealed-data/runs/path-1-trip.json), the [publication check](../coding/bench.py) rejected the triple because it matched a local path, email or credential pattern. The harness discarded the text and did not record which pattern matched.

| Source slots | Finished | Short lists | Exhausted timeouts | Output check |
|---|---:|---:|---:|---:|
| Before the switch | 9/14 (64.29%) | 4 | 1 | 0 |
| After the switch, including the return to serial | 4/10 (40.00%) | 2 | 3 | 1 |
| Total | 13/24 | 6 | 4 | 1 |

## Execution changes and budget

- At **2026-12-16 20:59:49 UTC**, after 42 of 72 source slots, generation changed from one problem at a time and up to four Codex calls to two problems at a time and up to eight model calls combined, including at most four judges. Judging ran in shuffled batches as pairs became available. Independent plain pools started early only when a lower bound on the full median guaranteed they would be needed. All final N values used the 24-slot medians.
- At **21:23:38 UTC**, the second exhausted timeout in the first three trips after the switch triggered a return to serial source generation. One of these slots had lost its first attempt to a budget interruption. One trip already underway completed after the trigger. Of four trips started under two lanes, one finished. Of the next six started serially, three finished. The problem mix also changed, so these rates cannot isolate a concurrency effect.
- The projection stop after all 72 source slots interrupted the schedule before any matched plain contrast was complete. The full estimate reached 85,873,182 against 84M. Only microdose’s two matched plain arms and four assigned controls resumed, under a separate limit of 7M additional recorded Codex tokens. The trip baseline and its four controls were omitted. No trip preference estimate is available. This departure leaves the complete microdose change test and its thresholds unchanged.

## Actual usage

The continuation used **3,573,158 additional recorded Codex tokens**. Total sealed usage was **at least 29,378,046 Codex tokens**, including the skill and plain rows above, 19,452,642 for trip, 321,051 for microdose controls and 2,902,616 for unfinished trip-matched plain work. Input includes cached tokens once. Twelve interrupted calls lacked final usage, so the recorded figures are lower bounds. No reserves or forecasts are included in these totals.

The sealed judge used **152 Sonnet 5.5 calls and 293,184 tokens**, including eight control presentations. Including [earlier development and diagnostics](BASELINE.md), this thread recorded **at least 56,743,936 Codex tokens** and **437,265 judge tokens in 215 calls**.
