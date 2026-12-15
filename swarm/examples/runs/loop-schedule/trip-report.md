# Trip report

schedule (Python). Help maintainers of a long-running in-process scheduler understand why a job didn't fire when expected. Preserve scheduling behavior by default. Propose small, concrete features. No new dependencies.

## Set & setting

Help schedule maintainers explain missed job runs with small, opt-in diagnostics. Consider exposing the last scheduler check, next due time and reason a job was skipped.

Preserve scheduling behavior by default. Add no dependencies. Assume diagnostics belong in schedule, examples in docs and regression tests in test_schedule.py. Verify existing APIs before proposing names.

**Success** — With a controlled clock, tests distinguish a job checked before it was due from a scheduler that stopped checking. Default run times and execution counts stay unchanged.

**Boundaries**

- No files or APIs are explicitly off-limits.
- Keep scope to in-process diagnostics. Leave scheduling and retry policies unchanged.
- Exclude personal details, credentials and absolute paths from diagnostics.
- Keep private data private. Never run proposed code.

## Sitter loop

Rounds used 3 · adaptive dose · stopped at max rounds

**inversion** · 2 → 2 → 2

- Round 1 · hold — Test the verdict changing at the deadline without another scheduler check.
- Round 2 · hold — Derive empty windows on inspection and retain the preceding check count.
- Round 3 · hold — Distinguish an empty interval from one whose evidence expired.

**cross-domain analogy** · 2 → 2 → 2

- Round 1 · hold — Specify how observers inspect a blocked callback and how failures clear its status.
- Round 2 · hold — Bound retention and preserve exact check times across deadline minutes.
- Round 3 · trip more — Show when rapid polling has erased the deadline from view.

**Bad trips caught** · 0

## Keepers

### 1. Expiring Excuses · inversion

Optionally stamp each job’s last check and due time. Let “too early” expire into “no check since deadline” when inspected.

Round 1 · Pitch #1

**Stamp only scheduler checks and reassess at inspection so an early verdict expires even when polling stops.**

Novelty 4 · Usefulness 5 · Feasibility 5

`schedule/__init__.py` — run_pending reads Job.should_run, which compares now against next_run. Scheduler-only stamps and expiry are unverified.

**Bad trip** — Reading should_run can masquerade as a scheduler check and erase evidence of stalled polling.

**Cheap check** — Poll early, advance to deadline, read should_run directly. Verify the scheduler stamp stays unchanged.

### 2. The Missing Tape · inversion

Opt into a bounded poll history. On inspection, count checks on either side of a deadline and mark gaps beyond retained history as unknown.

Round 3 · Pitch #9

**Exact poll history exposes deadline gaps while explicit coverage limits prevent false zero counts.**

Novelty 3 · Usefulness 5 · Feasibility 4

`schedule/__init__.py` — run_pending evaluates each job against next_run. Bounded history and eviction tracking are unverified.

**Bad trip** — A partially evicted interval can yield a deceptively exact check count.

**Cheap check** — Use a two-entry history and make three early polls. Verify the early count is marked incomplete.

### 3. Name the Casualties · inversion

When a job raises, optionally flag every remaining due job as “blocked by earlier failure,” then re-raise unchanged.

Round 1 · Pitch #2 · Initial novelty 4 · Initial usefulness 3

**Flag only unexecuted jobs from the original due batch and propagate the exception unchanged.**

Novelty 4 · Usefulness 4 · Feasibility 4

`schedule/__init__.py` — run_pending sorts eligible jobs before execution and leaves exceptions uncaught. Failure flags are unverified.

**Bad trip** — A slow failing callback can implicate jobs that became due after the batch was selected.

**Cheap check** — Advance the clock inside a failing callback. Verify only remaining jobs from the original due batch get flagged.

## Wildcard

### Out on Loan · cross-domain analogy

Opt in to hang a loan card on the scheduler during each callback, showing when it took control and which jobs have come due while it’s still out.

Round 1 · Pitch #4 · Initial novelty 4 · Initial usefulness 3

**Live callback tracking could reveal blocked work if observers exclude the active job and cleanup survives exceptions.**

Novelty 4 · Usefulness 4 · Feasibility 3

`schedule/__init__.py` — Job.run invokes the callback synchronously before updating next_run. Live tracking and safe observation are unverified.

**Bad trip** — The running job can appear among the jobs it supposedly blocked because its next_run has yet to advance.

**Cheap check** — Inspect from inside a callback after another job becomes due. Verify the active job is excluded from the waiting list.

## Graveyard

### The Condition Report · cross-domain analogy

Opt in to stamp each job’s last check with its due time and verdict, so a stale stamp exposes a scheduler that stopped checking.

Round 1 · Pitch #3 · Initial novelty 2 · Initial usefulness 5

**duplicate of #1**

Novelty 2 · Usefulness 4 · Feasibility 5

`schedule/__init__.py` — Jobs store last_run and next_run. Check timestamps and stored verdicts are unverified.

**Bad trip** — A stored early verdict stays reassuring long after polling stops.

**Cheap check** — Poll early, advance past due without polling, then inspect. Expect an overdue warning alongside the original stamp.

