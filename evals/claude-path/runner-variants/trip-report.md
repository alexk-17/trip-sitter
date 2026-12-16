# Trip report

what feature would make this table library weirdly delightful?

## Set & setting

Pitch one weirdly delightful feature for tabulate that fits its TableFormat and format-registry design and keeps plain-text tables lined up.

Assumed: callable lines and rows are the easiest place to add things. Assumed: new formats beat new kwargs because of the frozen signature. Keep it pure Python with no new required dependencies. Output must stay deterministic and testable.

**Success** — A one-paragraph pitch naming the extension point it uses (a TableFormat entry, a callable line or row, or a CLI flag). It includes one example of rendered output and one test idea that fits test_output.py or test_regression.py.

**Repo facts**

- `tabulate/__init__.py` — One public entry point, tabulate(), takes data, headers and tablefmt plus many alignment, number-format and wrapping knobs. Adding a format is cheaper than adding a parameter.
- `test/test_api.py` — A test freezes the exact tabulate() signature. Any new kwarg breaks it unless the test is updated on purpose.
- `tabulate/__init__.py` — TableFormat is an 8-field namedtuple: four lines (above, below header, between rows, below), two row types, padding and with_header_hide. This is the main extension point.
- `tabulate/__init__.py` — Line and row fields can be functions that receive column widths and alignments. The pipe, grid, html, latex and mediawiki formats already do this.
- `tabulate/__init__.py` — Built-in styles live in the _table_formats dict, and github is an alias for pipe. The public tabulate_formats list is the sorted keys, and multiline_formats tracks which formats allow cells with line breaks.
- `test/test_regression.py` — A custom TableFormat object can be passed straight in as tablefmt, and a regression test covers this. Users can add styles without touching the registry.
- `tabulate/__init__.py` — _format_table draws the table in fixed order: line above, header, line below header, rows with between-row lines or SEPARATING_LINE markers, then line below. An empty table returns an empty string.
- `tabulate/__init__.py` — Width math handles ANSI escapes and, when wcwidth is installed, wide characters. Emoji or box-drawing styles must keep columns lined up.

**Boundaries**

- Read-only: don't change files, run project code or use the network
- Don't break the tabulate() signature without saying so
- Don't break existing format output or the tabulate_formats contract
- No new required dependencies
- Keep personal details, credentials and absolute paths out of the output
- Only the runner may run tests in isolated scratch copies. Keep private data private.

## Sitter loop

Rounds used 1 · adaptive dose · stopped at max rounds

**inversion** · 2

- Round 1 · hold — The sample lines are 13, 14 and 15 chars wide. Fix them so the pitch passes its own test.

**cross-domain analogy** · 2

- Round 1 · hold — Make blank versus None explicit. Hatching an intentional empty string may surprise users.

**Bad trips caught** · 0

**Original keeper pitches**

- Round 1 · Pitch #1 · inversion · tearoff: the receipt that admits it got cut off — Villain minute: your table runs off the terminal and you can't tell where it stopped. Flip: a new `_table_formats['tearoff']` entry whose callable `linebelow` draws a perforated `8<- - -` cut line sized to each column width, so the bottom edge says where the table ends and nothing else in tabulate changes. Works by: a callable line takes colwidths and stamps a tear mark at each column joint. No new kwarg, the frozen signature is untouched, and it is added to tabulate_formats as plain ASCII so widths stay exact. Renders: `.------.-----.` / `| name | qty |` / `:- - - :- - -:` / `| fig  |   3 |` / `8<- - -8<- - 8<`. Test idea for test_output.py: assert the exact tearoff string for a 2x2 table, then assert every rendered line has the same length as the header line.
- Round 1 · Pitch #3 · cross-domain analogy · Tratteggio: visible restoration for missing cells — Borrow the Italian conservator's trick of filling losses with fine vertical hatching, so a repair reads as honest from up close and as whole from across the room. Add a `tratteggio` TableFormat whose datarow is a callable. It gets the padded cells, colwidths and colaligns, and redraws any all-blank cell as `╎` strokes at exactly that width. Gaps get displayed instead of hidden, and the columns stay aligned. It needs no kwargs, so the frozen signature is safe. Rendered: `| fruit  | qty  |` / `| apple  | 3    |` / `| pear   | ╎╎╎╎ |`. Test for test_output.py: `tabulate([['apple',3],['pear',None]], tablefmt='tratteggio')` matches the expected string, and every line has the same wcwidth.

