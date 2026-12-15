# Coding ideas on eight held-out repositories

## Claim and decision rule

On these problems a blinded judge prefers the grounded loop's ranked three proposals to plain prompting at the same model and pilot-matched call budget. Compare **trip vs plain-xN** first. Report a win only if trip's 95% Elo interval lies entirely above plain-xN's, a loss for the reverse and no measurable difference on overlap. Apply the same rule separately to trip vs trip-old for improvement, trip vs plain and microdose, and trip-old vs plain for replication. Report direct wins, losses and ties even on a sweep. Other contrasts are descriptive. A sweep can give zero-width bootstrap intervals without implying certainty.

Use only initial cross-arm presentations. Fit one Bradley–Terry model over the five observed matchups, counting ties as half a win and adding half a win per side **per observed matchup**. The old star formula alone would omit trip-old vs plain. Center at 1500 with 400 points per factor of ten in odds. Resample eight whole projects with replacement 2,000 times (seed 725), taking sorted estimates 50 and 1950 for each arm. Only score a complete schedule. Report missing slots and any selection risk from replacements.

**Noise floor.** For plain vs plain on blocks 1 and 2, require a majority of controls decisive on first presentation to repeat the same winner after swapping sides. A subsequent tie fails to repeat a win. No decisive controls leaves discrimination untested. If this check fails or is untested, withhold preference claims. Count repeated ties, one-sided ties, reversals and X preference on controls and cross-arm presentations separately. Only the queue goes to the independent judge. Request fresh calls on swaps and record actual judge and isolation at scoring. Style can still reveal provenance.

## Frozen design

[Eight pins and prompts](manifest.json) precede generation. Append “Propose small, concrete features. No new dependencies.” to each problem prefixed with its name and language as in the published harness. Each project gets five blocks. Shuffle the five arms within each block (seed 125), traversing blocks then manifest order. Use fresh isolated Codex gpt-6.3-astra high calls throughout, at most four concurrent clients. A call counts one invocation including tool turns. All final selectors may read the pin. Pool generation is tool-free.

- **plain** and **microdose** use the published single-call prompts and pinned skill.
- **trip-old** uses the published harness and c691fe641a71749d9109e237b14a8f1b01dfbe88. Two explorers, 420 seconds, six calls. Take the first three raw pitches, including any wildcard or killed filler. Count both separately.
- **trip** uses 81ef2c8f4f960ce4934455905b1cc861f49feb18 with four psychonauts, adaptive intensity, up to three rounds, 300 seconds overall and 120 seconds per call. Keep the shipped malformed-response retry and count it. Take only ranked keeper plain_title and plain_summary as title and pitch. Fewer than three is a failed triple. Never pad.
- **plain-xN** uses N independent plain pools of three and one repo-aware merge, with published prompts and time limits. Before the main blocks, run two extra default trips on the first two pins, excluded from scoring. Freeze N as the median actual call count of two completed pilots rounded to nearest integer (half up), minus one. Publish counts and N before main generation. Report actual matching and token differences afterward.

Save failures and partial output separately. No automatic replacement of failed runs. Log any explicitly authorized rerun, retain all attempts in costs and use only the first valid triple per slot. If the pilot cannot be completed or projected generation exceeds about 45M tokens, pause for a decision. Count input including cached plus output, with missing usage flagged. Show pilot separately. Estimates exclude judging. No implementation trials or build-rate inference in this preference rerun.

## Queue and diagnostics

Use the published rubric and JSON layout. For each block compare trip to each of the other four arms and trip-old to plain. Randomize sides and opaque identifiers independently of outputs (seed 375). Reverse 30 of 200 cross-arm pairs, spread three or four per project. Add eight plain controls in both orders. Total 246 presentations. Withhold the key, pilot, reports and costs.

Average the three pairwise Jaccard distances between sets of lowercase ASCII alphanumeric words in each title plus pitch, then average by arm. Keep Sitter evidence and decisions for every available pitch. Summarize grounding flags, crossings, unsupported citations and keeper counts separately from truth. Spot-check existing-code premises in the first ranked original pitch of block one for each runner and project against pinned source, with file and line evidence. As in the published audit, silence is unverified, explicit contradictions of false premises count as caught and false premises in keepers count as leaked even if caveated. This small selected sample cannot estimate overall detection. No verdicts are generated here.

## Budget and failure policy before pilots

Count both pilots toward a hard 45M generation ceiling. Stop on a backend outage or when an arm's non-transient failure rate exceeds 10% after at least ten initial attempts. Allow one recorded replacement per slot only for timeouts, backend 5xx or missing usage. Format, schema and short-list failures remain missing. Stage all available pairs and list exclusions. With permanent holes, a complete schedule for scoring means verdicts for every staged pair. Exclude both presentations of any unavailable swap and report denominators. Results are conditional on successful output. Withhold conclusions if the graph is disconnected in any project.

## Replay

Use a clean checkout with both Git objects, Python 3.11 and jsonschema 4.18+, authenticated Codex, Git and the published Linux sandbox prerequisites. Use a dedicated disk directory outside the repository for TRIP_CACHE. Run from evals/coding-v2 without existing results or judge files. Preserve the sibling coding directory. Its pinned backend, old generator, prompts, rubric and metrics are imported directly. The harness uses the same Codex command, environment and reply parser with usage capture and timeout cleanup. Generation reserves 300k tokens per in-flight call near the cap. Timeout usage can be missing, so recorded totals are lower bounds in that case.

1. Run `python experiment.py pilot`. Check the projection and freeze sizing.json before main.
2. Run `python experiment.py main` once. Restarting skips saved successes, product failures and slots with an exhausted transient replacement. Inspect failures before any restart.
3. Run `python stage.py`, `python verify.py` and `python -m unittest`. The verifier checks pins, reports, attempts, blinded payloads and key, and writes results/costs.json. Tests use only synthetic verdicts in memory.
4. Send only judge/queue to the judge. After a separate judge returns matching judge/verdicts files in the published format, run `python score.py`. Its direct counts and decisions read from the first arm's perspective.

The first pilot used almost the full 300 seconds. Before main, reserve all four client slots for each default loop to keep other arms' queueing out of its deadline. Drain earlier jobs before each loop. Run up to four other jobs together between loops in the same shuffled order.