### Ghost Run · inversion

Offer a read-only rehearsal. Advance a fake clock to the deadline without polling and watch “would skip” flip to “would run.”

Round 2 · Pitch #5 · Initial novelty 3 · Initial usefulness 2

**Simulated eligibility cannot distinguish an early poll from no poll at all.**

Novelty 2 · Usefulness 2 · Feasibility 5

`schedule/__init__.py` — Job.should_run checks eligibility, and Job.run can cancel before execution. A rehearsal API is unverified.

**Bad trip** — Rehearsal gives identical answers for a scheduler that checked early and one that never checked.

**Cheap check** — Compare two identical jobs at deadline after polling only one early. Check whether the reports distinguish them.

### Dead Air · inversion

Opt into a poll counter per due window. At the deadline, a fake clock opens an empty window marked “zero checks,” even if the previous one was busy.

Round 2 · Pitch #6 · Initial novelty 3 · Initial usefulness 5

**Window counters lose exact check times and need inspection-time rollover when polling stops.**

Novelty 3 · Usefulness 4 · Feasibility 4

`schedule/__init__.py` — run_pending checks jobs individually. Deadline windows, counters and rollover are unverified.

**Bad trip** — A counter reset triggered by polling carries early checks into an overdue window when polling stops.

**Cheap check** — Poll twice before due, advance to deadline without polling, then inspect. Expect two previous checks and zero current checks.

### The Climate Recorder · cross-domain analogy

Opt in to chart poll counts and callback starts and exits by minute against a job’s deadline. Observers spot an unmatched start live. Count exits in finally, even on failure.

Round 2 · Pitch #8 · Initial novelty 3 · Initial usefulness 4

**Minute buckets obscure which side of a mid-minute deadline a poll landed on.**

Novelty 3 · Usefulness 3 · Feasibility 3

`schedule/__init__.py` — run_pending checks eligibility and Job.run invokes callbacks directly. Bucketed telemetry and exit counters are unverified.

**Bad trip** — Minute buckets hide whether a poll landed before or after a mid-minute deadline.

**Cheap check** — Place a deadline at 12:00:30. Compare single polls at 12:00:29 and 12:00:31 for distinguishable evidence.

### Shred the Evidence · inversion

Arm a one-shot watch that vanishes on the first due check. If it survives past due, subtract its starting poll number from the current one to report “12 early, zero since.”

Round 3 · Pitch #10 · Initial novelty 4 · Initial usefulness 4

**A surviving watch can count unrelated polls after cancellation and loses evidence on the first due check.**

Novelty 4 · Usefulness 3 · Feasibility 3

`schedule/__init__.py` — cancel_job and clear remove jobs from scheduler.jobs. One-shot watches, poll numbers and invalidation are unverified.

**Bad trip** — A canceled job's surviving watch counts unrelated scheduler polls as early checks.

**Cheap check** — Arm a watch, cancel its job, poll twice, then advance past due. Expect an invalidated watch.

### The Acetate Overlay · cross-domain analogy

Opt in to keep the last 16 exact scheduler check times. Lay a job’s deadline over the strip to spot gaps even within a single minute.

Round 3 · Pitch #11

**duplicate of #9**

Novelty 2 · Usefulness 4 · Feasibility 5

`schedule/__init__.py` — Job.should_run compares the current datetime with next_run. A fixed timestamp history is unverified.

**Bad trip** — Sixteen rapid polls can erase all evidence around the deadline while the strip still looks complete.

**Cheap check** — Record a poll before deadline and sixteen afterward. Verify the report marks pre-deadline coverage as unknown.

### The Empty Plinth · cross-domain analogy

Opt in to exhibit the last eight removed jobs by number, with exact removal time, next due time and whether cancellation or a bulk clear took them off display.

Round 3 · Pitch #12

**Removal records explain disappearance but leave early checks indistinguishable from absent polling.**

Novelty 4 · Usefulness 2 · Feasibility 4

`schedule/__init__.py` — cancel_job and clear remove jobs carrying next_run. Numeric identifiers and retained removal records are unverified.

**Bad trip** — Removal records cannot distinguish a job canceled after an early check from one that was never checked.

**Cheap check** — Cancel two identical jobs at the same time after checking only one early. Compare their removal records.

### Live X-Ray · cross-domain analogy

Let an observer thread inspect the scheduler’s live stack for a stalled callback, exposing only its job number. Unwinding on failure clears the image.

Round 2 · Pitch #7

**Unverified premise.**

Novelty 4 · Usefulness 2 · Feasibility 2

`schedule/__init__.py` — Job.run invokes callbacks synchronously. Reliable stack attribution, stall detection and numeric job identifiers are unverified.

## Integration

**Try to disprove Expiring Excuses**

Poll once at 09:59 for a job due at 10:00. Expect 'too early'. Advance to 10:00 without polling, read should_run directly, then inspect. Expect 'no check since deadline', a 09:59 stamp and zero runs. Fail on any mismatch or any change to default run times or counts.

**First step** — Add a controlled-clock regression test in test_schedule.py covering verdict expiry and direct should_run reads. Verify existing APIs before naming the opt-in diagnostic.
