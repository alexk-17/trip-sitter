# Trip report

what feature would make this table library weirdly delightful?

## Set & setting

Invent one weirdly delightful feature for tabulate that fits its one-call, data-guided spirit.

Assumes delight should come from existing hooks (callable TableFormat slots, a new registry entry) rather than a rewrite. Must stay pure-Python with no new required dependencies. Must not change existing output. Default behavior must stay byte-identical. Any new tabulate() keyword needs test_api updated on purpose. The CLI help list must stay in sync with tabulate_formats.

**Success** — A short spec plus a sketch: new behavior is opt-in, existing test_output and README doctests still pass unchanged, and one new exact-string test shows the delightful output.

**Repo facts**

- `tabulate/__init__.py` — Public API is small: the tabulate() function, simple_separated_format(), tabulate_formats, plus the TableFormat, Line and DataRow types and a SEPARATING_LINE marker.
- `test/test_api.py` — Tests pin tabulate()'s exact parameter list and defaults, so any new keyword argument breaks test_tabulate_signature unless that test is updated.
- `tabulate/__init__.py` — Main extension point: TableFormat has four line slots and two row slots. Each slot can be None, a fixed tuple, or a callable that gets widths and alignments.
- `tabulate/__init__.py` — The _table_formats registry has about 35 named styles. tabulate_formats is the sorted list of its keys, so a new entry shows up automatically.
- `tabulate/__init__.py` — _format_table assembles output line by line: a line above, the header, a line under the header, the rows with optional lines between them, then a line below. HTML output comes back as a Jupyter-aware string.
- `tabulate/__init__.py` — Width measurement strips ANSI codes and uses wcwidth for wide characters when it is installed. Multiline cells and text wrapping go through a custom TextWrapper.
- `tabulate/__init__.py` — Each column's type is inferred from its contents (bool, int, float or string). That type drives number formatting and decimal-point alignment.
- `tabulate/cli.py` — The CLI uses getopt. It reads rsv, csv or jsonl input, and the help text hardcodes the list of output formats, so a new format must be added there by hand.
- `test/test_output.py` — Output tests compare exact expected strings for each format. They are the model for testing any new style.

**Boundaries**

- Read-only scouting: do not change files, run project code or use the network
- Do not break existing formats, default output or the pinned tabulate() signature without saying so explicitly
- No new required runtime dependencies
- Trip language is metaphor only, and dose means instruction intensity, never substances
- No personal details, credentials or absolute paths in output
- Only the runner may run tests in isolated scratch copies. Keep private data private.

## Sitter loop

Rounds used 1 · adaptive dose · stopped at max rounds

**inversion** · 2

- Round 1 · hold — Solid and tiny. Add the CLI help line and sharpen the glyphs. Pipe's ':' rule is a close cousin.

**cross-domain analogy** · 2

- Round 1 · trip more — Great metaphor, but it needs a hook it can't get. Tally inside a datarow callable or name the core change.

**Bad trips caught** · 0

**Original keeper pitches**

- Round 1 · Pitch #1 · inversion · Snitch Ruler — Villain move: decimals silently right-align and your 3.5 reads like 35. Flip: a new 'snitch' registry entry whose line-under-header callable draws each column's inferred alignment as the rule itself: '<<<<' left, '>>>>' right, '--.-' decimal point, so the table admits how it reads your data. Opt-in format, no new keyword, signature untouched.

## Keepers

### 1. Snitch Ruler: a table style whose header underline shows how each column is aligned

Change: add one opt-in output style, tablefmt='snitch'. It draws the line under the header from each column's inferred alignment instead of plain dashes: '<' for left, '>' for right, '^' for center, and dashes with a dot ('--.-') for decimal-aligned numbers. This makes it obvious that 3.5 and 35 are decimal-aligned, not right-aligned. Where it fits: one new entry in the _table_formats registry, modeled on 'simple'. Its linebelowheader is a callable that takes (colwidths, colaligns), the existing TableFormat hook, and fills each column's width with its marker. Because tabulate_formats is built from the registry keys, the style appears there automatically. The CLI help text in cli.py must be updated by hand to list 'snitch'. There is no new keyword, the tabulate() signature is unchanged, test_api is untouched, and default and existing formats are byte-identical. Limit: the callable only gets widths and alignments, not the cell values, so the decimal marker's dot sits at a fixed, nominal position rather than tracking the real decimal point. Input: tabulate([['apple', 3.5], ['kiwi', 35]], headers=['fruit', 'qty'], tablefmt='snitch'). Expected: the rule row reads '<<<<<  --.-' over 'fruit' and 'qty', followed by the rows ' 3.5' and '35' aligned on the decimal point, so the table shows how it read the data. Test: add one exact-string case to test/test_output.py using this input and a pinned rule line. All existing output tests and README doctests should still pass unchanged.

