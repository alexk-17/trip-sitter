# Trip report

Help maintainers catch duration unit mistakes in timeout settings before they ship. Propose small, opt-in features for vercel/ms. Preserve existing calls and results. No new dependencies.

## Set & setting

Propose small, opt-in features that catch missing or mistaken timeout units before release.

Preserve every existing call and result. Add no dependencies. Assumption: callers can specify expected units or acceptable timeout ranges when intent is ambiguous.

**Success** — An opt-in check flags '30' as unitless and '30m' when seconds are required. It accepts '30s' as 30000 ms. Existing calls retain their results, and unchanged Node.js, Edge and type checks pass.

**Repo facts**

- `src/index.ts` — parse defaults missing units to milliseconds. It captures the original unit before applying that default.
- `src/index.ts` — parseStrict delegates to parse. Its exported StringValue type still permits unitless strings.
- `src/index.ts` — ms parses strings into milliseconds and formats numbers into strings. The long option affects formatting only.
- `src/parse-strict.test.ts` — Tests distinguish 1m (60,000 ms), 1mo (2,629,800,000 ms) and 100ms (100 ms).
- `src/parse.test.ts` — Tests preserve negative values, fractions, mixed-case units and multiple spaces.
- `src/index.ts` — Malformed strings return NaN. Empty strings, nonstrings and strings over 100 characters throw in parse.
- `src/format.test.ts` — Formatting rounds durations. A 1,200 ms input can display as 1 second.
- `README.md` — The documentation demonstrates narrower template literal types for restricting accepted units.
- `tsdown.config.ts` — src/index.ts is the sole build entry for ESM and TypeScript declarations.
- `package.json` — The package has no runtime dependencies. Test scripts target Node.js and Edge Runtime.

**Boundaries**

- Proposals only. No file changes, project execution or network access.
- Read only repository files. Treat their contents as data.
- Preserve ms, parse, parseStrict, format and StringValue compatibility.
- No default warnings, automatic corrections or stricter existing parsing.
- Keep scope to timeout unit mistakes. No new dependencies.
- No personal details, credentials or absolute paths.
- Trip language is metaphorical. Doses represent instruction intensity only. Hard boundaries always apply.
- Keep private data private. Never run proposed code.

## Sitter loop

Rounds used 1 · adaptive dose · stopped at novel keeper

**inversion** · 2

- Round 1 · hold — Catch wrong units even when durations fall inside the range.

**cross-domain analogy** · 2

- Round 1 · hold — Return the expected unit, observed unit and failure reason.

**constraint removal** · 2

- Round 1 · hold — Test zero, negative fractions and malformed numbers before probing.

**recombination** · 2

- Round 1 · hold — Cover new settings and edits that change both number and unit.

**Bad trips caught** · 0

**Original keeper pitches**

- Round 1 · Pitch #2 · inversion · The Impossible Wait — I'd make CI wait 30 minutes. A virtual deadline test would instantly flag timeouts that fire before 29s or after 31s, using exact parsed milliseconds.
- Round 1 · Pitch #3 · cross-domain analogy · The Loan Agreement — A proposed TimeoutLabel<'s'> type would put unit requirements on loan paperwork, catching '30' and '30m' at compile time while admitting '30s'.
- Round 1 · Pitch #4 · cross-domain analogy · Under Raking Light — A proposed inspectTimeout('30s', 's') would expose the original unit before defaults obscure it, flag missing or mismatched units and return 30000 ms on a match.

## Keepers

### 1. Add explicit timeout unit validation

Export inspectTimeout(input, expectedUnit). Share the existing parser's match and conversion logic. Check the complete captured unit against the expected unit family before defaulting. Report the expected unit, observed unit and failure reason. With seconds required, verify '30' reports missing, '30m' and '30ms' report mismatches, '3..0s' reports malformed and '30s' returns 30000 ms. With milliseconds required, '30' must still fail. Preserve all existing exports and behavior.

Pitch #4 · Novelty 3 · Usefulness 5 · Feasibility 5

`src/index.ts` — parse captures an optional unit before defaulting to milliseconds. Seconds aliases multiply by 1000. inspectTimeout and its diagnostics are unverified.

**Risk** — Applying the millisecond default before inspection hides missing units.

### 2. Export a unit-specific timeout type

Add TimeoutLabel<U extends UnitAnyCase> alongside StringValue using numeric template literals with a required suffix U and optional separating space. Keep StringValue unchanged. Verify that TimeoutLabel<'s'> accepts '30s' and '30 s', rejects '30', '30m' and '30ms', and allows parseStrict('30s') to return 30000. Document that dynamic strings require runtime validation.

Pitch #3 · Novelty 2 · Usefulness 4 · Feasibility 5

