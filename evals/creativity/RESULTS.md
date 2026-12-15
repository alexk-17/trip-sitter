# Does trip score higher at equal calls?

* **DAT — no measurable difference.** Trip scored 89.38 (88.18–92.22)
  versus 89.85 (89.14–92.87) for plain-xN. Trip's −0.47 gap fell inside
  the 5.34-point plain calibration spread.
* **AUT originality — better.** Trip scored 3.799 (3.573–3.842) versus
  3.277 (3.214–3.335) for plain-xN. The +0.523 gap cleared the 0.211
  plain calibration spread on the 1–5 scale.
* **NoveltyBench distinct₁₀ — inconclusive.** Trip scored 5.55 (4.95–5.80)
  versus 3.70 (3.60–4.15) for plain-xN. The +1.85 gap exceeded the
  0.45 calibration spread, but only four baseline runs finished. Five
  were required.

The three-test claim is unsupported. We compared a five-call adaptation
of trip against four independent plain drafts plus one merge, all on
gpt-6.3-astra at high effort. Costs differ even at equal call budgets.
These results cover the selected prompts and this adaptation.

## Scores and generation costs

Each score is the median with the full range across complete runs. Five
runs were attempted per cell. Tokens count input including cache hits
plus output including reasoning. Calibration and pilot costs are separate.

| Test | Arm | Median (min–max) | n | Failed | Calls | Tokens |
|---|---|---:|---:|---:|---:|---:|
| DAT | plain | 89.54 (88.69–90.12) | 5 | 0 | 5 | 39,901 |
| DAT | plain-xN | 89.85 (89.14–92.87) | 5 | 0 | 25 | 200,180 |
| DAT | microdose | 89.81 (86.64–92.27) | 5 | 0 | 5 | 41,003 |
| DAT | trip | 89.38 (88.18–92.22) | 5 | 0 | 25 | 202,915 |
| AUT | plain | 3.180 (3.091–3.260) | 5 | 0 | 5 | 41,065 |
| AUT | plain-xN | 3.277 (3.214–3.335) | 5 | 0 | 25 | 207,490 |
| AUT | microdose | 3.277 (3.232–3.505) | 5 | 0 | 5 | 42,097 |
| AUT | trip | 3.799 (3.573–3.842) | 5 | 0 | 25 | 220,759 |
| NoveltyBench | plain | 3.60 (3.25–3.80) | 4 | 1 | 50 | 473,281 |
| NoveltyBench | plain-xN | 3.70 (3.60–4.15) | 4 | 1 | 248 | 2,581,478 |
| NoveltyBench | microdose | 3.85 (3.65–4.15) | 5 | 0 | 50 | 495,319 |
| NoveltyBench | trip | 5.55 (4.95–5.80) | 5 | 0 | 250 | 3,054,985 |

Against single plain, trip scored 0.17 lower on DAT, 0.619 higher on
AUT and 1.95 higher on distinctness. All three verdicts stay the same.
Gaps use unrounded medians. Five extra plain runs set each spread.
These thresholds are descriptive and depend on a small sample.

## Completion and limits

The [120-second NoveltyBench pilot](results/noveltybench/pilot) lost
17 trip explorer calls and one plain-xN draft to timeout. This invalidated
10/10 trip sheets and 1/10 plain-xN sheets. Plain and microdose finished.
Before scoring we restarted all arms at 360 seconds per call, retaining
the five complete plain calibration runs. In round two, two plain calls
and four plain-xN drafts failed backend checks. Two plain-xN merges
therefore never ran. Both affected runs remain in the raw data.

Each NoveltyBench sheet answers 20 prompts in a shared context. Ten fresh
sheets give ten responses per prompt. The v1.0 classifier sees the first
128 tokens per answer. We omitted the 27B reward model and utility score.
Distinctness alone says nothing about answer quality. Failures measure
backend and format completion. Scoring does not certify factual accuracy.

[Plan and sources](PLAN.md) · [Raw outputs](results/) · [Run scores and token counts](results/summary.json)
