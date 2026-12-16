# Full trip trials

Run from the project root in a Python 3.11+ environment with jsonschema and the [shared harness prerequisites](../climb/README.md). Keep the virtual environment and cache in the worktree. The driver uses the eight public coding-v2 dev problems, two blocks each. Only the candidate and its matched plain arm draw on this experiment's Codex allowance. Use one generation command at a time.

```sh
python -B evals/pool-climb/yield_analysis.py
python -B evals/pool-climb/trial.py pains
python -B evals/pool-climb/match.py pains --generate-plain
python -B evals/pool-climb/match.py pains
```

The `fill` variant prioritizes a third grounded keeper over a wildcard. Plain-x46 judging was interrupted. Its archived partial votes are for offline verification only. Each change starts from the original runner. The original Sitter still reads the repo, checks each pitch and boundary, consults the critic, ranks the survivors and writes up the keepers. Each full trip has 450 seconds including integration. The default 120-second call timeout gets one retry within the remaining trip budget. Each retry is marked with attempt 2. Expiration of the overall deadline ends the trip. Plain uses the shared harness's number of independent proposals and a repo-aware merge with the same call retry policy.

The driver records a row for every attempted slot. A failed run or a list with fewer than three keepers loses automatically. The budget check counts recorded input including cache hits plus output and reserves 300,000 tokens per missing record and in-flight call. The generation ceiling of 34.5M leaves 0.5M of the 35M allowance outside this driver.

Each pair receives two independent blind Sonnet votes in opposite orders. The first two plain blocks on a problem are the control pair. Plain comparisons and champion comparisons run in separate queues, each split across four judge processes. Rerun the scoring command to resume after an interrupted judge call. No sealed problems are used.

For a head-to-head comparison, run `python -B evals/pool-climb/match.py pains --champion-file evals/climb/champion.json` and repeat for `fill`. The frozen champion's SHA-256 is `c65549bfadb77cc503ab30e16345af1599ef258f0d86d97fcfdb085781d29c1a`. Its original calls stay in the arm summary and are excluded from the generation charge. Both comparisons reuse the exact same candidate outputs. A missing calibration leaves acceptance unset.

Run `python -B evals/pool-climb/check.py` to verify the published data from the saved outputs and votes without accessing a model.
