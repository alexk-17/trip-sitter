# Runner hardening: does a default run finish?

Short answer: yes, on every run below, at the defaults. Each row is one run (n=1), so read "finished" as "finished once", not "always". Target: a fresh clone of python-tabulate (MIT), with its own `.venv` holding pytest. Problem: `what feature would make this table library weirdly delightful?`

Runs started from a clean environment (`env -i` with PATH, HOME, TMPDIR and the proxy variables), the same way as `evals/claude-path`. No `--budget-seconds`, `--test-cmd`, `--dose`, `--psychonauts` or `--max-rounds`. The Claude rows pass `--backend claude`, because Codex is also installed here and is the default then. The Codex row passes no `--backend`.

## Final head

| Run | Wall time | Calls | Retries | Rounds | Result |
|---|---|---|---|---|---|
| Claude, default loop (600 s) #1 | 309 s | 20 | 1 | 3 | complete, ranked keepers, integration experiment |
| Claude, default loop #2 | 308 s | 19 | 0 | 3 | complete |
| Claude, default loop #3 | 329 s | 19 | 0 | 3 | complete |
| Claude, `--variants 2` (840 s) | 461 s | 26 | 1 | 3 | complete, variant 2 won (366 tests passed), variant 1 failed its own new test |
| Codex, default loop (450 s) | 220 s | 14 | 0 | 2 | complete, stopped at a novel keeper |

Raw output per run is in the folder named for it: `calls.jsonl` (seconds per call), `stdout.txt`, `trip-report.json`, `trip-report.md`, and for the swarm run each variant's `patch.diff` and `test.log`. Paths in the saved outputs are repo-relative.

The retries: Claude #1 retried one psychonaut call. In the swarm run one Sitter call was retried.

In the swarm run the tests ran for real: the runner used the target repo's own `.venv`, so pytest was found and variant 1's failure is a genuine failing test (`test_proofstitch_caret`), not "No module named pytest". The report says "Tests failed" for that one only.

## What set the defaults

Measured on the same target before the defaults changed, with a 900 s or 1500 s budget so nothing was cut off. Wall times for a default four-psychonaut, three-round loop:

| Backend | Loop runs (s) | Largest | Default |
|---|---|---|---|
| Claude | 152 (1 round), 264, 294, 285, 353 (3 rounds) | 353 | 600 |
| Codex | 138, 143 (1 round), 265 (3 rounds) | 265 | 450 |

Swarm added about 90 s on top of the loop (proposals, builds, tests, comparison: 89 s with 4 variants on Claude, 65 s with 2, 87 s with 2 on Codex). The extra with `--variants` is 240 s. The old flat 300 s ran out on Claude in `evals/claude-path`.

Defaults are about 1.7x the largest loop seen. A three-round loop with more calls retried, or a slower day, can still exceed them; `--budget-seconds` overrides.

## What failed on the way

- `earlier-rank-failure/`: a default Claude run at an earlier head finished its loop in 397 s, inside the budget, then ended with `trip: expected up to three ranked keepers and an optional wildcard`. The Sitter's reply parsed but could not be ranked, and a rule failure had no retry. That led to the corrective retry for check and Sitter rule failures. The raw model reply was not kept, so the exact ordering mistake is unknown.
- A Codex swarm run (`--variants 4`) failed at the proposal stage: the model put a line break inside `plain_summary` and the one-line schema rejected it, twice. Object replies are now flattened like list rows. That run is not saved and was not re-run on Codex at the final head.
- The first Codex run in this environment failed with `invalid peer certificate: UnknownIssuer`: `SSL_CERT_FILE` was not passed through my wrapper. It is unrelated to the runner and not counted.

## Still flaky or unproven

- Single runs. Two of the four Claude runs at the final head needed one retry. I did not save the replies that triggered them, so I cannot say which rule, if any, the id or rank repair caught; both repairs are covered by tests only.
- The Sitter's ranking is the weakest model output: one failure in nine default Claude loops (the earlier-head run above). The final-head Sitter retry in the swarm run completed.
- Codex swarm (`--variants`) has no passing run at the final head.
- Bedrock and Vertex variables are passed through and tested, but I could not try those setups.
- Swarm tests need `bwrap`, which does not work inside the Bash sandbox used for development; these runs used an unsandboxed shell.