## Keepers

### 1. Add a 'tearoff' table format whose bottom edge looks like a cut-here line

Add one new built-in style, 'tearoff', to the _table_formats registry in tabulate/__init__.py. Its bottom line is a callable linebelow that takes the column widths and fills each column with a plain-ASCII perforation (8< - -) between : joints. Wide tables that spill past the terminal then show a clear end marker. Nothing else changes: no new kwarg, so the frozen tabulate() signature and test_api.py stay as they are. Existing formats render exactly as before, and the existing callable-line support does all the work. Pure ASCII keeps the width math exact. The only side effect is that tabulate_formats, the sorted registry keys, gains the name 'tearoff', so any test that pins that list needs a deliberate update. The style stays out of multiline_formats for now. Example input: tabulate([['fig', 3]], headers=['name', 'qty'], tablefmt='tearoff'). Expected output is five lines: '.------.-----.', '| name | qty |', '|------|-----|', '| fig  |   3 |', ':8< - -:8< - :'. Each line is 14 characters. Test for test_output.py: assert that exact string, then assert every line matches the header line's length. Repeat with an empty table and expect an empty string.

Pitch #1 · Novelty 3 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — _build_line passes padded colwidths and colaligns to a callable linefmt, and _format_table draws linebelow last when one is set. The pitch's sample lines are 13, 14 and 15 chars wide, so its fixed '8<' stamp is wrong as written. The fixed design is unverified.

**Risk** — The tear line breaks the alignment it claims to protect. Stamping a fixed `8<` glyph at each joint overruns narrow padded columns, and the sample rows are already 13, 14 and 15 chars wide. The pitch fails its own equal-length test.

### 2. Tratteggio: a table format that draws missing cells as visible hatching

Add one new built-in style, `tratteggio`, to the `_table_formats` registry in `tabulate/__init__.py`. It borrows the art conservator's habit of marking a repaired gap with fine vertical strokes, so the gap is obvious up close but the picture still reads as whole. The style is a normal 8-field TableFormat with pipe-style lines and padding of 1. The one difference is that its `datarow` is a callable. It receives the padded cells, column widths and alignments, and it replaces any cell that is entirely blank with `╎` strokes filling that cell's full inner width. Every other cell passes through unchanged. Headers and lines are left alone. Missing data shows up instead of looking like a quiet empty cell, and the columns stay lined up because `╎` is a single-width character. Fit: no new kwarg, so the frozen `tabulate()` signature and its test in `test_api.py` are untouched. No new dependencies. Existing formats render byte-for-byte the same. The `tabulate_formats` list gains exactly one sorted key, and any test that lists every format must be updated on purpose. It does not go in `multiline_formats`. Example input: `tabulate([['apple', 3], ['pear', None]], headers=['fruit', 'qty'], tablefmt='tratteggio')`. Expected result: the header and separator look like `pipe`, the apple row shows `3`, and the pear row's qty cell is solid `╎` strokes the same width as the column. Test for `test_output.py`: compare that call against a hard-coded expected string, then check that every output line has the same display width (via wcwidth when it is installed, otherwise `len`). Add a second case where a row has no blanks and must match `pipe` output exactly.

Pitch #3 · Novelty 4 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — _build_row passes padded cells to a callable datarow. _format_table routes SEPARATING_LINE through _append_line and headers through headerrow, so neither one hits the hatch. None has already become missingval by the time the callable runs, so None and '' can't be told apart. In the multiline path, the callable receives unpadded widths. The pitch's sample left-aligns an int column, which is unverified and probably wrong.

