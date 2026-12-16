# Does dose help?

**Coding ideas lost 63 of 74 comparisons.** The dose arms won seven and tied four. At every dose the judge scored trip higher for novelty (3.35–3.61 vs 2.99) and substantially lower for usefulness (2.72–3.11 vs 4.65). Higher fixed doses used more varied wording. Dose 5 won none of its 18 comparisons.

**Dose 5 improved alternative-use originality.** Its median beat fresh plain by 0.297 on a 1–5 scale, above the 0.211 calibration spread. The other three arms fell inside that spread.

**No DAT arm cleared the calibration spread.** Dose 3 came closest at +4.47 points against a 5.34-point spread. One failed dose 1 sheet left too few scores to draw a conclusion there.

This tests the loop at `e402e3c`, with the “keepers must differ” fix and before the later repo fact sheet. Coding used two psychonauts instead of the default four. To limit cost, we selected the first four pinned projects in manifest order before generating. AUT and DAT used four tool-free operators with a [sheet adapter](tasks.py). See the [plan](PLAN.md) and [machine-readable summary](results/summary.json).

## Coding preferences

The judge compared each ranked triple to fresh plain from the same block. W/T/L and outright win rates count only first presentations. The three 1–5 ratings are means over those presentations. Distance is the mean pairwise Jaccard distance within a triple, averaged over complete triples, with the full range in parentheses.

| Arm | W/T/L | Win rate | Novelty | Usefulness | Feasibility | Wording distance |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 2/2/14 | 11.1% | 3.50 | 3.11 | 3.83 | 0.828 (0.722–0.920) |
| 3 | 2/1/15 | 11.1% | 3.61 | 3.06 | 3.17 | 0.848 (0.693–0.930) |
| 5 | 0/1/17 | 0% | 3.44 | 2.72 | 3.17 | 0.860 (0.757–0.948) |
| Adaptive | 3/0/17 | 15.0% | 3.35 | 3.00 | 3.35 | 0.830 (0.667–0.949) |
| Fresh plain, 13 calls | 63/4/7 | 85.1% | 2.99 | 4.65 | 4.50 | 0.920 (0.873–0.950) |
| Historical trip, six calls | 0/0/20 | 0% | 2.65 | 3.00 | 3.80 | 0.767 (0.709–0.858) |

Fresh plain ratings pool 74 presentations of 20 triples. The supplemental [historical comparison](judge/historical/decoded.json) paired the same fresh plain outputs with single-round trip. The old runner lost all 20. Its smaller budget and the missing loop pairs limit attribution. For reference, [published](../coding/RESULTS.md) eight-project distances were 0.778 for trip, 0.908 for plain and 0.912 for plain-x5. Neither published plain arm entered these pairs.

A separate Claude Sonnet 5.5 judge used one fresh context per file, shuffled with seed 31. The original 160/160 sweep used a shared session. The new [queue](judge/queue) has 74 primary comparisons, ten reversals and eight control presentations. All ten reversed comparisons repeated the winner. The historical set repeated three of three. Plain-vs-plain controls repeated two of three decisive first winners. That clears the published majority rule with **weak evidence**. Two of the four controls had a tie in one order. See the [verdicts](judge/verdicts) and [decoded pairs](judge/decoded.json).

Blinding removed labels only. Theatrical titles such as “Hostage Clock” in the [scheduler triple](results/coding/schedule-1-dose-5.json) can reveal the method. The judge saw unedited titles and pitches. The first three ranked cards included nine killed fillers at dose 5 and one at adaptive. This evaluates whole lists, including that presentation choice. Shared vocabulary can depress distance even when mechanisms differ.

### Reliability

Each cell shows completed triples / failed attempts. The two adaptive replacements account for the extra attempts. All other missing slots stayed empty.

| Project | 1 | 3 | 5 | Adaptive | Fresh plain |
|---|---:|---:|---:|---:|---:|
| schedule | 5/0 | 4/1 | 4/1 | 5/0 | 5/0 |
| clsx | 5/0 | 5/0 | 4/1 | 5/0 | 5/0 |
| inih | 3/2 | 5/0 | 5/0 | 5/2 | 5/0 |
| Mercenary | 5/0 | 4/1 | 5/0 | 5/0 | 5/0 |
| Total | 18/2 | 18/2 | 18/2 | 20/2 | 20/0 |

