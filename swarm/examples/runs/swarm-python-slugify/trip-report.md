# Trip report

Help CLI users understand what got lost when shortening a slug with --max-length. Propose tiny, distinct, opt-in stderr diagnostics based on comparing the unlimited and final slug strings. Keep implementation under 25 new lines. Give concrete sample input and a checkable result.

## Set & setting

Make shortening visible with tiny, distinct opt-in stderr diagnostics. Explore a character-loss count and a preview of what disappeared.

Stay under 25 new lines. Compare the final slug with a second slugify call using identical options except max_length=0. Assumptions: --loss count and --loss preview are candidate modes. Stay silent when strings match. Show a removed suffix only when the final slug is a prefix. Otherwise report the first difference.

**Success** — Proposed check: slugify --max-length 7 --loss count 'Red Lantern Sun' prints red-lan on stdout and '8 characters lost' on stderr. Preview reports 'Removed: tern-sun'. Adding --word-boundary yields red-sun and reports 'First difference at character 5'. Omitting --loss leaves stderr empty. A limit of 20 produces no diagnostic.

**Repo facts**

- `slugify/__main__.py` — parse_args defines CLI flags. main prints the slug to stdout.
- `slugify/__main__.py` — slugify_params explicitly selects library arguments. Diagnostic flags can stay CLI-only.
- `slugify/slugify.py` — Public slugify returns a string. Setting max_length=0 gives the unlimited result.
- `slugify/_legacy.py` — Legacy truncates before substituting separators. Final length can exceed the limit.
- `slugify/slugify.py` — Modern truncation budgets emitted characters, including custom separators.
- `tests/test_modern_word_boundary.py` — Word-boundary truncation can skip oversized words and retain later ones. Loss need not be a suffix.
- `tests/test_legacy.py` — Tests cover hard cuts, word boundaries, ordering, Unicode and custom separators.
- `tests/test_release.py` — CLI tests protect default parameter shape and explicit option forwarding.
- `tests/test_cli_interrupt.py` — KeyboardInterrupt must exit with -1 and leave both streams empty.

**Boundaries**

- Edit only slugify/__main__.py. Keep the library API, default CLI output and legacy behavior unchanged.
- No new dependencies, network or persistent storage.
- Edit only slugify/__main__.py. All other files, including tests, are off-limits.
- Preserve slugify, smart_truncate and all library APIs.
- Preserve legacy behavior, default CLI output and interrupt handling.
- Keep diagnostics opt-in and stderr-only.
- Use only the unlimited and final slug strings to infer loss.
- Scouting is read-only. No project execution or file changes.
- No personal details, credentials or absolute paths. Trip language stays metaphorical.
- Only the runner may run tests in isolated scratch copies. Keep private data private.

## Sitter loop

Rounds used 1 · adaptive dose · stopped at max rounds

**inversion** · 2

- Round 1 · hold — Demonstrate silence when both strings match.

**cross-domain analogy** · 2

- Round 1 · trip more — Differentiate from idea 1 with a custom separator example.

**Bad trips caught** · 0

**Original keeper pitches**

- Round 1 · Pitch #1 · inversion · Shredder Receipt — Make silent deletion leave a receipt. --max-length 7 --loss count 'Red Lantern Sun' prints red-lan to stdout and the unlimited-minus-final length, '8 characters lost', to stderr.
- Round 1 · Pitch #2 · inversion · The Forged Ending — Expose deceptive cuts. --max-length 7 --loss preview 'Red Lantern Sun' reports 'Removed: tern-sun' on stderr because red-lan is a prefix. Add --word-boundary and red-sun triggers 'First difference at character 5'.

## Keepers

### 1. Preview removed text or the first difference

Add --loss preview in parse_args. Inside main's existing try block, compute both slugs before printing, changing only max_length to 0 for the second call. Skip equal strings. Send the removed suffix to stderr when the final slug is a prefix, otherwise report the first differing character using one-based positions. Test --max-length 7 --loss preview 'Red Lantern Sun'. Expect red-lan on stdout and 'Removed: tern-sun' on stderr. Adding --word-boundary should produce red-sun and 'First difference at character 5'. Limit 20 should leave stderr empty.

Pitch #2 · Novelty 3 · Usefulness 5 · Feasibility 5

`slugify/__main__.py` — parse_args defines options, slugify_params selects library arguments, and main prints inside an interrupt handler. Proposed diagnostics remain unverified.

**Risk** — Equal strings pass the prefix check and emit an empty removal preview.

### 2. Report the number of characters lost

Add count to the CLI-only --loss choices. Share preview's guarded second slugify call in main. Subtract final length from unlimited length and print the correctly pluralized count to stderr only when the strings differ. Keep both modes together under 25 new lines. Test --max-length 7 --loss count 'Red Lantern Sun'. Expect red-lan on stdout and '8 characters lost' on stderr. At limit 3, 'abcd' should produce abc and '1 character lost'. Omitting --loss should leave stderr empty and avoid the second call.

Pitch #1 · Novelty 2 · Usefulness 5 · Feasibility 5

`slugify/_legacy.py` — Zero bypasses truncation. Legacy substitutes separators after truncating. The sample lengths are 15 and 7 by inspection. Proposed stderr output remains unverified.

**Risk** — Always pluralizes, producing '1 characters lost'.

## Wildcard

None survived.

## Graveyard

### The Loan Receipt · cross-domain analogy

Borrow a registrar’s outgoing and return measurements. Subtract final length from unlimited length. `slugify --max-length 7 --loss count 'Red Lantern Sun'` would print `red-lan` and send `8 characters lost` to stderr.

