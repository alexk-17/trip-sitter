Archived run. Use revision 6c465b6 for the scripts and original directory layout.

# Four skill checks

See [results](RESULTS.md), [frozen rules](PLAN.md), [dev](dev.json) and [held](held.json).
The original skills come from the Git revision in `sources.py`.
The search never reads held results. A fresh search needs fresh held examples now that these are public.

## Check the saved run

From the repository root with Python 3.12, Git, uv and network access for the two public pins:

```sh
export TRIP_CACHE="$PWD/.scratch/cache"
uv venv --python 3.12 .scratch/venv
. .scratch/venv/bin/activate
uv pip install jsonschema pytest
python evals/skills/sources.py
python evals/skills/archive.py
python evals/skills/evidence.py
python -m pytest -q evals/skills
```

Archive verification recomputes every score from saved decisions and blind marks without a model call.
The evidence check tests selected source expressions, label locations and explicit file:line
ranges in the briefs. It cannot establish semantic entailment. The fixed grader
handles that, requirement alignment, failure equivalence, usefulness and explicit contradiction.
It sees one answer at a time, never the skill text, arm, trial number, other answers or scores.
Only fact grading gets read-only source access. The Sitter grader gets only evidence and reasons
for planted pitches. Code scores final dispositions after the runner groups duplicates.
Controls exercise all four paths.

## Collect new measurements

Use a separate checkout at the original revision with the benchmark scripts and sets copied in,
without saved results or rounds. Use a fresh cache and a signed-in Codex CLI.
The following commands spend tokens.

```sh
python evals/skills/controls.py
python evals/skills/run.py tilt bad-trip set-and-setting sitter
python evals/skills/climb.py tilt .scratch/candidate.md
```

Pass the complete candidate skill file for each trial. The script records its diff from the incumbent,
updates the skill only on acceptance, and refuses further trials after the stop rule. Submit
one trial at a time per skill. When all four stop, run the following once.

```sh
python evals/skills/climb.py final
python evals/skills/archive.py --export
```

The cache stores one directory per run and one usage ledger. Repeating the same invocation
resumes from completed cases. Account for all input tokens including cached input, plus output
including reasoning. The launcher reserves 200,000 tokens per outstanding call within a process.
This is a scheduling estimate, not an API limit. Use a single process near the ceiling.

Each skill is supplied in full to an ephemeral Codex session with the runner's environment,
permissions and tool restrictions. Tilt and bad-trip see the task text and project name in an
empty directory. Set-and-setting reads a pinned archive. Sitter gets a standalone pile with
the runner's final prompt, read policy, parser, validation and ranking. No earlier screening
or critic gets to remove a plant. The stock runner has its own prompts and does not load
these Markdown files automatically. The experiment measures the combined Sitter instructions.
