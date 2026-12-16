# Trip report

what feature would make this table library weirdly delightful?

## Set & setting

Pitch one feature that makes tabulate weirdly delightful while keeping existing output byte-identical.

Assumes delight comes from a new format or an opt-in hook, not from changing defaults. Pure stdlib, no new deps. Must handle multiline, wide-char and ANSI cells. Prefer the custom TableFormat or registry path over new kwargs. Sketch only; no repo edits.

**Success** — A golden-string test shows the new behavior on a sample table, and every current test in test/ still passes unchanged (or test_api changes only to add the new kwarg).

**Repo facts**

- `tabulate/__init__.py` — tabulate() is the one public entry point. It takes 20 keyword args: tablefmt, floatfmt, intfmt, aligns, showindex, maxcolwidths, rowalign, wrap flags and more.
- `test/test_api.py` — A test pins the exact tabulate() signature and its defaults. Adding a new kwarg breaks it unless the test is updated.
- `tabulate/__init__.py` — Formats are TableFormat namedtuples: lineabove, linebelowheader, linebetweenrows, linebelow, headerrow, datarow, padding, with_header_hide. Line and row slots can be callables.
- `tabulate/__init__.py` — The _table_formats dict is the format registry, and tabulate_formats is its sorted key list. An unknown tablefmt name quietly falls back to 'simple'.
- `test/test_regression.py` — You can pass a custom TableFormat object straight in as tablefmt. That's the zero-API-change extension point.
- `tabulate/__init__.py` — _format_table assembles the lines. It handles SEPARATING_LINE rows, multiline rows and hidden header lines, and returns JupyterHTMLStr for html.
- `tabulate/__init__.py` — Display width comes from _visible_width. It strips ANSI codes and uses wcwidth when that's installed, so wide chars and emoji line up.
- `tabulate/cli.py` — The CLI uses getopt and reads rsv/csv/jsonl. Its help docstring lists every output format by hand, so a new format needs a docs edit there.
- `test/test_output.py` — Each format has golden-string tests (e.g. rounded_grid, multiline, wide chars, headerless). New formats should follow the same pattern.

**Boundaries**

- No changes to default output of any existing format
- Don't break the tabulate() signature without updating test_api
- No new runtime dependencies
- No network, no running project code, no file edits
- Keep scope to the tabulate package, CLI and tests
- Keep private data private. Never run proposed code.

## Sitter loop

Rounds used 1 · fixed dose · stopped at max rounds

**inversion** · 2

- Round 1 · hold — Only cycle same-geometry box formats, and reset state on every call. Sorted order is enough, no seed needed.

**Bad trips caught** · 0

**Original keeper pitches**

- Round 1 · Pitch #2 · inversion · tablefmt="ransom" — Villain move: you can't decide between grid, rounded_grid and fancy_outline, so the table picks all of them. Flipped: a TableFormat whose line slots are stateful callables that work through the sorted tabulate_formats registry, so each separator borrows a different format's border like letters cut from different magazines. Cell content and alignment come from the shared padding path, so multiline, wide-char and ANSI cells still line up. A seeded order keeps the golden test deterministic.

## Keepers

### 1. Add a 'ransom' table format that mixes border styles line by line

Add a new 'ransom' entry to _table_formats. Its lineabove, linebelowheader, linebetweenrows and linebelow are callables that take each horizontal rule from a fixed, sorted list of the 1-char box formats (grid, simple_grid, rounded_grid, heavy_grid, double_grid, fancy_grid), so every rule looks different. The lineabove callable resets the counter, so each tabulate() call starts the cycle again and the output depends only on the input. headerrow and datarow stay a fixed DataRow('│','│','│') with padding=1, so the existing padding, multiline, wide-char and ANSI width paths work unchanged. Existing formats and the tabulate() signature do not change. Add 'ransom' to the format list in the tabulate/cli.py help docstring. Tests in test/test_output.py: (1) a golden string for a 2x2 table with headers, checking that the top, header and bottom rules each come from a different box style; (2) calling tabulate twice with tablefmt='ransom' gives identical strings, including after a different table was rendered in between; (3) a golden test with a multiline cell, a CJK cell and an ANSI-colored cell, where every line has the same visible width; (4) the full existing test/ suite passes unchanged.

Pitch #2 · Novelty 4 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — Verified: _build_line calls a callable linefmt as linefmt(colwidths, colaligns) with no line index, so a per-line rotation needs a counter. In _format_table, lineabove is always drawn first unless with_header_hide is set. The box formats grid, simple_grid, rounded_grid, heavy_grid, double_grid and fancy_grid all use 1-char begin/fill/sep/end. Unknown names fall back to 'simple'. Unverified: that wcwidth gives box-drawing characters width 1.

**Risk** — Cursor state lives on a shared module-level TableFormat, so a second tabulate() call starts mid-cycle. Golden output then depends on test order and call history, not the input.

## Wildcard

None survived.

## Graveyard

### tablefmt="confession" · inversion

Villain move: tabulate silently fixes your mess (bad tablefmt names, stripped ANSI, wide chars measured by wcwidth, squeezed maxcolwidths) and never tells you. Flipped: an opt-in TableFormat whose linebelow callable prints a one-line rap sheet under the table, e.g. '3 ANSI cells laundered, 2 emoji double-billed, col 4 squeezed to 12'. It works by diffing len() against _visible_width per column. Registered in _table_formats with a golden test, no new kwargs, and every existing format stays byte-identical.

Round 1 · Pitch #1

**Unverified premise.**

Novelty 4 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — _build_line passes line callables only colwidths and colaligns, so linebelow never sees cells. Can't diff len() vs _visible_width there. Can't detect tablefmt fallback or maxcolwidths squeeze from inside a format: unverified.

## Integration

**Try to disprove Add a 'ransom' table format that mixes border styles line by line**

Falsify 'ransom' before it enters the registry. In a scratch test, pass a local TableFormat straight in as tablefmt (zero API change). Give it four line slots that are stateful callables. Each one logs its calls and pulls the next style from the fixed sorted list grid, simple_grid, rounded_grid, heavy_grid, double_grid, fancy_grid. lineabove resets the counter. The rows use DataRow('│','│','│') with padding=1. Render a 3x2 table with headers, where one cell is multiline, one is CJK and one is ANSI-colored. Sequence: render A, render A again, render an unrelated simple table, render A a third time, then render A with headers=() and once with showindex=True. Kill the idea if any of these happen: (1) the three renders of A are not byte-identical; (2) lineabove is called anything other than exactly once per tabulate() call; (3) any output line's _visible_width differs from the others by 1 column or more; (4) the 4+ rules show fewer than 3 distinct border styles, which means it isn't delightful, just noisy; (5) the headerless render skips lineabove, so the counter carries over from the previous call; (6) after adding 'ransom' to _table_formats, any existing test in test/ changes outcome. One hit on any of these and the idea is dead or needs a redesign.

**First step** — Add test/test_ransom_spike.py with the inline ransom TableFormat factory, the call-logging callables and the six assertions above. Don't touch tabulate/__init__.py, cli.py or test_api. Commit message: 'spike: falsification test for mixed-border ransom format'.
