# Coding rejudge

[PLAN.md](PLAN.md) fixes the decision rule. [RESULTS.md](RESULTS.md) reports the blinded verdicts on the original ideas.

## Judge handoff

Only pass the contents of a single file from `A/queue/` or `B/queue/` to each fresh judge session. Randomly mix the presentations and retain the filename outside the session. Keep this checkout, both keys and prior answers out of reach. Do not run a judge from this directory.

Collect one JSON object per file under `A/verdicts/` or `B/verdicts/`, retaining its filename. Use the published format with winner (`X`, `Y` or `tie`), scores for each side and dimension, and reason. If present, `pair_id` must match the filename without the extension. After all 216 answers are collected, run `python analyze.py` here. The decoder uses only winner and optional pair ID, and rejects missing, extra or mismatched verdict files. The reported wins and losses are trip's.

## Rebuild

Run from this directory with Python 3.11+, jsonschema 4.18+, Git history including the pinned [coding runner](../coding/PLAN.md), and `TRIP_CACHE` set to a dedicated disk cache outside this checkout.

```sh
python -B prepare.py stage
python -B -m unittest test_rejudge
```

Staging uses saved replies offline. The tests use temporary synthetic votes. No command here runs a judge.

Only `python -B prepare.py rewrite` needs an authenticated Codex CLI when replies are missing. It skips saved lists. It uses the coding runner's isolated, tool-free Codex backend with a fresh home and empty working directory. The fixed prompt and original ordered JSON array are the entire request. Each file under `rewrites/` records its prompt SHA-256, raw assistant text, model, effort and turn usage. See [the spot check](CHECKS.md) for fidelity limits.
