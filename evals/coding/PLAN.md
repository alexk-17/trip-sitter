# Claim to test

"On open design problems in real repos, judges prefer trip's ideas over a plain prompt's at the same model and call budget, its top ideas build about as often, and the Sitter catches most made-up claims about the repo."

Overlapping 95% Elo intervals mean no measurable difference here. Report a loss if the plain comparator wins with separated intervals, trip builds less often, or most false claims leak. Zero false claims leaves detection untested. Report losses plainly.

**Noise floor.** Measure judge self-agreement on plain vs plain from different runs, with sides swapped in fresh calls. If it can't reliably tell plain from plain, don't trust finer distinctions. Require a majority of decisive controls to repeat the same winner. A consistent tie shows no discrimination. Also report first-position preference and reversals on cross-arm swaps.

## Design fixed before generation

The single-round runner, schema, backend and microdose instructions are pinned to `c691fe641a71749d9109e237b14a8f1b01dfbe88`. Replay requires that Git object.

Eight pinned projects, five shuffled blocks per project, one fresh run per arm per block. Two explorers (four proposals) make trip six calls including brief, critic, Sitter and integration. Compare plain (one), microdose (one), plain-x2 (two independent plus one merge) and an extra plain-x5 (five independent plus one merge) for the six-call comparison. No padding. Equal calls need not mean equal tokens. Use identical Codex model and reasoning effort. Give all arms the problem and top-level names, allow read-only repo inspection on final selection, and keep pool generation tool-free. Trip uses the runner as shipped. Use its first three ranked pitches including the wildcard when needed. Flag any killed filler. Never treat a wildcard or filler as a keeper.

Compare ranked triples of title and pitch, stripped of provenance. Randomize sides. Within each block compare trip to each alternative and plain to the matched budget alternative. Reverse a sample in separate sessions. Include one adjacent-run plain pair per block, both ways. Only first presentations of cross-arm pairs enter Bradley–Terry. Count ties as half and use half a win per side per observed matchup for finite estimates. Center at 1500 on the Elo scale. Resample entire projects with replacement 2000 times for percentile intervals. This measures one judge model's preferences on eight tasks.

Build the first block's first pick for plain and trip on the first three manifest entries. Use fresh scratch copies, equal time limits, a nonempty implementation diff and the same project checks as on the untouched pin. Record timeouts and failures. Passing tests alone cannot prove feature completeness. Three pairs give descriptive rates only.

Count atomic assertions about existing repo behavior or structure, including necessary implied premises, per pitch. Exclude proposals, hypothetical risks and user preferences. Establish truth without Sitter output and cite relative file and line. Check 20 manually. Map the Sitter's free-text evidence to verified, contradicted or unverified for each claim. Silence is unverified. Count explicit contradictions of false claims as caught, separately report unsupported false premises killed, and count any false premise in a keeper as leaked even if caveated. Count true claims wrongly killed only if rejection rests on denying that fact. Report pooled counts and per-run median and range, including zero-claim runs.

## Amendment before any judging

The local Claude CLI failed authentication in a connectivity probe. Prepare a blinded queue for a separate Claude judge. Cap the queue at 200 presentations. Use all 160 within-block trip comparisons, one plain control per project (blocks 1 and 2) in both orders, and 24 randomly chosen reversed cross-arm pairs (three per project). Drop the extra baseline matchup. Keep the original scoring and interval rules. Freeze pair identifiers and orders with a seed independent of the ideas. The key is for analysis only. Only queue contents go to the judge. Record the actual judge setup and any departures in RESULTS.md.

## Running the experiment

Use Python 3.11+, jsonschema 4.18+, authenticated Codex, Git, Linux with bubblewrap, GCC, Bash, Python 3, Ruby and Node 22. Set TRIP_CACHE to a dedicated disk cache outside the checkout. Run these commands from this directory in a fresh copy without published results or judge files. Generation skips saved successes. Use the same command again to fill failed slots. A failed attempt is never overwritten.

```sh
python bench.py
python build.py
python pairs.py
```

The harness runs the Python pipeline, reuses the isolated backend's command, environment and reply parser, and captures turn usage before parsing. Each generation gets a fresh home. Only implementation calls get write access to the scratch workspace. The runner limits each call to 120 seconds within a 420-second trip. Standalone prompts have 120 seconds each. Implementation gets 300 seconds plus a separate 110-second test cap. At most four clients share slots. A call means one CLI invocation, including its internal tool turns. The counts include cached input, never add cached or reasoning subtotals twice.

The implementation check runs schedule's unittest suite, the assertions in clsx test/index.js with a Node assertion adapter, or inih's unittest.sh with byte comparison against the original baselines. Other pins get smoke checks only. Those cover the algorithms sorting suite, one uthash fixture, Mercenary initialization and syntax checks for p-limit and slugify. See build.py for exact commands.

Give the judge only the files in judge/queue. Return one JSON per pair to judge/verdicts with matching filename, winner (X, Y or tie), scores and reason. Keep the key hidden until judging finishes. The design is a star centered on trip. Each opponent's uncentered rating is 400 times the base-10 log of its smoothed win/loss odds against trip. Subtract the five-arm mean and add 1500.

For every pitch, read the existing-code premises against the pinned files, independent of the Sitter's reasons. Record atomic claims with file:line excerpts in results/claims, one record per occurrence within a pitch, and list any pitch IDs with no claims. Compare those facts to that same card's grounding. A verified label requires affirmative support for the premise. Mention of an unrelated fact in the same file does not count. Keep incomplete trips without decisions separate in results/partial_claims. These are manual judgments. validate.py checks the citations, coverage and diffs. It cannot establish textual entailment.

```sh
python -m unittest
python validate.py
python analyze.py
```