**Risk** — By the time the callable datarow runs, None has already become missingval '' and been padded. So an intentional empty string is hatched just like a missing value. The sample also left-aligns the int column 'qty', but tabulate right-aligns it by default, so the expected string is wrong.

## Wildcard

None survived.

## Graveyard

### censored: show the shape, hide the secrets · inversion

Villain minute: you paste a table into a public issue and leak an API token in row two. Flip: a `censored` TableFormat whose callable `datarow` swaps each cell for a block bar exactly as wide as the padded column, so readers see headers, alignment and layout but none of the data. Works by: a callable row gets cell values and colwidths, throws away the values and returns `█` runs at each width. It bends the rule that a table shows its data, which makes it useful for sharing layouts in docs. Pure Python, deterministic and signature-safe. Renders: `| name | token   |` / `|------|---------|` / `| ████ | ███████ |` / `| ████ | ███████ |`. Test idea for test_regression.py: render the same data as `pipe` and `censored`, assert their line widths match one for one, and assert no original cell text appears in the censored output.

Round 1 · Pitch #2 · Initial novelty 4 · Initial usefulness 4

**duplicate of #3**

Novelty 4 · Usefulness 3 · Feasibility 5

`tabulate/__init__.py` — _build_row calls rowfmt(padded_cells, colwidths, colaligns), and headers go through headerrow. As pitched, the 'hide secrets' claim fails: column width comes from the data, so it leaks the length of the longest value.

**Bad trip** — It leaks what it claims to hide. Each block bar is as wide as the padded column, so the width of the token column shows the length of the longest secret. The 'no cell text appears' test is also fragile: an empty cell, or a cell matching a header such as 'name', makes the check pass or fail for the wrong reason.

**Cheap check** — Render two censored tables that differ only in token length (8 vs 40 chars) and diff them. Any difference proves the length leaks.

### Wall Label: the table catalogues itself · cross-domain analogy

Borrow the registrar's tombstone label: accession number, medium and dimensions on a card under the object. Make linebelow a callable that draws a closing rule, then a deterministic caption built only from the colwidths and colaligns it receives. The convention it bends: a table that ends in a rule now ends in its own provenance. Rendered: `+------+-----+` / `Acc. T.2-6.5 · plaintext on terminal · 2 cols, aligned L/R · on permanent loan to stdout`. It ships as a `museum` entry in _table_formats and is listed in tabulate_formats. Test for test_regression.py: pass the custom TableFormat straight in as tablefmt and assert the label is byte-identical across two runs, and that an empty table still returns an empty string, so nothing is exhibited for an empty gallery.

Round 1 · Pitch #4 · Initial novelty 4 · Initial usefulness 3

**duplicate of #1**

Novelty 4 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — A callable linebelow receives only colwidths and colaligns, so the 'plaintext on terminal' caption content is made up. The caption also overruns the table width.

**Bad trip** — The caption line is far wider than the table, which breaks rectangular output and any every-line-same-width test. 'plaintext on terminal' is also invented: linebelow only receives colwidths and colaligns, not the format name or the output target.

**Cheap check** — Render a 2x2 museum table and assert max(len(l) for l in out.splitlines()) == len(out.splitlines()[0]).

## Integration

**Try to disprove Add a 'tearoff' table format whose bottom edge looks like a cut-here line**

Make tearoff's own claim fail first. Draft the format as specified and render a sweep: 1 to 4 columns, cell widths 0 to 12, every column alignment, with and without headers, plus one ANSI-colored cell and one CJK cell. Pass only if every non-empty output has exactly one line length, the bottom line matches ':8< - -:8< - :' for the spec 2x2 case, and an empty table returns ''. Also diff all existing formats on the same inputs against current output (zero bytes may change) and compare tabulate_formats before and after (it may differ only by 'tearoff'). Failure threshold: any one mismatched line length, any changed byte in an existing format, or any extra registry change kills the design as written. If only widths under 3 fail, clip the glyph to fit and run again.