Pitch #1 · Novelty 3 · Usefulness 4 · Feasibility 5

`tabulate/__init__.py` — _build_line hands (colwidths, colaligns) to callable slots, and numalign falls back to 'decimal'. _format_table draws linebelowheader only when headers exist, so the critic is right, but lineabove is drawn either way. cli.py hardcodes the format list. The 3.5-vs-35 misread is unverified.

**Risk** — Headerless tables silently drop the snitch: the line under the header only renders when headers exist, and tabulate() defaults to headers=(). Most calls never see the ruler.

## Wildcard

None survived.

## Graveyard

### Tamper Seal · inversion

Villain move: someone pastes half your table into Slack and nobody notices rows or columns are missing. Flip: a 'sealed' format whose line-below callable stamps a wax-seal footer from widths, like '+-- 3 cols | 4.9.6 --+', and renders SEPARATING_LINE as a '--8<--' cut mark, so cropped pastes look visibly broken. Add it to the CLI help by hand.

Round 1 · Pitch #2

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — SEPARATING_LINE reuses linebetweenrows/linebelowheader/linebelow, so the cut mark collides with the footer. The callable never sees row count. Version in the footer makes the test brittle.

### Condition Report · cross-domain analogy

A registered 'condition' format whose callable linebelow audits the table like a registrar inspecting a loan: it tallies empty cells, ragged rows and mixed-type columns, then stamps a museum-style footer ('Col 3: foxing — 2 blanks; Col 5: mixed media — int/str'). Opt-in by name, zero new kwargs, one exact-string test pins the report.

Round 1 · Pitch #3

**Unverified premise.**

Novelty 4 · Usefulness 4 · Feasibility 2

`tabulate/__init__.py` — The linebelow callable gets only widths and aligns. It sees no cells and no inferred types, so blanks and mixed types are invisible to it.

### Kintsugi Gaps · cross-domain analogy

Borrow conservators' visible-repair ethic: a 'kintsugi' format that never hides missing data but gilds it, rendering empty cells as a gold seam (┅ or ANSI gold) and running a seam through separator lines where a column had gaps, so damage becomes the exhibit. New registry entry plus CLI help line; default output untouched.

Round 1 · Pitch #4

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — A datarow callable gets padded cells, so blank cells can be gilded. Line callables never see data, so per-column seams need hidden state.

## Integration

**Try to disprove Snitch Ruler: a table style whose header underline shows how each column is aligned**

Target the unverified claim the whole pitch rests on: that the callable header rule gets 'decimal' for the qty column and that 3.5 vs 35 is ambiguous to begin with. In an isolated scratch copy only, run three probes on the input [['apple',3.5],['kiwi',35]] with headers ['fruit','qty']. Probe A: render it with tablefmt='simple' and pin the exact output. Probe B: register a stub 'snitch' TableFormat cloned from 'simple' whose lineabove and linebelowheader are callables that record (colwidths, colaligns) and draw one marker per alignment. Render with headers. Probe C: repeat B with no headers. Kill thresholds: (1) In A, 3.5 and 35 already line up on the decimal point, e.g. ' 3.5' over '35  ', so the misread villain is false. Then re-pitch the feature as 'shows inferred alignment', not 'fixes a misread'. (2) In B, the recorded colaligns for qty is not exactly 'decimal', or the widths are not the padded widths. Then the core hook claim is false and the idea is dead. (3) In C, no marker line appears at all. Then the headerless fix is false. (4) Any byte diff in existing test_output or README doctests with the stub registered means the idea is dead. Pass means all four hold.

**First step** — In a scratch copy, add one throwaway test file, test/test_snitch_probe.py. It registers the stub 'snitch' format in _table_formats with recording callables for lineabove and linebelowheader, then makes three asserts: the pinned 'simple' output, recorded colaligns == ['left','decimal'], and a marker line present when there are no headers. Run only that file, plus test_output and the README doctests unchanged, then report pass or fail per threshold.

## Variant comparison

**None survived.**

2 variants from 1 distinct pitches

Tests · `python3 -m pytest`

### 1. Snitch Ruler: a table style whose header underline shows how each column is aligned · Pitch #1

