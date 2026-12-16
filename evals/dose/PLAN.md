# Dose study

Use the loop at e402e3c with two operators on coding and four on creativity. Dose controls instruction intensity only. Each of five blocks includes fixed 1, 3, 5, adaptive and a fresh plain pool. Use the first four manifest entries in order (schedule, clsx, inih, Mercenary), chosen before generation to limit spend. This halves project coverage. Keep the published problems, commits, tool policy and 120-second call deadlines. Use a 420-second loop budget. Stop dispatching at over 40 million reported tokens or over 10% failed attempts within any test and arm after at least ten finished attempts. Preserve failures without automatic retries.

## Matching

Shuffle project and arm order within blocks with seed 125. Interleave independent plain drafts in the same blocks. Start with three coding drafts or five creativity drafts, one fewer than even a single round with no survivors costs. Complete pools after observing all four dose arms in the test. N is the median number of calls across completed loop runs for that test, rounded half up. Plain-xN here counts **all N calls**, including one final merge after N−1 independent drafts. Published coding plain-x5 counted drafts alone. The published plain, plain-x5 and trip results serve only as historical references.

This matches the pooled median only. Dose 5 reaches the ceiling after one round. Novel keepers and empty survivor sets can also end work early. The design measures the combined effect of intensity and stopping rules. Later plain merges could be affected by time drift. Count input plus output once, including cached input and reasoning. Report missing usage separately.

## Tasks

Coding runs the unmodified loop. Plain uses the original problem, plain and merge instructions with current loop safety rules. Both see top-level names. Only the Sitter and final plain selection can inspect the pin read-only. Take the first three ranked cards, appending graveyard entries in runner order only when needed to reach three. Track all verdicts, including killed fillers.

Use the published rubric and randomized sides (seed 1375). Compare each dose against fresh matched plain in its block. Reverse three cross-arm pairs per project. Present matched plain blocks 1 and 2 in both orders per project. Omit incomplete pairs. Send only judge/queue to the separate judge. Preserve every title and pitch, including stylistic cues. Judge novelty, usefulness, feasibility and preference stay pending. Compute mean within-triple pairwise Jaccard distance with the published analyzer. This measures wording, not semantic diversity. Count the Sitter's reported boundary violations per run. No independent ground truth for these flags is implied.

AUT and DAT reuse the sheets, validation and scoring from 27eaa8a. Calls are tool-free. A task sheet stands in for repo evidence. Adapt the two pitches per operator to two full answer sheets. Keep the loop's real brief, steering, dose paths, stopping, checks, criticism and selection. The last call integrates the winner into one final sheet. The adapter wraps sheets into pitch and integration fields solely for schema compatibility. Raw calls preserve the actual answers. This differs from the published single-round adaptation.

Send only AUT object and use pairs to OCSAI2. Compare median originality against matched plain with the maximum minus minimum of five original calibration scores (hash-checked against 27eaa8a). A gap inside this floor is inconclusive as evidence of improvement. Fewer than five ratings per arm leaves a comparison inconclusive. Run the pinned DAT scorer separately on a large worker. No NoveltyBench or coding implementations.

## Replay

Use a clean checkout without dose results or judge files, Python 3.12, jsonschema 4.18+, authenticated Codex CLI 0.177.1 and Git with the coding eval prerequisites. Set TRIP_CACHE to an absolute disk cache outside the checkout. The harness loads the measured loop from Git at `e402e3c` and the coding helpers also need `c691fe6`. From evals/dose run the following with the environment activated.

```sh
python -m unittest
python generate.py
python stage.py
python score.py aut
python summarize.py
```

On the separate worker install scipy==1.15.3 and run `python score.py dat` followed by `python summarize.py`. Scores bind to raw files via SHA-256. Use the summary only after checking completion counts. Generation replays saved calls from paused loops offline. A failed run stays failed unless explicitly named with `--replace RUN_ID`. The original then moves intact to results/failures and counts toward reliability and cost.

## Early stop amendment

One of the first four adaptive attempts failed schema validation on a multiline Sitter reason. Pause generation and keep the failure intact. Resume with `python generate.py --replace inih-1-adaptive`. Start applying the 10% stop after ten completed or failed attempts per arm because one failure in a small group otherwise halts the entire study. This change came before any judging.

A second adaptive failure on malformed JSON triggered the stop at two failures in eleven attempts. Keep it and resume with `python generate.py --replace inih-3-adaptive`. Count any further adaptive failures without replacing or stopping for them. The ten-attempt threshold still applies to the other arms. Keep the same token cap.

After two more format or capture failures on inih in dose 1, complete the remaining planned attempts. Stop only for a backend outage or the token cap. Make no further replacements. Show per-project availability and failures for every arm.

## Historical comparison

The coding loop uses two psychonauts to follow the prior coding design. The runner defaults to four, limiting generalization. As an additional comparison, pair the original single-round trip triples from these four pins against the same fresh matched plain runs. Use the same rubric, randomized sides and 15% swaps (seed 2375, 20 primary pairs plus three reversals). Share the plain controls. Stage this supplemental queue separately to keep the initial queue fixed. Historical trip used six calls, so a difference cannot isolate dose or runner version.
