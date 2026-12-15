# Trip report

what should Trip Sitter do next?

## Set & setting

Identify the next actionable priority for Trip Sitter.

Only README.md and swarm are known. Their contents, project status and intended direction are unknown. Treat any proposed priority as provisional.

**Success** — One concrete next step is named, its assumptions are explicit, and completion has an observable test.

## Keepers

### 1. The First Loan · cross-domain analogy

Assume swarm is something a newcomer can run. Draft a museum loan card in README.md for one swarm task. Exhibit the exact command beside its expected output. Pass when a newcomer reproduces the result using only the card.

**Add a README quickstart for the toy repo. Pass when a newcomer with a configured backend produces a complete report.**

Novelty 2 · Usefulness 5 · Feasibility 5

`swarm/trip/cli.py` — The CLI accepts a problem and --repo, then writes Markdown and JSON reports. Newcomer reproducibility is unverified.

**Bad trip** — Swarm may have no runnable entry point.

**Cheap check** — Look for one documented invocation or executable before drafting the card.

### 2. The Mandatory Wrong Turn · inversion

I'd spend 59 seconds teaching you the wrong first step. Steal the mistake. Assuming README.md is the front door, give one newcomer a minute with it. Pass when they can name one action and predict what success looks like. If they stumble, rewrite the opening and retest.

**Give a newcomer one minute to find the first action, then require them to execute it and verify their prediction.**

Novelty 3 · Usefulness 4 · Feasibility 5

`README.md` — The README describes the purpose but gives no setup or invocation. Newcomer confusion is unverified.

**Bad trip** — A newcomer can recite a broken first step and still pass.

**Cheap check** — Have them try the step and compare the result with their prediction.

### 3. Preserve the Bruise · cross-domain analogy

Assume swarm accepts input and can fail safely. Make its first harmless failure the exhibit. Borrow a conservator’s condition map and mark the exact spot in the output where things go wrong. Pass when a second run with the same input reveals the same bruise.

**Document a deliberate timeout and verify its partial report against a successful control run.**

Novelty 4 · Usefulness 3 · Feasibility 5

`swarm/tests/test_trip.py` — A test expects a tiny time budget to produce exit code 1 and partial report files. Actual execution is unverified.

**Bad trip** — A missing prerequisite produces the same error for every input.

**Cheap check** — Try a known-good input and see if the same error appears.

## Wildcard

### The Vanishing Setup · constraint removal

If swarm can run a sample task, build a one-command demo. Hide setup inside a disposable workspace that supplies its own defaults. The trick passes when a fresh checkout produces a visible result with zero prompts.

**Try a disposable demo with a fixture backend and prove it works from a clean checkout without prompts.**

Novelty 3 · Usefulness 5 · Feasibility 2

`swarm/trip/backends.py` — Both backend commands invoke external CLIs. A self-contained fixture backend and zero-prompt setup are unverified.

**Bad trip** — The disposable workspace silently relies on tools installed on the host.

**Cheap check** — Try the sample in a clean environment with only declared prerequisites.

## Graveyard

### The Swarm Eats the README · inversion

I'd have a swarm chew through every sentence until one commandment survives. Prototype that as a paper game. Assume swarm contains clues to the project's purpose. Have two readers independently cross out everything but one next action across both sources. Pass if they pick the same action and name the same visible result.

**Reader agreement cannot establish which unmet goal deserves priority.**

Novelty 3 · Usefulness 2 · Feasibility 5

`README.md` — The README states a broad creative purpose. A roadmap or ranked unmet need is unverified.

**Bad trip** — Both readers pick the same prominent example and mistake it for a project priority.

**Cheap check** — Ask each to cite evidence that the action addresses an unmet goal.

### Saw the Swarm in Half · constraint removal

If swarm coordinates multiple workers, build a demo that kills one mid-task. Make manual rescue disappear by letting another worker claim the abandoned job when its lease expires. The trick passes when the audience sees two workers fall to one and exactly one result appear.

**Lease recovery solves a distributed job problem the current pipeline does not establish.**

Novelty 4 · Usefulness 2 · Feasibility 1

`swarm/trip/pipeline.py` — Explorers run as asyncio tasks with cancellation. Durable jobs, leases and committed external writes are unverified.

**Bad trip** — A worker dies after committing a change. Its replacement repeats the change, yet only one result appears.

**Cheap check** — Simulate a crash between commit and acknowledgment. Count writes to a fake destination.

### Shuffle Check · recombination

Mix reading a README with flipping a coin. Assuming swarm contains runnable tasks, build a button that picks one and shows how to start it. Done when one click produces a command that runs.

**A random launcher adds friction before a reliable first command exists in the README.**

Novelty 2 · Usefulness 2 · Feasibility 3

`swarm/trip/cli.py` — The CLI accepts a problem or brief. A catalog of independently runnable tasks is unverified.

**Bad trip** — One lucky click hides tasks with missing or stale commands.

**Cheap check** — List the candidate tasks and verify each has a usable start command.

### Karaoke for Ghosts · recombination

Mix crossing off a chore with recording a voicemail. Assuming swarm tracks completed tasks, prototype a playable chorus of their last words. Done when three finished tasks sing back their outcomes in sequence.

**Audio playback depends on a completed-task history the report format does not establish.**

Novelty 5 · Usefulness 1 · Feasibility 2

`swarm/trip/report.schema.json` — The schema describes trip status, ideas and integration. Three completed task records with playable outcomes are unverified.

**Bad trip** — Completed tasks may store a status flag without any outcome to play back.

**Cheap check** — Inspect three completed records for distinct, readable outcomes.

## Integration

**Try to disprove The First Loan**

Assume a configured backend. Give one newcomer only the README quickstart. Fail if they cannot generate both Markdown and JSON reports within 10 minutes without help.

**First step** — Verify one CLI invocation against the toy repo. Commit a README quickstart with the exact command, prerequisites and expected report files. Stop if no runnable entry point exists.
