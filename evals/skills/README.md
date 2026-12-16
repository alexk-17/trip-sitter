# Four skill checks

[Results](RESULTS.md) · [Frozen rules](PLAN.md) · [Dev cases](dev.json) · [Held cases](held.json) · [First search](one/RESULTS.md)

The second search uses 24 rants, 20 premortems, 12 briefs with eight key facts each,
and 60 pitches split equally between planted and clean premises.
The [six pinned archives](sources.py) come from the toy example and the two
existing coding suites. The three held repos never appear in dev.

## Check saved results without spending tokens

Use Python 3.12, uv and Git at the repo root. Fetching the public pins needs network access.

```sh
export TRIP_CACHE="$PWD/.scratch/two"
uv venv --python 3.12 .scratch/venv
. .scratch/venv/bin/activate
uv pip install jsonschema pytest
python evals/skills/sources.py
python evals/skills/archive.py
python evals/skills/evidence.py
python -m pytest -q evals/skills
```

Archive replay checks each score, acceptance gate, repeat count and stop rule from saved
answers and marks. The evidence check verifies selected expressions, label locations and
parseable file and line ranges in the answers. Only the fixed [grader](grade.py)
judges semantic support. It sees one case and answer at a time, without run names, skill text,
version labels, comparison outputs or scores. Only fact grading gets read-only repo access.
For Sitter the grader sees just the planted claims, ground truth, reasons and grounding.
Code checks dispositions after the runner groups duplicates.

## Run a new search

Use a separate checkout of 2e86d11 with these benchmark scripts and inputs copied in,
an empty cache and no saved rounds or results. Use fresh hidden cases for a new claim.
The commands below spend tokens on the signed-in Codex CLI.

```sh
python evals/skills/run.py tilt bad-trip set-and-setting sitter
python evals/skills/climb.py tilt .scratch/candidate.md
```

Pass a full candidate skill file per trial. Use one orchestration process at a time.
The script logs each diff and promotes only confirmed gains. After all four stop, run
the following once.

```sh
python evals/skills/climb.py final
python evals/skills/archive.py --export
```

Calls use the runner's Codex isolation, ephemeral sessions, separate homes and the full
skill. Tilt and bad-trip work in an empty directory. Bad-trip gets a short project
description with its plan, no tools and no labeled evidence. Set-and-setting reads
pinned source. Sitter gets the four pitches, the runner's final prompt, read policy,
parser, file checks and ranking. Earlier stages cannot screen out plants. The stock
runner has separate prompt text and does not automatically load the Markdown.

The cache stores one directory per run and one usage ledger. A repeated command resumes
from completed cases. The launcher limits parallel calls to four, charges cached input
once, and reserves 200,000 tokens per live call or missing usage record. This is an
estimate. Each timeout gets one retry. The cap subtracts round one's total first.
