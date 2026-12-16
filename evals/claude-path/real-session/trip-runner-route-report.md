# Trip report

What feature would make tabulate's output weirdly delightful for terminal users?

## Set & setting

Invent one opt-in terminal feature that makes tables feel weirdly delightful while every existing format stays unchanged.

Assumption: the best fit is a new tablefmt or a callable TableFormat, not a new tabulate() keyword, because the signature tests are frozen. Color must be optional. Width math must hold for ANSI codes and wide characters without requiring wcwidth. Keep it small and in the existing style.

**Success** — Choosing the new format by name, through the API or CLI -f, gives distinctive output that stays aligned. The current test suite passes unchanged, and new golden tests cover the feature.

**Repo facts**

- `tabulate/__init__.py` — Formats live in the _table_formats dict as TableFormat namedtuples. Adding a new key is the cleanest hook and leaves existing formats alone.
- `tabulate/__init__.py` — TableFormat line slots take a Line tuple or a callable of (colwidths, colaligns). Row slots take a DataRow or a callable of (cells, colwidths, colaligns). That makes dynamic borders possible.
- `tabulate/__init__.py` — tabulate_formats is the sorted list of _table_formats keys. A new format shows up there automatically. 'github' is an alias of 'pipe'.
- `tabulate/__init__.py` — multiline_formats sets which formats support multiline cells. A new format has to opt in.
- `tabulate/__init__.py` — _format_table builds the output from the line and row hooks. SEPARATING_LINE rows reuse whichever border line exists.
- `tabulate/__init__.py` — ANSI CSI codes and OSC hyperlinks are stripped before width is measured, so colored or linked cells still line up.
- `tabulate/__init__.py` — wcwidth is an optional import. WIDE_CHARS_MODE turns on only if it's installed, so emoji and CJK widths can't depend on it.
- `test/test_api.py` — Tests lock the exact tabulate() and simple_separated_format() signatures. A new keyword would break them.
- `tabulate/cli.py` — The CLI checks -f against tabulate_formats and prints the format list in hand-written usage text. A new format needs a docs edit there.
- `test/test_output.py` — Each format has golden-string tests, including wide-character cases. These guard existing output byte for byte.

**Boundaries**

- Do not change the output of any existing table format
- Add no new dependencies
- Stay offline
- Don't change the tabulate() or simple_separated_format() signatures
- Don't edit existing golden tests in test/
- Read and edit files only inside this repo
- Trip language is metaphor only; no substances or real doses
- Keep private data private. Never run proposed code.

## Sitter loop

Rounds used 1 · adaptive dose · stopped at novel keeper

**inversion** · 2

- Round 1 · trip more — Base the confession on what a row hook can actually see, like blank cells or aligns. Don't rely on hidden layout history.

**cross-domain analogy** · 2

- Round 1 · hold — Strong. Handle multiline opt-in and the header row. Make sure the hatch length equals the padded width.

**Bad trips caught** · 0

**Original keeper pitches**

- Round 1 · Pitch #3 · cross-domain analogy · tablefmt='tratteggio' — Borrowed from fresco restorers who infill lost paint with visible hatching: a DataRow callable fills every empty or None cell with ╱╱╱ strokes padded to colwidth, so gaps show up as honest restoration instead of blank holes. It uses no color and only single-width glyphs, so alignment holds without wcwidth. Twist: missing data becomes the exhibit.

## Keepers

### 1. Add a 'tratteggio' table format that hatches empty cells

Add a 'tratteggio' entry to _table_formats. Its datarow is a callable that replaces every all-whitespace padded cell with '╱' repeated to that cell's padded width, so users can spot missing values at a glance. The header row uses a plain DataRow. Leave the format out of multiline_formats so blank fill lines never get hatched. Existing formats are untouched, and the format appears in tabulate_formats and works with CLI -f; also add it to the usage text in tabulate/cli.py. Test: tabulate([['a', None], ['', 2]], headers=['x', 'y'], tablefmt='tratteggio') hatches exactly the two empty cells, and every line has the same length. Run the same check with an ANSI-colored cell and a CJK cell; alignment should match 'simple'.