**First step** — Commit only failing tests in test_output.py: the exact five-line 14-char tearoff string for tabulate([['fig', 3]], headers=['name', 'qty'], tablefmt='tearoff'), a parametrized equal-line-length assertion over cell widths 0 to 12 including a 1-char header and value, and an empty-table-returns-'' case. No implementation yet, so red proves the tests bite.

## Variant comparison

**Variant 2**

2 variants from 2 distinct pitches

Tests · `<venv>/bin/python -m pytest -q -x`

### 1. Add a 'tearoff' table format whose bottom edge looks like a cut-here line · Pitch #1

Add one new built-in style, 'tearoff', to the _table_formats registry in tabulate/__init__.py. Its bottom line is a callable linebelow that takes the column widths and fills each column with a plain-ASCII perforation (8< - -) between : joints. Wide tables that spill past the terminal then show a clear end marker. Nothing else changes: no new kwarg, so the frozen tabulate() signature and test_api.py stay as they are. Existing formats render exactly as before, and the existing callable-line support does all the work. Pure ASCII keeps the width math exact. The only side effect is that tabulate_formats, the sorted registry keys, gains the name 'tearoff', so any test that pins that list needs a deliberate update. The style stays out of multiline_formats for now. Example input: tabulate([['fig', 3]], headers=['name', 'qty'], tablefmt='tearoff'). Expected output is five lines: '.------.-----.', '| name | qty |', '|------|-----|', '| fig  |   3 |', ':8< - -:8< - :'. Each line is 14 characters. Test for test_output.py: assert that exact string, then assert every line matches the header line's length. Repeat with an empty table and expect an empty string.

Minimal inline change.

[Tests failed](variants/1/test.log) · [Patch](variants/1/patch.diff) · 2051 bytes

Fit · 3/5 · Matches proposal · no · Boundary crossing · none

**Cause of death** — Tests failed. The registry entry and callable linebelow match the plan, but test_tearoff fails. The patch renders 18-char lines ('| name   |   qty |'), not the promised 14-char ones, because MIN_PADDING=2 is added to header widths for every format except 'pretty' (tabulate/__init__.py:2293-2295). The run stopped at that first failure under -x, so the empty-table test and later tests never ran.

### 2. Tratteggio: a table format that draws missing cells as visible hatching · Pitch #3

Add one new built-in style, `tratteggio`, to the `_table_formats` registry in `tabulate/__init__.py`. It borrows the art conservator's habit of marking a repaired gap with fine vertical strokes, so the gap is obvious up close but the picture still reads as whole. The style is a normal 8-field TableFormat with pipe-style lines and padding of 1. The one difference is that its `datarow` is a callable. It receives the padded cells, column widths and alignments, and it replaces any cell that is entirely blank with `╎` strokes filling that cell's full inner width. Every other cell passes through unchanged. Headers and lines are left alone. Missing data shows up instead of looking like a quiet empty cell, and the columns stay lined up because `╎` is a single-width character. Fit: no new kwarg, so the frozen `tabulate()` signature and its test in `test_api.py` are untouched. No new dependencies. Existing formats render byte-for-byte the same. The `tabulate_formats` list gains exactly one sorted key, and any test that lists every format must be updated on purpose. It does not go in `multiline_formats`. Example input: `tabulate([['apple', 3], ['pear', None]], headers=['fruit', 'qty'], tablefmt='tratteggio')`. Expected result: the header and separator look like `pipe`, the apple row shows `3`, and the pear row's qty cell is solid `╎` strokes the same width as the column. Test for `test_output.py`: compare that call against a hard-coded expected string, then check that every output line has the same display width (via wcwidth when it is installed, otherwise `len`). Add a second case where a row has no blanks and must match `pipe` output exactly.

Minimal inline change.

[Tests passed](variants/2/test.log) · [Patch](variants/2/patch.diff) · 3144 bytes

Fit · 4/5 · Matches proposal · yes · Boundary crossing · none

**Winner** — tratteggio mirrors pipe, and _tratteggio_row fills blank cells with ╎ to the inner width (padded_widths-2). Rows without blanks match pipe, and 325 tests pass. Small gaps: the width check uses only len, not wcwidth, and the change also edits the CLI help list.
