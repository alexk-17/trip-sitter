# Trip reliability on the coding rerun repos

**Trip finished 15 of 16 attempts (93.75%) at the 450 s Codex default.** The [300 s rerun](../coding-v2/RESULTS.md#reliability-and-cost) finished 13/40 on the first attempt and 18/40 after replacements. Here, **n = 16**, with one attempt per slot and no replacements. We did no judging and make no preference claim.

- **Failures by step** — One short list at the Sitter's final selection. On [string-width, block 2](results/failures/string-width-2.json), the loop completed with two keepers and a wildcard. No other step failed. There were zero timeouts.
- **Wall time** — Across all 16 attempts the median was 327.48 s and the maximum was 373.60 s, 76.40 s below the 450 s budget. Ten of the 15 successful attempts took longer than 300 s.
- **Cost** — 7,240,119 tokens across 289 calls, including the short list. Every call reported usage. Tokens count input (including cached input) plus output.

The old rerun had 46 timeouts in 66 attempts, 38 during final selection. This smaller check used a later runner and only the first two blocks. It can't isolate the effect of the budget change.

## Attempts

A finished attempt requires a complete report with three ranked keepers. A wildcard doesn't count. [Per-call records](results/attempts.json) include the step, elapsed seconds and usage. The Missing column counts calls without usage.

| Repo | Block | Outcome | Wall (s) | Calls | Tokens | Missing | Keepers |
|---|---:|---|---:|---:|---:|---:|---:|
| mitt | 1 | Finished | 323.44 | 19 | 428,367 | 0 | 3 |
| go-humanize | 1 | Finished | 324.66 | 19 | 417,669 | 0 | 3 |
| cachetools | 1 | Finished | 373.60 | 19 | 718,880 | 0 | 3 |
| log.c | 1 | Finished | 284.06 | 19 | 335,849 | 0 | 3 |
| json.lua | 1 | Finished | 343.79 | 19 | 362,519 | 0 | 3 |
| string-width | 1 | Finished | 330.30 | 19 | 492,476 | 0 | 3 |
| ruby-progressbar | 1 | Finished | 234.31 | 14 | 372,182 | 0 | 3 |
| tabwriter | 1 | Finished | 342.83 | 19 | 479,128 | 0 | 3 |
| mitt | 2 | Finished | 346.39 | 19 | 416,874 | 0 | 3 |
| go-humanize | 2 | Finished | 248.00 | 14 | 386,644 | 0 | 3 |
| cachetools | 2 | Finished | 346.98 | 19 | 684,191 | 0 | 3 |
| log.c | 2 | Finished | 298.87 | 19 | 337,227 | 0 | 3 |
| json.lua | 2 | Finished | 316.08 | 19 | 371,774 | 0 | 3 |
| string-width | 2 | [ShortList (sitter)](results/failures/string-width-2.json) | 340.15 | 19 | 473,504 | 0 | 2 |
| ruby-progressbar | 2 | Finished | 360.68 | 19 | 599,795 | 0 | 3 |
| tabwriter | 2 | Finished | 261.97 | 14 | 363,040 | 0 | 3 |

## Method

We ran main at `9043a2e` on the eight [pinned repos](../coding-v2/manifest.json) in manifest order, first block 1, then block 2. We reused [the rerun harness](../coding-v2/experiment.py) for clean checkouts, problem text, isolated Codex calls and usage capture, with the current runner's backend command and reply parser.

The only arguments to `trip` were `"<problem>" --repo "<checkout>"`. Each problem was `<name> (<language>). <manifest problem> Propose small, concrete features. No new dependencies.` Codex was the default backend. The harness passed `-m gpt-6.3-astra -c 'model_reasoning_effort="high"'` to Codex. We passed neither `--budget-seconds` nor `--psychonauts`. The defaults were 450 s overall, 120 s per call, four psychonauts, adaptive dose and up to three rounds.

We ran one trip at a time with up to four concurrent Codex calls. No other arms shared those slots. Wall time covers the runner invocation through report writing, excluding checkout.