Pitch #3 · Novelty 4 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — _build_row passes padded_cells, colwidths and colaligns to a callable datarow. Headers use the separate headerrow slot. The multiline path fills short cells with ' ' * width in _align_cell_veritically, so a hatcher would mark those fill lines as missing. That confirms the critique. A new format joins multiline_formats only if added by hand. The claim that None and '' both render as the default missingval is unverified here; the _format line that returns missingval exists.

**Risk** — Hatch detection treats any blank-looking padded cell as missing. Once multiline is enabled, the blank lines under a shorter cell in a tall row get hatched too, so real data looks like it is missing. With default missingval, None and "" also hatch the same way.

## Wildcard

### tablefmt='vitrine' · cross-domain analogy

Your table goes behind glass. Line callables draw a display case with a ▔ plinth, and the bottom border becomes a tombstone wall label stamped with a fake accession number built from colwidths and colaligns, e.g. 'Acc. 2026.12·8·5 — Tabular Data, terminal, ink on void'. The same shape always gets the same label. Twist: the border captions the table instead of just boxing it.

Round 1 · Pitch #4

**A different idea: a deterministic caption drawn into the bottom border. It's charming, but only if the label is clipped and separators are routed elsewhere.**

Novelty 5 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — _build_line calls a callable linefmt with padded widths and colaligns. In _format_table, separating_line is linebetweenrows or linebelowheader or linebelow or lineabove. Setting a plain linebelowheader keeps the label from printing at SEPARATING_LINE rows. Nothing clips overflow, so the label must be trimmed to sum(widths) plus separators.

**Bad trip** — SEPARATING_LINE reuses whichever border line exists. With no linebetweenrows or linebelowheader, the wall-label callable gets reused, so the accession label prints mid-table at every separator.

**Cheap check** — Golden test: tabulate([[1],SEPARATING_LINE,[2]], tablefmt='vitrine'). Assert the label appears exactly once, on the last line, and fits the table width.

## Graveyard

### sabotage_shuffle: the table that lies, then confesses · inversion

Villain move flipped: a new 'sabotage' tablefmt whose callable row hook draws each row with a deliberately wrong-looking border glyph (╳ instead of │) wherever a cell got truncated or padded oddly, so the 'broken' table is actually a diff of where alignment worked hard. Width math uses the existing ANSI-strip path; glyphs are single-width ASCII fallbacks if wcwidth is absent.

Round 1 · Pitch #1

**Unverified premise.**

Novelty 4 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — Row callables get only padded strings, widths and aligns. There's no truncation or 'odd padding' signal. ╳ isn't ASCII. Unverified.

### ledger_tide: borders that read like a tide chart · inversion

Cross-domain bend from harbor tide tables: a 'tide' tablefmt whose callable line slots render top/bottom rules as a wave whose crest height tracks each column's fill ratio (~ low, ≈ mid, ≋ full), so you see which columns are bloated before reading a cell. Opt-in color only via ANSI, pure ASCII otherwise, no new keyword.

Round 1 · Pitch #2

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — Line callables get only (colwidths, colaligns). They never see cell contents, so fill ratio can't be computed. There's also no keyword path for opt-in color. Unverified.

## Integration

**Try to disprove Add a 'tratteggio' table format that hatches empty cells**

One golden test, no feature flag: tabulate([['a',None],['',2],['\x1b[31mred\x1b[0m','漢字'],['   ',3]], headers=['x','y'], tablefmt='tratteggio'). Kill the idea if any of these fail: (1) hatch count is not exactly 3 (None, '', and the whitespace-only cell, which is a known conflation, so assert it on purpose); (2) the ANSI or CJK cell gets hatched; (3) any output line's visible width (ANSI stripped, measured the same way as 'simple') differs from the same table rendered with tablefmt='simple'; (4) any ╱ run is shorter or longer than its column's padded width; (5) even one existing test fails. Run this twice, with wcwidth installed and without. A mismatch in either run kills the idea. Bonus kill: format appears in multiline_formats.

**First step** — Commit 1: add test/test_tratteggio.py with the golden test above, plus a width-parity assert against 'simple'. Add a 'tratteggio' TableFormat stub to _table_formats whose datarow callable maps blank padded cells to '╱'*len(cell) and joins with two spaces. The header uses a plain DataRow. Don't add it to multiline_formats. The test should go red or green on its own merits.