**Eight of 102 attempts failed.** Dose 1 had one malformed reply and one capture failure. Dose 3 had two timeouts. Dose 5 had one capture failure and one timeout. Adaptive had one malformed reply and one schema failure. The first four failures all hit inih. Two third-round psychonaut arrays ended without a closing bracket. A multiline example broke the Sitter's one-line reason rule. Both format issues ended otherwise advanced runs. See the [original failed adaptive attempts](results/failures/coding). Two timeouts occurred before any model call started. The two capture failures have no publishable reply for the failing call, so the specific causes are unknown.

## Alternative Uses Task

Each run averaged 15 OCSAI2 originality ratings. All five sheets per arm scored. Compare the median gap with the [published calibration spread](aut-calibration.json), a descriptive threshold from five plain runs.

| Arm | Median (range) | Gap vs fresh plain | Result |
|---|---:|---:|---|
| 1 | 3.287 (3.246–3.593) | −0.022 | No measurable difference |
| 3 | 3.325 (3.195–3.480) | +0.016 | No measurable difference |
| 5 | 3.607 (3.351–3.771) | +0.297 | Better |
| Adaptive | 3.452 (3.273–3.641) | +0.143 | No measurable difference |
| Fresh plain, 12 calls | 3.309 (3.259–3.380) | — | Baseline |

[Raw sheets](results/aut) · [Ratings](results/scores/aut)

## Divergent Association Task

One [dose 1 attempt](results/dat/dat-3-dose-1.json) failed on extra text after a psychonaut's JSON value. This leaves four sheets, so its comparison is inconclusive. The other arms completed all five. The [calibration spread](dat-calibration.json) is 5.342 points.

A separate CPU worker scored the sheets with the pinned dictionary and GloVe vectors. Each returned score file matched its raw sheet's SHA-256 digest.

| Arm | Median (range) | Gap vs fresh plain | Result |
|---|---:|---:|---|
| 1 | 90.86 (89.17–91.89) | +1.30 | Inconclusive |
| 3 | 94.03 (86.63–94.42) | +4.47 | No measurable difference |
| 5 | 91.52 (87.46–92.06) | +1.96 | No measurable difference |
| Adaptive | 92.05 (89.20–95.85) | +2.48 | No measurable difference |
| Fresh plain, 19 calls | 89.56 (87.39–91.25) | — | Baseline |

[Raw sheets](results/dat) · [Scores](results/scores/dat)

## Cost and stopping

All arms used isolated Codex gpt-6.3-astra at high effort. The fresh comparator used the pooled median number of completed loop calls per test, including its final merge. AUT rounded 11.5 up to 12. Costs cover every attempt, including the two failed adaptive originals. Rounds show the median and range for completed loops. Flags count Sitter boundary crossings among checked pitches in completed runs. They have no independent truth labels.

| Test | Arm | Calls | Reported tokens | Rounds | Flags / checked |
|---|---|---:|---:|---:|---:|
| Coding | 1 | 234 | 5,459,926 | 3 (1–3) | 1/196 |
| Coding | 3 | 224 | 5,574,766 | 3 (1–3) | 3/200 |
| Coding | 5 | 129 | 2,842,160 | 1 (1–1) | 0/72 |
| Coding | Adaptive | 266 | 6,603,747 | 3 (1–3) | 2/220 |
| Coding | Fresh plain | 260 | 2,909,356 | — | — |
| AUT | 1 | 85 | 956,680 | 3 (1–3) | 1/104 |
| AUT | 3 | 75 | 836,723 | 3 (1–3) | 3/88 |
| AUT | 5 | 45 | 440,365 | 1 (1–1) | 0/40 |
| AUT | Adaptive | 60 | 620,696 | 2 (1–2) | 1/64 |
| AUT | Fresh plain | 60 | 507,886 | — | — |
| DAT | 1 | 86 | 804,853 | 3 (3–3) | 0/96 |
| DAT | 3 | 95 | 924,166 | 3 (3–3) | 0/120 |
| DAT | 5 | 45 | 409,619 | 1 (1–1) | 0/40 |
| DAT | Adaptive | 95 | 924,155 | 3 (3–3) | 0/120 |
| DAT | Fresh plain | 95 | 769,721 | — | — |

The 1,854 generation calls reported 30,584,819 tokens, counting cached input and reasoning once. Cancellation cleanup hit a missing import in the running process after one clsx and one DAT failure. Three sibling calls lack usage and the token total is a lower bound. No affected attempt was rerun. The committed harness includes the import.

Dose 5 stopped after one round every time, using seven calls on coding and nine on AUT and DAT. Interpretation combines dose, stopping and available search budget. Early stopping, missing pairs, overlapping comparison sets and just four projects limit generalization. The study measures judged ideas and creativity scores. It did not test implementations.
