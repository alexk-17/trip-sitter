# Sealed evaluation archive

The [24 problems](heldout.json) are now public. The file matches the [original SHA-256](../HELDOUT.sha256). R01 through R08 in the [results](../SEALED_RESULTS.md) follow repository order in the manifest. The number after the dot selects one of that repository’s three problems, starting at 1.

## What was saved

- [Runs](runs/) contains 72 skill and runner slots, 48 matched plain slots, four plain controls and one interrupted trip-matched plain slot. Each file records the calls, selected triple or failure, and any replaced attempt under `first`. The harness discarded intermediate drafts and rejected output.
- [Sizing](sizing.json) records how the median token costs determined the number of plain proposals. [Switch](switch.json) records the source slots at the concurrency change.
- [Judge key](judge/key.json) maps the two presentation IDs for each comparison to run names. Each value under `orders` gives the side occupied by the left run. The same IDs link the [blind inputs](judge/queue/), [verdicts](judge/verdicts/) and [call costs](judge/calls/). Four of the 76 pairs compare two plain-x3 runs.
- [Aggregate results](microdose.json) include first attempts, final outcomes, diagnostics and usage. [SEALED_RESULTS.json](../SEALED_RESULTS.json) gives the per-problem votes and attempt costs.

## Plain proposal coverage

The [pool cache](pools/) retained only proposals generated ahead of selection. Of 132 proposal calls used for the 52 completed plain runs, **22 replies survive**. Seven came from plain-x2, 15 from plain-x3 and none from the controls. For each saved prefix, item one corresponds to call one in the matching run. The remaining 110 replies were discarded after selection. All 52 selected triples and their call records survive, so the blind comparisons can be reconstructed.

Six additional files ending in `-matched-trip.json` contain 347 unused proposals. No trip-matched plain comparison reached judging. The interrupted jsoup run already includes its 32 cached calls. Count those once when totaling spend.

Run `python -m unittest discover -s evals/climb` from the repository root to verify the manifest, reconstruct both presentation orders, check the publication filter and recompute the scores and token counts offline.
