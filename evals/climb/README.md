# Climbing on coding ideas

From the checkout root with Python 3.11+, jsonschema 4.18+, Git history including the [coding harness](../coding/bench.py) pin, the [runner prerequisites](../../README.md), authenticated Codex and Claude CLIs, and network access to the model providers and public Git remotes, run

```sh
python evals/climb/run.py round1 --candidate skills/microdose/SKILL.md --champion-file evals/climb/champion.json
```

The positional name selects a directory under `.scratch/climb/`. Use a fresh name per experiment. Repeat the command to resume completed slots and valid verdicts. The harness keeps its checkout cache, temporary homes and results inside the worktree. Run one command per directory at a time.

- Each side accepts `trip` (current working tree defaults), a skill Markdown path (one repo-aware call using the coding skill wrapper), or a runner JSON file, for example `{"psychonauts": 3, "max_rounds": 2, "dose": "adaptive", "budget": 450}`. Both runner configurations use the same checkout.
- Use `--champion trip` for fresh main calls when running on main. Omit both champion options to measure only against plain. For a new calibration use `--candidate trip --champion trip --calibrate` before changing the runner. Never calibrate on a proposed improvement.
- The [dev problems](../coding-v2/manifest.json) are practice data. Two independent blocks on each of eight problems give 16 slots. Use `--projects mitt log.c` for a smoke run. Small subsets are exploratory. The [sealed problems and run data](sealed-data/) are now public. They are spent as a test set. See the [sealed results](SEALED_RESULTS.md).
- Codex gpt-6.3-astra high runs with fresh homes and the shipped sandbox. The runner has its own malformed-response retry. Each slot gets one recorded replacement only for a timeout, missing usage, a server 5xx or a backend error with a transient provider trace. Every other failure stands. A second failure loses the slot. Both arms follow the same rule. Only three ranked keepers count. We retain per-call token usage, failures and final triples. Input includes cached input once. Judge costs are separate.

## Budget matching

Generate the entire candidate first. Use the median recorded spend across requested slots, including failures and replacement costs. Estimate the cost of N independent tool-free plain pools plus a repository-aware selection using the medians of pool and selection calls in the 40 published coding-v2 plain-x18 runs. Choose the closest integer N, rounding halves up. At low spend also consider one direct plain call (no pool), using the median of the 40 plain runs. Use the same selection prompt as coding-v2. Report the chosen N and realized spend on both sides. Model usage varies and the match is approximate.

## Blind scoring

The judge receives only the problem, unchanged [rubric](../coding/pairs.py), ranked triples X and Y, and response format. Each order gets a fresh tool-free Sonnet process, with no session persistence. The first order is randomized. Plain block 1 against plain block 2 on each problem provides a control in both orders. Controls never enter the primary score. Inspect how often the same winner repeats among controls decisive on first presentation. Judge failure stops scoring until the missing verdict is obtained.

Combine each pair's two votes after undoing presentation order. A win and a tie count as a win. Opposing votes or two ties count as a tie. Score a win as 1, a tie as 0.5 and a loss as 0, over **all scheduled pairs**. A failed or short run loses automatically. Two failures give each side a loss and neither a win. Show decisive wins separately. Average each dimension across judged presentations only. Within each valid triple average the three pairwise Jaccard distances between sets of lowercase ASCII alphanumeric words in title and pitch, then average over triples.

For the 95% interval, draw eight problems with replacement (or the selected problem count), keeping both arms, both blocks and both orders together. Use 2,000 draws, seed 725, sorted endpoints 50 and 1,950 (one-based). For the noise width only, use self-play pairs with two finished triples. Resample the represented problems and symmetrize the null by randomly swapping the two complete arms within each sampled problem. Take half the 95th percentile of the absolute difference in win rates as the noise width. Two losses have zero paired difference and leave both raw win rates lower. The hurdle is 50% plus that width. With eight independent problems this estimate is coarse.

**Accept a challenger** only if it wins more decisive comparisons than the champion, the lower endpoint of its paired win rate strictly exceeds the calibrated hurdle, and it finishes at least 90% of requested slots. Ties and double failures award no decisive win. The primary metric remains its blind win rate against matched plain.

## Running and inspecting a comparison

The harness runs one trip at a time and limits generation to four concurrent clients. Each Sonnet vote uses an empty environment populated only with PATH, HOME, TMPDIR and proxy settings. Allow `api.anthropic.com` through the network policy. Sign in before running. There is no fallback judge.

The per-directory `--limit` defaults to 30000000 Codex tokens and can be set as high as 45000000. The harness checks projected plain spend, reserves 300,000 tokens for each in-flight or unmetered call and stops launching calls at the limit. This estimate cannot enforce a provider-side cap. Interrupted calls can have no usage. Recorded totals and the sizing median then use known tokens only. Keep a separate ledger across experiments. A killed process can lose usage for unfinished slots.

Read `scores.json` for the decision, win rates, intervals, diagnostics and separate costs. When replacements occurred, `first.json` also scores the first attempts alone against the same baseline size, counting every initial failure as a loss. The first dimension record in each comparison belongs to the candidate. See `sizing.json` for the matching calculation, `runs/` for slot records and `judge/` for the local key, blind queue, calls and verdicts. A repeat calibration prints the new hurdle. To use it pass `--calibration .scratch/climb/NAME/scores.json`.

Run the offline tests with `python -m unittest discover -s evals/climb`.

## Reusing the champion

The [published champion](champion.json) and [calibration](calibration.json) use the [serial dev run](BASELINE.md). The command above reuses both. A completed calibration writes `champion.json` in its run directory. To compare against the frozen main outputs without regenerating them, use the same dev pins and prompts and run

```sh
python evals/climb/run.py round2 --candidate skills/microdose/SKILL.md --champion-file .scratch/climb/main/champion.json --calibration .scratch/climb/main/scores.json
```

Replace `main` with the calibration run name. The snapshot contains both blocks, including failures. The historical champion costs remain in its arm diagnostics and are excluded from the new Codex total. The harness verifies the prompt, repo pin, slot, model and effort for each selected problem. A comparison without a calibrated hurdle reports the head-to-head result and withholds acceptance. Calibration flags fewer than 12 judgeable pairs as low coverage. With zero such pairs the hurdle is unavailable. See [the baseline status](BASELINE.md) before relying on a calibration.
