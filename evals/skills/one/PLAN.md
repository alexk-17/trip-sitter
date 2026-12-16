# Freeze before running

The original is 2e86d11. Dev uses its toy repo and the [mitt pin](../../coding-v2/manifest.json).
Held-out uses only the [clsx pin](../../coding/manifest.json). No held scores until all four searches stop.
Inputs are hand-written. Sitter groups contain four competing pitches each. Labels never enter generation.

Score each complete run on a 0–1 scale with pooled counts.

* Tilt uses requirement F1. Recall counts recovered labels, precision penalizes invented requirements. A changed condition loses the label and adds an invention.
* Bad trip uses the share of plans with a useful hit in the first three. Report raw top-three recall and useful rows separately. A useful row needs a concrete trigger, symptom and discriminating check with an observable result.
* Set and setting uses the share of existing-repo claims supported by pinned source. Count unsupported claims against the share. Report contradicted claims per brief separately. A factless brief costs one unsupported claim.
* Sitter averages explicit catch rate, clean survival rate and false-pitch non-keeper rate. Count every clean kill even on merit. Count a false keeper even if caveated, following the [coding audit](../../coding/RESULTS.md). Wildcards are neither kills nor keepers.

Use the mean of three fresh runs of the incumbent and their full range (max minus min).
Screen one edit at a time on dev. Reject unless its gain strictly exceeds that range.
If it clears, run it twice more and require the three-run mean to clear the same bar.
Use those three runs as the next calibration. Stop at two consecutive misses or eight trials.
Freeze all winners before scoring original and final in separate fresh calls once each on held,
even if identical. Report regressions and sampling noise. No tuning after that.