Change: add one opt-in output style, tablefmt='snitch'. It draws the line under the header from each column's inferred alignment instead of plain dashes: '<' for left, '>' for right, '^' for center, and dashes with a dot ('--.-') for decimal-aligned numbers. This makes it obvious that 3.5 and 35 are decimal-aligned, not right-aligned. Where it fits: one new entry in the _table_formats registry, modeled on 'simple'. Its linebelowheader is a callable that takes (colwidths, colaligns), the existing TableFormat hook, and fills each column's width with its marker. Because tabulate_formats is built from the registry keys, the style appears there automatically. The CLI help text in cli.py must be updated by hand to list 'snitch'. There is no new keyword, the tabulate() signature is unchanged, test_api is untouched, and default and existing formats are byte-identical. Limit: the callable only gets widths and alignments, not the cell values, so the decimal marker's dot sits at a fixed, nominal position rather than tracking the real decimal point. Input: tabulate([['apple', 3.5], ['kiwi', 35]], headers=['fruit', 'qty'], tablefmt='snitch'). Expected: the rule row reads '<<<<<  --.-' over 'fruit' and 'qty', followed by the rows ' 3.5' and '35' aligned on the decimal point, so the table shows how it read the data. Test: add one exact-string case to test/test_output.py using this input and a pinned rule line. All existing output tests and README doctests should still pass unchanged.

Minimal inline change.

[Tests failed](variants/1/test.log) · [Patch](variants/1/patch.diff) · 3270 bytes

Fit · 4/5 · Matches proposal · yes · Boundary crossing · none

**Cause of death** — Tests failed. Tests never ran: bwrap couldn't create a namespace, so the failure comes from the sandbox, not the code. Reading the code, the patch does what the proposal asks. It adds a 'snitch' registry entry whose linebelowheader is _snitch_line(colwidths, colaligns), and _build_line calls it with exactly those two arguments. It also adds 'snitch' to the cli.py help text and one exact-string test. The pinned rule '<<<<<<<  ---.-' matches MIN_PADDING-widened columns (7, 5), so it's wider than the proposal's nominal '<<<<<  --.-'. Two small extras: a multiline_formats entry that wasn't asked for, and a '.'*w fallback for columns narrower than 2.

### 2. Snitch Ruler: a table style whose header underline shows how each column is aligned · Pitch #1

Change: add one opt-in output style, tablefmt='snitch'. It draws the line under the header from each column's inferred alignment instead of plain dashes: '<' for left, '>' for right, '^' for center, and dashes with a dot ('--.-') for decimal-aligned numbers. This makes it obvious that 3.5 and 35 are decimal-aligned, not right-aligned. Where it fits: one new entry in the _table_formats registry, modeled on 'simple'. Its linebelowheader is a callable that takes (colwidths, colaligns), the existing TableFormat hook, and fills each column's width with its marker. Because tabulate_formats is built from the registry keys, the style appears there automatically. The CLI help text in cli.py must be updated by hand to list 'snitch'. There is no new keyword, the tabulate() signature is unchanged, test_api is untouched, and default and existing formats are byte-identical. Limit: the callable only gets widths and alignments, not the cell values, so the decimal marker's dot sits at a fixed, nominal position rather than tracking the real decimal point. Input: tabulate([['apple', 3.5], ['kiwi', 35]], headers=['fruit', 'qty'], tablefmt='snitch'). Expected: the rule row reads '<<<<<  --.-' over 'fruit' and 'qty', followed by the rows ' 3.5' and '35' aligned on the decimal point, so the table shows how it read the data. Test: add one exact-string case to test/test_output.py using this input and a pinned rule line. All existing output tests and README doctests should still pass unchanged.

Extract a pure function and compose it with the existing flow.

[Tests failed](variants/2/test.log) · [Patch](variants/2/patch.diff) · 3359 bytes

Fit · 3/5 · Matches proposal · no · Boundary crossing · none

**Cause of death** — Tests failed. The registry entry, callable `_snitch_line`, CLI help line and unchanged signature all follow the proposal. The new test's expected output looks wrong, though. With 3.5 in the same column, `_align_column` turns 35 into ' 35  ', and after rstrip the row should be 'kiwi      35' (6 spaces). The test pins 7 spaces. The rule '<<<<<<<  ---.-' comes out right because MIN_PADDING=2, but it differs from the proposal's '<<<<<  --.-'. The test run never started because bwrap could not create a namespace, so nothing has checked this.