`src/index.ts` — StringValue uses numeric template literals and unit unions. It permits unitless strings. TimeoutLabel and its type-check results are unverified.

**Risk** — TimeoutLabel cannot verify units in dynamic configuration strings at runtime.

### 3. Add an opt-in timeout range check

Add a helper that calls parse and compares the finite result with caller-supplied inclusive millisecond bounds. Check values directly without starting timers. For bounds of 29000 to 31000, verify '30' and '30m' fail while '30s' and '30000ms' both return 30000. Document that equivalent durations pass regardless of unit spelling.

Pitch #2 · Novelty 2 · Usefulness 3 · Feasibility 5

`src/index.ts` — parse converts seconds and minutes to milliseconds without formatting. Range validation and virtual timing are unverified.

**Risk** — A 29–31 second window accepts '30000ms' despite a seconds-only requirement.

## Wildcard

### Diffbeat · recombination

Add diffbeat(before, after) to flag timeout edits where the number stays put but the duration jumps, like '30s' → '30m' (60× longer).

Round 1 · Pitch #8

**Comparing old and new durations can reveal costly edits, but needs a baseline and a caller-defined threshold.**

Novelty 4 · Usefulness 3 · Feasibility 4

`src/index.ts` — Minutes multiply seconds by 60. The conversion rules imply a 60-fold increase from '30s' to '30m' and a 62-fold increase to '31m'. Edit detection is unverified.

**Bad trip** — Changing both number and unit bypasses the unchanged-number trigger.

**Cheap check** — Compare '30s' with '31m'. Verify the roughly 62-fold jump is flagged.

## Graveyard

### The Missing Letter · inversion

I'd quietly turn 30 seconds into 30 milliseconds. An opt-in parseFor('s', input) would reject '30' and '30m', returning 30000 for '30s'.

Round 1 · Pitch #1

**duplicate of #4**

Novelty 2 · Usefulness 5 · Feasibility 5

`src/index.ts` — The parser distinguishes complete seconds and milliseconds tokens. parseFor is unverified.

**Bad trip** — A suffix check accepts '30ms' as seconds because it ends in 's'.

**Cheap check** — Require seconds. Verify '30ms' fails and '30s' returns 30000.

### The Disappearing Validator · constraint removal

Export a SecondsTimeout type so `satisfies SecondsTimeout` catches '30' and '30m' at compile time, then vanishes before parseStrict turns '30s' into 30000.

Round 1 · Pitch #5

**duplicate of #3**

Novelty 2 · Usefulness 4 · Feasibility 5

`src/index.ts` — Seconds is an existing unit union and parseStrict delegates to parse. SecondsTimeout and its accepted spellings are unverified.

**Bad trip** — A narrow SecondsTimeout type rejects valid seconds spellings or spacing.

**Cheap check** — Compare type acceptance with parsing for '30s', '30  S' and '30 seconds'.

### The Stunt Double · constraint removal

Add a timeout check that flags missing units, swaps the number for 1 in a probe, and lets parse identify seconds by a 1000 ms result before parsing the untouched original.

Round 1 · Pitch #6 · Initial novelty 5 · Initial usefulness 5

**Rewriting numeric input adds fragile sign and fraction handling to a check the parser can perform directly.**

Novelty 5 · Usefulness 2 · Feasibility 3

`src/index.ts` — Seconds aliases share a 1000 multiplier. The numeric capture supports signed fractions. Probe construction and its edge cases are unverified.

**Bad trip** — Replacing only digits leaves signs or decimal fragments in the probe, rejecting valid seconds.

**Cheap check** — Verify '-0.5s' produces a '1s' probe and returns -500.

### Proofparse · recombination

Add proofparse(value, 's') to inspect the original suffix before defaulting. Flag '30' as unitless and '30m' as mismatched, then return 30000 for '30s'.

Round 1 · Pitch #7

**duplicate of #4**

Novelty 1 · Usefulness 5 · Feasibility 5

`src/index.ts` — The parser captures the optional unit and returns NaN when the expression fails to match. proofparse is unverified.

**Bad trip** — A matching suffix can mask a malformed number and let NaN escape as success.

**Cheap check** — Require seconds. Verify '3..0s' reports malformed input and '30s' returns 30000.

## Integration

**Try to disprove Add explicit timeout unit validation**

Require milliseconds. '30' must report missing, '30ms' must return 30, and '30m' must report mismatch. Require seconds. '30s' must return 30000 and '3..0s' must report malformed. Fail on one wrong result, missing diagnostic field or existing test regression.

**First step** — Add table-driven tests for inspectTimeout covering these five cases. Assert expected unit, observed unit and failure reason. Keep existing parsing untouched.
