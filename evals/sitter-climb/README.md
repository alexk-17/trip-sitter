# Sitter replay

Replay just the last ranking and write-up on saved pitches. This skips the generation loop and integration. The selection itself makes a real read-only Codex call against a clean checkout. The first use fetches each pinned repository from the [coding manifest](../coding-v2/manifest.json). Use a full clone with the historical coding harness revisions available.

Run from the project root with Codex signed in.

```sh
export TRIP_CACHE="$PWD/.scratch/cache"
uv venv .scratch/venv
uv pip install --python .scratch/venv/bin/python jsonschema
. .scratch/venv/bin/activate
python -B -m unittest discover -s evals/sitter-climb
python -B evals/sitter-climb/replay.py dev --pool log.c-1-trip
python -B evals/sitter-climb/replay.py dev --seconds 300
python -B evals/sitter-climb/fidelity.py
```

Each file under `runs/<prompt>/<split>` records calls, selected IDs, the judged `ideas` array of title and pitch pairs, and decisions for all survivors. Short lists stay short. Repeating the command reuses successful runs and appends attempts for failed calls. To replicate a completed experiment, use a fresh results directory by moving the existing runs aside first. Use `--seconds` to change the per-call timeout for offline evaluation only. Use `--prompt FILE` to supply just the Sitter stage text, with a unique filename stem per variant. Shared rules, repo checks, retries and schema validation stay in the production pipeline.

The split is frozen in [split.json](split.json). Recompute it with `python evals/sitter-climb/split.py`. Seed 375 shuffles sorted replacement candidates within repo, preferring integration timeouts where selections were recorded. It then chooses uniformly among repo pairs with eight pools. No previous decisions, final order, wildcard status, graveyard labels or integration plans enter the prompt. Round checks and critic feedback remain attached to the original pitch IDs. Only pitches passing the original eligibility check reach the Sitter.

## Trials

Make one change against the current champion, then replay it and compare using the [shared harness](../climb/README.md). For example, run the first trial with

```sh
python -B evals/sitter-climb/candidates.py distinct
python -B evals/sitter-climb/replay.py dev --prompt evals/sitter-climb/prompts/distinct.txt --seconds 300
python -B evals/sitter-climb/compare.py dev distinct
```

Use `--base FILE` for a later change against a winning prompt and `--champion NAME` for its replay directory. Retain all attempts. Retry a timed-out replay once on the same pool. Never pad or reroll a short list. One run at a time keeps the four Codex slots and cumulative budget shared. The ledger charges all replay calls and generated plain runs, reserves 300,000 for each missing usage record and keeps 1M of the 30M limit outside the generation budget.

The comparison adapter uses the shared harness's sizing, generation, pair construction, blind Sonnet judge, scoring and acceptance rule. It supplies per-repo block numbers in split order because pool counts vary. The plain budget matches the median cost of **selection and write-up** alone. Saved pitch generation and critic calls cost nothing to replay. The comparison says nothing about a full trip at the same cost. Both orders of a pair run on the same one of four independent judge queues. The first two plain blocks per repo serve as controls. Raw scores without a calibrated hurdle cannot accept a challenger. Run the comparison again after calibration to apply the rule using cached votes.

## Checking the published results

Run `python -B evals/sitter-climb/verify.py` without model calls to check both trials and the single held-out comparison. It checks prompt hashes, pitch IDs, keeper order, judged titles and pitches, matching, pair assignments and both orders of the saved Sonnet votes. It recomputes scores and intervals with the shared harness.

The held-out comparison used two fresh calls per pool, one from the original prompt and one from the identical [final prompt](prompts/final.txt). The original arm ran first. No held-out result informed a change. To reproduce on a new sample of model responses, start with fresh output directories, then run

```sh
python -B evals/sitter-climb/replay.py held_out --seconds 300
python -B evals/sitter-climb/replay.py held_out --seconds 300 --prompt evals/sitter-climb/prompts/final.txt
python -B evals/sitter-climb/compare.py held_out final
```