Round 1 · Pitch #3

**duplicate of #1**

Novelty 1 · Usefulness 5 · Feasibility 5

`slugify/_legacy.py` — Separator substitution follows truncation. With '__' and limit 3, 'a b c' yields a__b versus unlimited a__b__c by inspection. Proposed diagnostic remains unverified.

**Bad trip** — Duplicates idea 1. The sample cannot catch counting against the limit instead of actual final length.

**Cheap check** — With legacy separator '__' and limit 3, compare 'a__b__c' with 'a__b'. Expect '3 characters lost', not 4.

### The Ghost Mount · cross-domain analogy

Overlay the final slug on its unlimited tracing. `slugify --max-length 7 --loss preview 'Red Lantern Sun'` would exhibit `Removed: tern-sun` on stderr. With `--word-boundary`, mark the first misalignment instead, `First difference at character 5`.

Round 1 · Pitch #4

**duplicate of #2**

Novelty 1 · Usefulness 5 · Feasibility 5

`slugify/_legacy.py` — Word-boundary truncation can skip oversized words. At limit 3, 'Lantern Sun' yields sun by inspection, differing at character 1. Proposed diagnostic remains unverified.

**Bad trip** — Duplicates idea 2. A zero-based mismatch at the first character may be mistaken for no mismatch.

**Cheap check** — Preview 'Lantern Sun' with --word-boundary and limit 3. Expect 'sun' on stdout and 'First difference at character 1' on stderr.

## Integration

**Try to disprove Preview removed text or the first difference**

Runner checks --loss preview 'Red Lantern Sun'. At limit 7 expect red-lan and 'Removed: tern-sun'. Add --word-boundary and expect red-sun and 'First difference at character 5'. At limit 20 expect red-lantern-sun and empty stderr. One stdout or stderr mismatch fails.

**First step** — Add --loss preview in slugify/__main__.py under 25 new lines. Inside the existing try block, compare both slugs before printing. Guard equality first, then report the removed suffix or first one-based difference on stderr.

## Variant comparison

**Variant 2**

Tests · `python -m pytest -q --color=no tests`

### 1. Preview removed text or the first difference · Pitch #2

Add --loss preview in parse_args. Inside main's existing try block, compute both slugs before printing, changing only max_length to 0 for the second call. Skip equal strings. Send the removed suffix to stderr when the final slug is a prefix, otherwise report the first differing character using one-based positions. Test --max-length 7 --loss preview 'Red Lantern Sun'. Expect red-lan on stdout and 'Removed: tern-sun' on stderr. Adding --word-boundary should produce red-sun and 'First difference at character 5'. Limit 20 should leave stderr empty.

Minimal inline change.

[Tests failed](variants/1/test.log) · [Patch](variants/1/patch.diff) · 1744 bytes

Matches proposal · yes · Boundary crossing · Changes the legacy CLI namespace.

**Cause of death** — Two regression checks failed because omitted --loss adds loss=None.

### 2. Report the number of characters lost · Pitch #1

Add count to the CLI-only --loss choices. Share preview's guarded second slugify call in main. Subtract final length from unlimited length and print the correctly pluralized count to stderr only when the strings differ. Keep both modes together under 25 new lines. Test --max-length 7 --loss count 'Red Lantern Sun'. Expect red-lan on stdout and '8 characters lost' on stderr. At limit 3, 'abcd' should produce abc and '1 character lost'. Omitting --loss should leave stderr empty and avoid the second call.

Minimal inline change.

[Tests passed](variants/2/test.log) · [Patch](variants/2/patch.diff) · 1939 bytes

Matches proposal · yes · Boundary crossing · none

**Winner** — 141 tests passed. Both modes meet the examples in 17 added lines. Preserves defaults and skips unnecessary comparisons.

### 3. Preview removed text or the first difference · Pitch #2

Add --loss preview in parse_args. Inside main's existing try block, compute both slugs before printing, changing only max_length to 0 for the second call. Skip equal strings. Send the removed suffix to stderr when the final slug is a prefix, otherwise report the first differing character using one-based positions. Test --max-length 7 --loss preview 'Red Lantern Sun'. Expect red-lan on stdout and 'Removed: tern-sun' on stderr. Adding --word-boundary should produce red-sun and 'First difference at character 5'. Limit 20 should leave stderr empty.

Extract a pure function and compose it with the existing flow.

[Tests passed](variants/3/test.log) · [Patch](variants/3/patch.diff) · 2091 bytes

Matches proposal · yes · Boundary crossing · none

**Cause of death** — Tests passed and preview works, but count is missing. Recomputes even without a length limit.

### 4. Preview removed text or the first difference · Pitch #2

Add --loss preview in parse_args. Inside main's existing try block, compute both slugs before printing, changing only max_length to 0 for the second call. Skip equal strings. Send the removed suffix to stderr when the final slug is a prefix, otherwise report the first differing character using one-based positions. Test --max-length 7 --loss preview 'Red Lantern Sun'. Expect red-lan on stdout and 'Removed: tern-sun' on stderr. Adding --word-boundary should produce red-sun and 'First difference at character 5'. Limit 20 should leave stderr empty.

Drive the behavior with a table of rules and a small interpreter.

[Tests failed](variants/4/test.log) · [Patch](variants/4/patch.diff) · 2130 bytes

Matches proposal · yes · Boundary crossing · Changes the legacy CLI namespace.

**Cause of death** — Two regression checks failed because omitted --loss adds loss=None. The rule table adds complexity without improving preview.
