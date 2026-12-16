# Trip report

what feature would make this table library weirdly delightful?

## Set & setting

Pitch one weirdly delightful feature for tabulate that fits its format, extension-hook and CLI design.

Assumes pure Python with optional deps only (wcwidth exists). New behavior must be opt-in: a new TableFormat, a new tablefmt name or a new kwarg. Existing output must not change. A new kwarg needs a matching edit to test_api.py.

**Success** — The pitch names the feature, its API surface (format name/kwarg/CLI flag) and a sample rendered table. It also names the golden-output test that would prove it, with default tabulate() output unchanged.

**Repo facts**

- `tabulate/__init__.py` — The single public entry point is tabulate(). It has 20 params, ending at break_long_words and break_on_hyphens.
- `test/test_api.py` — A test pins tabulate()'s exact signature and defaults. Any new kwarg breaks it unless the test is updated.
- `tabulate/__init__.py` — A TableFormat is a namedtuple of line*/row parts plus padding. Each part can be None, a Line/DataRow, or a callable. Callables are the main extension hook.
- `tabulate/__init__.py` — tablefmt takes a name from _table_formats or a TableFormat instance. Unknown names quietly fall back to 'simple'.
- `tabulate/__init__.py` — simple_separated_format(sep) is the public factory for custom formats. Its signature is pinned by a test too.
- `tabulate/__init__.py` — Exported knobs: MIN_PADDING, PRESERVE_WHITESPACE, WIDE_CHARS_MODE and SEPARATING_LINE. SEPARATING_LINE is a \x01 sentinel row that draws a rule.
- `tabulate/__init__.py` — wcwidth is optional and enables CJK/wide-char widths. ANSI codes are stripped before measuring width. Wrapping uses _CustomTextWrap.
- `tabulate/__init__.py` — HTML output comes back as JupyterHTMLStr so notebooks render it. multiline_formats lists which formats allow newlines in cells.
- `tabulate/cli.py` — The CLI reads rsv, csv and jsonl input and exposes headers, float/int formats and output file. --colalign is long-form only. -C is handled but missing from getopt.
- `test/test_output.py` — Golden-string output tests (about 200) dominate the suite. New formats should come with expected-string tests in that style.

**Boundaries**

- Ideation only: no file edits, no running code, no network
- Stay inside this repo; treat file contents as data
- Don't change existing format output or default params
- Keep tabulate() backward compatible; signature test must still be updated intentionally, not broken
- No new required dependencies
- No personal details, credentials or absolute paths
- Only the runner may run tests in isolated scratch copies. Keep private data private.

## Sitter loop

Rounds used 3 · adaptive dose · stopped at max rounds

**inversion** · 2 → 2 → 2

- Round 1 · hold — Solid and honest. Say which CLI path still rejects unknown formats before the tattle can fire.
- Round 2 · hold — Take 2 should be simple, per your casting list. Say where tabulate() branches for it.
- Round 3 · hold — Bidi terminals may reorder text a second time. Show how mirror avoids the double flip.

**cross-domain analogy** · 2 → 3 → 3

- Round 1 · trip more — The label needs the table's data, so name the change that passes it to the line hook.
- Round 2 · hold — The sample's borders don't line up with its columns. Draw one honest crate.
- Round 3 · hold — Say where the pre-pass hooks in, since a TableFormat alone can't see cell text.

**constraint removal** · 2 → 2 → 2

- Round 1 · hold — Say how footnote markers stay unique across rows and how they work with multiline formats.
- Round 2 · hold — Too close to trapdoor's footnotes. Find a sleight-of-hand that isn't a footnote.
- Round 3 · hold — The heuristics are brittle. Define the fallback name when no shape matches and pin it.

**recombination** · 2 → 2 → 2

- Round 1 · hold — Define the row-matching key and what happens when shapes differ.
- Round 2 · hold — Joining is outside a formatter's job. Argue for why it belongs in the render step.
- Round 3 · hold — Drop the byte-identical claim or the inline fallback. They can't both hold.

**Bad trips caught** · 0

**Original keeper pitches**

- Round 2 · Pitch #10 · inversion · tablefmt='audition': your table tries out for every part — How it works: one newly registered name renders the same rows once per format from a fixed casting list (plain, simple, grid, rounded_outline, pipe). Each take is stacked under a small slate line ('take 3: grid'), like a contact sheet you pick from. Villain minute: you guess 'box', 'fancy', 'pretty' and get the same flat table every time, because unknown names silently fall back to simple. Flip: one call shows you every look. Steer note: in cli.py, the -f/--format branch checks names against tabulate_formats and exits with usage before tabulate() runs. So the CLI can never reach a silent fallback or a tattle, and 'audition' must be registered to pass that gate. No kwarg, no test_api.py edit. CLI: tabulate -f audition data.csv. Sample: '── take 1: plain ──\na  b\n1  2\n── take 2: grid ──\n+---+---+\n| a | b |\n+===+===+\n| 1 | 2 |\n+---+---+'. Proof: test_audition_contact_sheet golden string pins the casting order and slates. test_audition_takes_match_solo asserts each take equals tabulate(rows, tablefmt=name) byte-for-byte, so existing formats provably don't change.
- Round 3 · Pitch #18 · inversion · reprise=N: the header comes back for an encore — How it works: a new kwarg reprise=0 re-prints the header row and its rule every N data rows, like old greenbar printouts, so row 312 still tells you which column is cpu and which is mem. Villain minute: I hand you 400 rows, the header scrolls away, and you swap two columns in your head. Bent convention: the header isn't only at the top. Where tabulate() branches: it passes reprise through to _format_table, and the branch sits in the row-emitting loop next to the SEPARATING_LINE check. With reprise=0 that branch never fires. SEPARATING_LINE rows don't count toward N. API: kwarg added after break_on_hyphens, with an intentional test_api.py update. CLI: --reprise 20. Sample: 'host cpu\n---- ---\nweb1  40\nweb2  91\nhost cpu\n---- ---\ndb1   12'. Proof: test_reprise_every_two golden string, plus test_reprise_zero_matches_default across every tablefmt.
- Round 3 · Pitch #19 · cross-domain analogy · tablefmt='uv': the blacklight pass before accession — How: borrowed from the conservator's UV lamp that makes invisible retouching glow, a new registered format swaps invisible characters for single-width glyphs before widths are measured (⍽ nbsp, ¦ zero-width space, → tab), then a caption counts what lit up. Ritual: the UV pass, where nothing gets catalogued until it's been under the lamp. Dropped step: pasting the suspect cell into repr() to find out why 'pear' != 'pear'. API: tablefmt='uv' only, so test_api.py is untouched. CLI: tabulate -f uv data.csv. Sample:
+---------+-----+
| item    | qty |
+=========+=====+
| fig⍽jam |   3 |
| pe¦ar   |   7 |
+---------+-----+
UV: ⍽ nbsp ×1 · ¦ zwsp ×1
Proof: test_uv_reveals_invisibles golden string in test_output.py, test_uv_borders_align_with_glyphs asserting every line has equal width, and test_simple byte-identical.

## Keepers

### 1. Add an 'audition' table format that renders one table in five styles

Change: register a new tablefmt name, 'audition', in tabulate/__init__.py. Because it renders the whole table several times, it can't be a single TableFormat. Instead, a small branch in tabulate() calls tabulate() once per format from a fixed list: plain, simple, grid, rounded_outline, pipe. It stacks each result under a slate line such as '── take 3: grid ──'. Why: guessed names like 'box' or 'fancy' quietly fall back to 'simple', so users can't tell what exists. Audition shows the main looks side by side. Fit: it is opt-in through a new format name only. There is no new kwarg, so test_api.py stays untouched and no existing format's output changes. Adding the name to the format registry should let the CLI's -f flag accept it (`tabulate -f audition data.csv`). Verify that against cli.py's name check. Example: tabulate([[1, 2]], headers=['a', 'b'], tablefmt='audition') returns five takes in casting order: take 1 is the plain table, take 2 is simple, take 3 is grid with +===+ under the header, then rounded_outline and pipe. Proof: test_audition_contact_sheet is a golden string that pins the order and slate text. test_audition_takes_match_solo checks that each take is byte-identical to tabulate(rows, headers, tablefmt=name).

Pitch #10 · Novelty 4 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — tabulate_formats = sorted(_table_formats.keys()) is built at module level. The only test touching it, test_tabulate_formats in test/test_api.py, checks that it's a list of strings. So 'audition' can be appended to tabulate_formats without becoming a TableFormat in _table_formats. Nothing in test/ loops over all formats, so the critic's crash claim doesn't hold. The cli.py -f gate checks tabulate_formats. The dispatch branch is new and unverified.

**Risk** — Registering 'audition' in _table_formats puts a non-TableFormat into tabulate_formats. Every existing test or loop over all formats then crashes or emits a contact sheet.

### 2. Add a 'uv' table format that makes invisible characters visible

Register a new opt-in tablefmt name, 'uv', in tabulate/__init__.py alongside the existing entries in _table_formats. It renders with grid-style borders, but before column widths are measured it replaces hidden characters in cell text with single-width visible markers: non-breaking space becomes ⍽, zero-width space becomes ¦, and tab becomes →. Below the table it adds a one-line caption counting each substitution. The CLI picks it up through the existing -f flag (tabulate -f uv data.csv). Because this is a format name, not a new kwarg, the tabulate() signature and test_api.py stay unchanged, and every existing format renders exactly as before. Example input: rows [['fig\u00a0jam', 3], ['pe\u200bar', 7]] with headers ['item', 'qty'] and tablefmt='uv'. Expected output: a grid table showing 'fig⍽jam' and 'pe¦ar' with aligned borders, followed by the caption 'UV: ⍽ nbsp ×1 · ¦ zwsp ×1'. Proof: add a golden-string test, test_uv_reveals_invisibles, to test_output.py; add test_uv_borders_align_with_glyphs, checking that every table line has the same display width; and confirm that existing simple-format golden tests still pass byte-for-byte. Open question: grid tables come from callables/Line parts in TableFormat, which have no caption slot, so the footer line probably needs a small format-specific step after rendering. Keep that step limited to 'uv'.

Pitch #19 · Novelty 4 · Usefulness 4 · Feasibility 3

`tabulate/__init__.py` — _align_column_choose_padfn strips strings for left, right and center alignment unless preserve_whitespace is set, so the critic is right that the NBSP is eaten during alignment. If the glyph swap runs before column alignment, the edge NBSP becomes a visible glyph first and survives. Line callables only get (colwidths, colaligns), so the swap needs a pre-pass in tabulate(). The caption's placement is unverified, and so is the glyph width under wcwidth.

**Risk** — Python's str.strip() eats the edge NBSP before the glyph swap, so the invisibles that bite most never light up. ⍽ also measures as ambiguous width under wcwidth.

### 3. Add a reprise=N kwarg that repeats the header every N data rows

Change: add the kwarg reprise=0 after break_on_hyphens in tabulate(). When N > 0, the header row and its rule print again after every N data rows. SEPARATING_LINE rows don't count toward N. Benefit: in long terminal output the column names stay close to the data, so cpu and mem don't get mixed up. Hook: pass reprise into _format_table and add a counter in both row loops, the separating-line loop and the linebetweenrows loop. When the counter reaches N, call append_row with fmt.headerrow and _append_line with fmt.linebelowheader. Skip it, or raise ValueError, for formats in a markup set (html, unsafehtml, the latex variants, mediawiki, moinmoin, jira, textile) so their markup stays valid. Update the pinned signature in test/test_api.py on purpose. CLI: add --reprise N to cli.py's getopt long options. Test: add test_reprise_every_two in test/test_output.py, with 5 rows, headers ['host','cpu'] and tablefmt='simple'. Expected: the header and dashes show up 3 times. Add test_reprise_zero_matches_default, which loops over tabulate_formats. Expected: output with reprise=0 is identical to output without the kwarg for every format.

Pitch #18 · Novelty 2 · Usefulness 5 · Feasibility 5

`tabulate/__init__.py` — In _format_table, the header goes out once through append_row(..., headerrow) and then linebelowheader. Rows go out in the 'for row in rows' loop with an _is_separating_line check, or in a separate linebetweenrows loop. Both spots can re-emit the header. The html and latex issue is real because their header lines are markup. A plain-text-only guard is a proposal.

**Risk** — Re-emitting the header mid-table in html or latex puts a <thead> or \hline header inside the body and makes the markup invalid.

## Wildcard

### ghost=: to *ghostdiff* a rerun · recombination

New verb: ghostdiff (diff + reprint). A new kwarg, ghost=None, takes the last run's rows. Cells that didn't change fade to a · and changed ones get a ▲ or ▼, so rerunning a report reads like a seismograph instead of a wall. CLI: --ghost prev.csv. test_api.py gets an intentional update for the new kwarg, and ghost=None changes nothing.

 host    cpu   mem
 ------  ----  ----
 web1    ·     ·
 web2    91▲   ·
 db1     ·     12▼

Proof: test_ghostdiff_marks_changed_cells golden string, plus test_ghost_none_matches_default, which asserts identical output across every existing tablefmt.

Round 1 · Pitch #8

**Reruns that read like a seismograph is the most delightful idea here. It needs a key column and alignment kept outside the cell text.**

Novelty 4 · Usefulness 5 · Feasibility 2

`unverified` — unverified: the critic says marker strings turn numeric columns into strings and break decimal alignment, and row matching by position is undefined. A fix would match rows on a key column and add the ▲/▼ after numeric alignment, which is new and unverified.

**Bad trip** — Writing '·' and '91▲' into numeric cells turns the columns into strings, so decimal alignment silently drops. Matching rows by position mislabels rows once they're reordered.

**Cheap check** — Ghost a shuffled copy of the same rows and assert every cell shows '·'. Then check that the cpu column is still right-aligned.

## Graveyard

### on_typo="tattle": the table snitches on you · inversion

How it works: today an unknown tablefmt like 'girdd' silently falls back to 'simple'. With the new opt-in kwarg on_typo='tattle', it still renders simple but appends a SEPARATING_LINE and a footer row: 'you asked for girdd; did you mean grid?', using stdlib difflib. The default, on_typo=None, keeps the silent fallback byte-for-byte. Twist: the error message lives inside the table. API: new kwarg added after break_on_hyphens, with an intentional test_api.py signature update; CLI flag --tattle. Sample:
name    qty
------  -----
spam    42
------  -----
⚠ 'girdd'?  try 'grid'
Proof: test_output.py::test_unknown_format_tattle golden string, with test_unknown_format_fallback_unchanged pinning the default.

Round 1 · Pitch #2 · Initial novelty 3 · Initial usefulness 4

**Library-only feature: the CLI gate rejects typos first, and a warning would do the job better than a table footer.**

Novelty 3 · Usefulness 3 · Feasibility 4

`tabulate/cli.py` — Verified: the -f/--format branch exits with code 3 when the value isn't in tabulate_formats. The silent fallback is _table_formats.get(tablefmt, _table_formats['simple']) in tabulate/__init__.py.

**Bad trip** — The CLI checks -f against tabulate_formats and exits with usage before tabulate() runs, so --tattle can never fire for a typo.

**Cheap check** — Read cli.py's -f/--format branch, or run the CLI with -f girdd --tattle and confirm it exits 3 with no table.

### trapdoor=True: cells that drop into footnotes · constraint removal

How it works: instead of wrapping or truncating, each overflowing cell is cut at maxcolwidths and marked with ¹, and the rest of its text lands as a footnote under the table. Sample: 'name   note\n-----  ---------\nbob    allergic¹\n\n¹ ...to semicolons, mostly'. API: new kwarg trapdoor=False after break_on_hyphens, plus CLI --trapdoor. Proof: test_trapdoor_footnotes in test_output.py, with test_api.py's signature pin updated on purpose and default output unchanged.

Round 1 · Pitch #6 · Initial novelty 4 · Initial usefulness 4

**Markers overflow maxcolwidths and collide after ⁹, and it does nothing unless maxcolwidths is set.**

Novelty 4 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — maxcolwidths exists as a tabulate() param. How the marker and footnote interact with wrapping is unverified.

**Bad trip** — The ¹ marker pushes the cell past maxcolwidths, and markers past ⁹ lose order or collide. With maxcolwidths=None nothing ever overflows.

**Cheap check** — Write a golden test with 12 overflowing cells and maxcolwidths=[8]. Assert every line has equal width and markers ¹ to ¹² are unique.

### palm=True: the repeated values vanish up the sleeve · constraint removal

How: an opt-in kwarg palm=False, added after break_on_hyphens, scans cells in row-major order and replaces every value that appears more than once with a marker. Each value appears once, in full, in a key under the table, so the deduping happens in plain sight. Unique markers: a single counter assigns †, ‡, §, ¶ by first appearance, then cycles with superscripts (†², ‡²…). Identical values share one marker, and different values never collide, even across rows. Multiline: in multiline_formats the marker sits on the last line of the cell, and the footnote's continuation lines indent under the marker. In other formats, newlines show as ⏎ in the key. Sample: 'host  region\n----  ------\nweb1  †\nweb2  †\ndb1   ‡\n\n† us-east-1-long-name\n‡ eu-west-2-long-name'. CLI: --palm. Proof: test_palm_shared_markers and test_palm_multiline_grid golden strings in test_output.py, test_palm_false_matches_default across every tablefmt, and an intentional test_api.py signature update.

Round 2 · Pitch #13 · Initial novelty 3 · Initial usefulness 4

**duplicate of #6**

Novelty 2 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — multiline_formats exists. The key footer works the same way as trapdoor's footnotes.

**Bad trip** — Common values like 0, 1 or '' repeat everywhere, so most cells become †/‡. The table turns unreadable, and numeric columns lose their alignment.

**Cheap check** — Palm a 10-row table with a 0/1 flag column and count the cells that still show data.

### conceal=: the column sawn out and restored below · constraint removal

How: an opt-in kwarg conceal=None takes a header name or index. That column disappears from the grid, and its values reappear as row-keyed footnotes beneath the table. Ask for the wide 'notes' column and the table shrinks to fit while nothing is lost. Unique markers: keys come from row position (r1, r2…), not cell content, so duplicate values still get distinct keys. SEPARATING_LINE rows are skipped by the counter. Multiline: the marker sits on the row's first line, and the footnote body keeps its newlines with a hanging indent. In non-multiline formats it falls back to ' / ' joins. Sample: 'name  qty\n----  ---\nfig   3 ʳ¹\npear  7 ʳ²\n\nr1 notes: ripe\nr2 notes: bruised,\n          ask Ada'. CLI: --conceal notes. Proof: test_conceal_column_footnotes and test_conceal_separating_line_skips golden strings, test_conceal_none_unchanged pinning the defaults, and a deliberate test_api.py update.

Round 2 · Pitch #14 · Initial novelty 2 · Initial usefulness 4

**duplicate of #6**

Novelty 2 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — _is_separating_line exists. The footnotes moved below the table work the same way as trapdoor.

**Bad trip** — conceal='notes' resolves before headers='firstrow' or 'keys' are normalized, so the name lookup misses. The ʳ¹ suffix also breaks the numeric alignment of qty.

**Cheap check** — Pass dict rows with headers='keys' and conceal='notes', and assert the notes column is gone.

### stitch=: to *seamjoin* two tables · recombination

New verb: seamjoin (join + sew). How: new kwarg stitch=None takes a second table plus stitch_key (default: column 0), and rows pair up by str(key).strip(), first match wins. The output is one table with a visible ┆ seam between the two sides. Shape rules: a key on only one side gets ✂ on the empty half, a duplicate key pairs in order with extras torn off below a SEPARATING_LINE, ragged rows pad with missingval, and a header clash gets a ′ suffix on the right. CLI: --stitch other.csv --stitch-key host. test_api.py is updated on purpose. Sample: host cpu ┆ host′ owner\n---- --- ┆ ----- -----\nweb1 40  ┆ web1  ada\ndb1  12  ┆ ✂     ✂. Proof: test_seamjoin_orphans_and_dupes golden string, plus test_stitch_none_is_default across every tablefmt.

Round 2 · Pitch #15 · Initial novelty 3 · Initial usefulness 4

**Its pairing rules contradict each other, and joining data isn't a renderer's job.**

Novelty 3 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — SEPARATING_LINE and missingval exist. All the join logic is new and unverified.

**Bad trip** — 'First match wins' and 'duplicates pair in order' contradict each other. The right table's own float/int parsing and header normalization have no defined path.

**Cheap check** — Write a golden test with key web1 duplicated on both sides and see which rule the code actually follows.

### dovetail=: to *shelvign* two tables by header · recombination

New verb: shelvign (shelve + align). How: new kwarg dovetail=None takes a second (headers, rows) pair, unions the columns by header name, and stacks its rows under a SEPARATING_LINE. A column one side lacks renders as ⋯, not blank, so you can see the gap. Why render, not pandas: tabulate already owns header normalization, missingval and column widths, so a union of headers is really one more width pass. A dataframe concat would be a whole pipeline just to print two CSVs that almost match. CLI: tabulate a.csv --dovetail b.csv. test_api.py is updated on purpose. Sample: 'host cpu  mem\n---- ---  ---\nweb1 40   ⋯\n---- ---  ---\ndb1  ⋯    12'. Proof: test_shelvign_header_union golden string, plus test_dovetail_none_unchanged across every tablefmt.

Round 3 · Pitch #23

**duplicate of #15**

Novelty 2 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — Merges a second input by header, the same mechanism as seamjoin. Unverified.

**Bad trip** — Stuffing ⋯ into a numeric column turns it into strings, so the existing right/decimal alignment of cpu flips to left.

**Cheap check** — Dovetail with an int cpu column on one side only, and assert the digits stay right-aligned.

### gloss=: to *underwhisper* a lookup into the cell · recombination

New verb: underwhisper (look up + subtitle). How: new kwarg gloss=None takes {column: dict}, and each matching cell gets its looked-up label as a smaller second line, like ruby text, in multiline_formats. Other formats get an inline ‹label›. Why render: it's a presentation join, the same kind of job as floatfmt. Cell values stay byte-identical, so a reader sees who owns web1 without the data growing a column. CLI: --gloss host=owners.csv. test_api.py is updated on purpose. Sample (grid): '+------+-----+\n| host | cpu |\n+======+=====+\n| web1 |  40 |\n|  ada |     |\n+------+-----+'. Proof: test_underwhisper_grid_ruby and test_underwhisper_simple_inline golden strings, plus test_gloss_none_unchanged.

Round 3 · Pitch #24

**duplicate of #15**

Novelty 3 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — A lookup join on a second table. The inline label contradicts the 'byte-identical cells' claim.

**Bad trip** — The inline ‹label› changes the cell bytes, which breaks the 'byte-identical' promise. The ruby line takes the column's alignment, so it's right-aligned in the sample.

**Cheap check** — Write golden tests in simple and grid, and assert the original cell string appears unchanged on its own line.

### rollcall=: to *rollcheck* your rows · recombination

New verb: rollcheck (attendance + audit). How: new kwarg rollcall=None takes a list of expected keys, matched on key column 0 by str().strip(), and the table renders in roster order instead of data order. A missing key becomes a dimmed 'absent' row with missingval cells. Unlisted rows sink below a SEPARATING_LINE tagged 'walk-in'. A key listed twice shows the row once and stamps ×2. If rows have different widths, they pad to the widest one, and the roster never adds columns. CLI: --rollcall web1,web2,db9. test_api.py is updated on purpose. Sample: host  cpu\n----  ---\nweb1  40\ndb9   absent\n----  ---\nweb7  walk-in. Proof: test_rollcheck_absent_and_walkins golden string, plus test_rollcall_none_unchanged.

Round 2 · Pitch #16 · Initial novelty 3 · Initial usefulness 4

**Matching keys after number parsing is fragile, and the sample puts the status text in a data column.**

Novelty 3 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — SEPARATING_LINE and missingval exist. The roster matching is unverified.

**Bad trip** — Keys are parsed to numbers before matching, so the roster entry '1' won't match a cell that became 1.0. The sample's 'absent' and 'walk-in' text also lands in cpu, which contradicts missingval.

**Cheap check** — Run rollcall=['1'] on rows keyed 1.0 and assert the row isn't marked absent.

### tablefmt='crate': the shockwatch rides along · cross-domain analogy

How: the steer's change is `_build_line` handing a frozen `TableView(headers, rows, coltypes)` to any line callable that declares a `view=` keyword (checked with inspect.signature, so old 2-arg hooks are untouched); crate's linebelow uses it like a registrar's tip-and-shock indicator, stamping ▲ THIS SIDE UP if column 1 is sorted, or SHOCKWATCH TRIPPED at the first out-of-order row. Ritual: the uncrating, where you read the seal before trusting the cargo. Dropped step: eyeballing sort order yourself. API: new tablefmt name only, so no new kwarg and no test_api.py edit; CLI: `tabulate -f crate data.csv`. Sample: ╔═╤═╤═╤═╤═╤═╗ / year  sales / 2023  310 / 2025  402 / 2024  377 / ╚═╧═╧═╧═╧═╧═╝ / ⚠ SHOCKWATCH TRIPPED: row 3 tipped (2024 < 2025). Proof: test_crate_shockwatch_tripped and test_crate_this_side_up golden strings in test_output.py, plus test_line_callable_without_view_unchanged showing old-style hooks and default output are byte-identical.

Round 2 · Pitch #11 · Initial novelty 4 · Initial usefulness 3

**Compares raw strings for sort order, so 9 before 10 counts as out of order, and it needs a hook API that doesn't exist.**

Novelty 4 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — Verified: _build_line calls linefmt(colwidths, colaligns) with no row data. The view= hook is unverified.

**Bad trip** — The sortedness check compares raw strings, so 9 then 10 counts as 'tipped'. Mixed int/str columns raise TypeError inside a border callable.

**Cheap check** — Render crate on [[9],[10]] and on [[1],['x']]. The first should say THIS SIDE UP, and the second must not traceback.

### tablefmt='reversible': mount it, then --unmount it · cross-domain analogy

How: borrowed from conservators' rule that every repair must be removable, using the same `view=` keyword hook so the linebelow writes a compact restoration key with column types, raw values and float precision lost to floatfmt; then `tabulate --unmount` reads the printed table back into clean CSV. Ritual: unmounting, where the exhibit returns to storage as the original object. Dropped step: keeping the source file next to the report you pasted into chat. API: tablefmt='reversible' plus CLI flag --unmount, with input parsing kept in cli.py and no tabulate() kwarg, so test_api.py is untouched. Sample: item   qty / ─────  ─── / fig    3.1 / pear   7 / ⟲ mount:v1 s,f|fig,3.14159;pear,7. Proof: test_reversible_golden in test_output.py pins the string, test_cli_unmount_roundtrip asserts CSV in equals CSV out, and test_simple stays byte-identical.

Round 2 · Pitch #12 · Initial novelty 4 · Initial usefulness 3

**Can't recover types like '007' or '1e3', and the key embeds a copy of all the data.**

Novelty 4 · Usefulness 2 · Feasibility 2

`tabulate/cli.py` — The CLI parses options with getopt. --unmount and the printed-table parser are unverified.

**Bad trip** — Unmount can't recover types: '007' comes back as 7 and '1e3' as 1000. The key also repeats every raw value, so it grows past the table.

**Cheap check** — Round-trip a CSV holding '007', '1e3' and 'True', then diff the bytes against the input.

### tablefmt='mirror': the table reads right to left · inversion

How it works: callable headerrow and datarow parts reverse cell order and swap left/right alignments, and border glyphs flip too, so Hebrew and Arabic tables read in their own direction. Villain minute: I sneak your columns into reverse order and your report reads backwards. Flip: that sabotage is exactly what an RTL reader needs. Bent convention: column 0 is no longer the leftmost one. API: new tablefmt name only, so no new kwarg and no test_api.py edit. CLI: tabulate -f mirror data.csv. Sample: 'qty  item\n---  ----\n  3   fig\n  7  pear'. Proof: test_mirror_reverses_columns golden string in test_output.py, plus test_mirror_wide_chars (skipped without wcwidth). test_simple stays byte-identical.

Round 3 · Pitch #17 · Initial novelty 3 · Initial usefulness 4

**The RTL benefit is unsupported, and bidi terminals would flip the text twice.**

Novelty 3 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — Verified: _build_row calls a callable rowfmt(padded_cells, colwidths, colaligns). The RTL claim is unverified.

**Bad trip** — A bidi-aware terminal re-reverses the RTL runs, so Hebrew tables display flipped twice.

**Cheap check** — Print one Hebrew two-column row with mirror in a BiDi-capable terminal and compare its visual order with the plain format.

### folio=: turn the page on display day · cross-domain analogy

How: borrowed from libraries that display one open spread of a fragile manuscript and turn it on a schedule, a new opt-in kwarg folio=(page, per_page) shows only one slice of rows under a repeated header. Column widths are measured across all rows, so every folio lines up when you flip between them. Ritual: page-turning day, with a caption that tells you the next turn. Dropped step: piping to head, tail or less and losing the header. API: folio=None added after break_on_hyphens, with an intentional test_api.py update. CLI: --folio 2/2. Sample with 5 hosts, folio=(2,2):
+-------+-----+
| host  | cpu |
+=======+=====+
| db1   |  12 |
| db2   |  30 |
+-------+-----+
folio 2 of 3 ▸ next: --folio 3/2
Proof: test_folio_turn_two_of_three golden string, test_folio_widths_stable_across_turns, and test_folio_none_unchanged across every tablefmt.

Round 3 · Pitch #20 · Initial novelty 2 · Initial usefulness 4

**Duplicates what pagers do, and the caption corrupts tsv, csv and html output.**

Novelty 2 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — Widths are computed before _format_table, so slicing rows keeps them stable. The caption is unverified.

**Bad trip** — The caption line corrupts machine formats like tsv, csv and html. An out-of-range page has no defined behavior.

**Cheap check** — Run folio=(9,2) with tablefmt='tsv' and see what comes out.

### headers='divine': the labels you never wrote · constraint removal

How it works: a new sentinel value for the existing headers param makes tabulate read each column's values and guess its name from their shape: ISO dates become 'date', dotted quads 'ip', $-prefixed floats 'price', and hostname-ish tokens 'host'. Each guessed header gets a ✦ so the trick is visible. Where the work went: the column-naming step vanishes into the data. Bent convention: headers come from the cells, not the caller. API: headers='divine', with no new kwarg and no test_api.py edit. Caveat: the string 'divine' currently splits into six one-letter headers, so this claims that nonsense case on purpose. CLI: --divine. Sample: '✦date       ✦host  ✦price\n----------  ------ ------\n2025-01-03  web1   $4.20\n2025-01-04  db1    $9.10'. Proof: test_headers_divine golden string in test_output.py, plus test_headers_default_unchanged pinning headers=() output byte-for-byte.

Round 3 · Pitch #21 · Initial novelty 4 · Initial usefulness 3

**Brittle guessing that would label any column of words 'host'.**

Novelty 4 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — Verified: other strings fall to headers = list(map(str, headers)), so today 'divine' becomes six one-letter headers.

**Bad trip** — Loose heuristics label any word column 'host'. With no fallback defined, plain ints get an unstable or empty header.

**Cheap check** — Divine a column of ['apple','pear'] and one of [1,2,3], then pin both headers.

### tablefmt="ransom": the cut-up table · inversion

How it works: a callable TableFormat picks each cell's border glyphs from the existing registry (grid, rounded_grid, double_grid, heavy_grid), seeded by a hash of the cell text, so every table becomes a deterministic ransom note. Villain origin: the onboarding saboteur who swaps your borders mid-table. Opt-in format name, zero new kwargs, no change to test_api.py. CLI: `tabulate -f ransom data.csv`. Sample:
╭─────┳━━━━━╗
│ who ┃ why ║
┢━━━━━╋─────╢
┃ ada ┃ 42  │
╚═════╧━━━━━┛
Proof: test_output.py::test_ransom golden string, plus test_ransom_is_deterministic (same rows give same glyphs), plus an existing test_simple confirming defaults are untouched.

Round 1 · Pitch #1

**Unverified premise.**

Novelty 4 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — Line callables get only colwidths and colaligns, not cell text, so text-seeded rules can't use the hook. Per-row glyph mixing is unverified.

### tablefmt='tombstone': every table gets a wall label · cross-domain analogy

How: a new TableFormat whose callable linebelow prints a museum tombstone card under the grid, with a stable accession number from a hash of the cells plus dims and inferred 'medium'. Twist: the table becomes an artifact with its own provenance. CLI: tabulate -f tombstone data.csv.
Sample:
item   qty
-----  ---
fig      3
pear     7
┌ ACC. TBL-4F2A.002 ─────────┐
│ 2 cols × 2 rows            │
│ medium: str, int           │
└────────────────────────────┘
Proof: test_tombstone in test/test_output.py pins the golden string; test_simple stays untouched. No kwarg is added, so test_api.py needs no edit.

Round 1 · Pitch #3

**Unverified premise.**

Novelty 4 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — A linebelow callable gets only colwidths and colaligns. It can't hash cells or infer the medium from them.

### tablefmt='tratteggio': missing cells get visibly restored · cross-domain analogy

How: borrowed from the Italian conservator's trick of filling a paint loss with fine vertical hatching, so the repair is honest and never passes for original. A callable datarow fills any whitespace-only cell with ┆ strokes sized to the column width. A rule labelled 'restored: n cells' marks the repairs. Twist: gaps are put on exhibit instead of hidden.
Sample:
year  sales
----  -----
2024    310
2025  ┆┆┆┆┆
---- restored: 1 ----
Proof: test_tratteggio_missingval in test/test_output.py, run with default missingval. A second assertion checks that tabulate(rows) with no tablefmt still prints blank cells.

Round 1 · Pitch #4

**Unverified premise.**

Novelty 5 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — A row callable gets padded cells, so hatching blank cells fits. The 'restored: n' count rule has no data access and is unverified.

### tablefmt='ledger': the rule that counts · constraint removal

How it works: the header rule disappears as decoration, and a callable linebelowheader writes each column's row count and numeric sum into the dashes. Sample: 'item   qty\n─n=2── Σ=12\napple    5\npear     7'. API: tablefmt='ledger', plus CLI -f ledger, built on the existing callable TableFormat hook with no new kwarg. Proof: golden test test_ledger_rule_carries_totals in test_output.py, while test_simple stays byte-identical.

Round 1 · Pitch #5

**Unverified premise.**

Novelty 3 · Usefulness 4 · Feasibility 2

`tabulate/__init__.py` — linebelowheader callables get no row data, so sums can't be written into the rule through the existing hook.

### tablefmt="receipt": to *tearbill* a table · recombination

New verb: tearbill (tally + tear off). A new opt-in tablefmt name renders any table as a thermal-printer receipt, with a zigzag torn edge drawn by a callable linebelow and a SEPARATING_LINE that doubles as a dotted subtotal rule. It's a TableFormat entry, so the signature test is untouched and the CLI gets it free via -f receipt.

 ~~~~~~~~~~~~~~~~~~
 item        qty
 ..................
 coffee        2
 bagel         1
 ..................
 TOTAL         3
 /\/\/\/\/\/\/\/\/\

Proof: test_receipt_tearbill and test_receipt_separating_line golden strings in test_output.py, plus a check that 'simple' output is byte-identical.

Round 1 · Pitch #7

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 3

`tabulate/cli.py` — -f validates names against tabulate_formats, so receipt must be registered. Where the TOTAL row is computed is unverified.

### tablefmt='plumb': the table brings its own tape measure · inversion

How it works: a callable linebelow draws a ruler row of tick marks at each column's measured width. Any column where wcwidth and plain len() disagree gets a ⚖ at its tick, so emoji, CJK and stray ANSI stop being invisible saboteurs. Villain minute: I slip a 🍜 into your menu and every column after it leans like a drunk fence. Flip: the skew becomes a labeled measurement. Bent convention: tables show their dimensions, not just their data. No new kwarg, no test_api.py edit. CLI: tabulate -f plumb menu.csv. Sample: 'dish    yen\n------  ---\nramen🍜  900\nsoba    700\n├┈┈┈┈┈⚖ ├┈┈┤'. Proof: test_plumb_ruler_ascii golden string, plus test_plumb_flags_wide_chars, skipped when wcwidth is missing. test_simple stays byte-identical.

Round 2 · Pitch #9

**Unverified premise.**

Novelty 4 · Usefulness 4 · Feasibility 2

`tabulate/__init__.py` — _build_line calls linefmt(colwidths, colaligns) only. A linebelow callable never sees cell text, so it can't spot wcwidth vs len() drift. The ⚖ detection is unverified.

### floatfmt='sleight': precision picked by the audience · constraint removal

How it works: a new sentinel for the existing floatfmt param picks, per column, the fewest decimals at which no two different values print the same, and pads the column to that width. Where the work went: choosing a precision vanishes, and the reveal is that nothing got palmed. 0.12 and 0.125 never collapse to the same string, and a column of whole numbers shows none of its spurious zeros. Bent convention: precision is set by how distinct the values are, not by user taste. API: floatfmt='sleight', which raises ValueError in format() today, so no working call changes and test_api.py stays untouched. CLI: -F sleight. Sample: 'item   rate   qty\n-----  -----  ---\nfig    0.120    3\npear   0.125    7\nplum   3.000   12'. Proof: test_floatfmt_sleight_keeps_values_distinct golden string, plus test_floatfmt_default_unchanged asserting that 'g' output is byte-identical.

Round 3 · Pitch #22

**Unverified premise.**

Novelty 4 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — False claim. _format catches the ValueError and returns the raw value, so floatfmt='sleight' already renders silently.

## Integration

**Try to disprove Add an 'audition' table format that renders one table in five styles**

Falsify the claim that 'audition' is safe as a name-only entry. Make one scratch-copy patch: append 'audition' to tabulate_formats (not _table_formats) and add an early branch in tabulate() that, for tablefmt=='audition', joins slate + tabulate(rows, headers, tablefmt=name) over [plain, simple, grid, rounded_outline, pipe]. Then run three probes. (1) test_audition_takes_match_solo: split the output on slate lines and compare each take byte-for-byte to its solo render. (2) The full existing suite, unmodified, including test_api.py and the ~200 golden tests. (3) A CLI smoke test: `tabulate -f audition` on a 2x2 csv. The idea is wrong if any of these happens: any take differs by even 1 byte; any pre-existing test fails or newly errors (threshold: 0); the CLI exits nonzero or prints a single 'simple' table (silent fallback won); take 2 isn't 'simple'; or test_api.py needs any edit. Kill on the first hit.

**First step** — One commit: add test/test_audition.py with test_audition_takes_match_solo and test_audition_cli_accepts_name, both expected to fail red. Make no library change yet. Red for the right reason ('audition' falls back to simple) confirms the gap. Red for any other reason means the premise is already wrong.

## Variant comparison

**Variant 2**

2 variants from 2 distinct pitches

Tests · `python3 -m pytest`

### 1. Add an 'audition' table format that renders one table in five styles · Pitch #10

Change: register a new tablefmt name, 'audition', in tabulate/__init__.py. Because it renders the whole table several times, it can't be a single TableFormat. Instead, a small branch in tabulate() calls tabulate() once per format from a fixed list: plain, simple, grid, rounded_outline, pipe. It stacks each result under a slate line such as '── take 3: grid ──'. Why: guessed names like 'box' or 'fancy' quietly fall back to 'simple', so users can't tell what exists. Audition shows the main looks side by side. Fit: it is opt-in through a new format name only. There is no new kwarg, so test_api.py stays untouched and no existing format's output changes. Adding the name to the format registry should let the CLI's -f flag accept it (`tabulate -f audition data.csv`). Verify that against cli.py's name check. Example: tabulate([[1, 2]], headers=['a', 'b'], tablefmt='audition') returns five takes in casting order: take 1 is the plain table, take 2 is simple, take 3 is grid with +===+ under the header, then rounded_outline and pipe. Proof: test_audition_contact_sheet is a golden string that pins the order and slate text. test_audition_takes_match_solo checks that each take is byte-identical to tabulate(rows, headers, tablefmt=name).

Minimal inline change.

[Tests passed](variants/1/test.log) · [Patch](variants/1/patch.diff) · 4179 bytes

Fit · 5/5 · Matches proposal · yes · Boundary crossing · none

**Cause of death** — Equal fit, 218 more patch bytes. 'audition' is added only to tabulate_formats, which cli.py:127 checks, so `-f audition` works. A guarded branch in tabulate() renders plain, simple, grid, rounded_outline and pipe under slate lines and passes every other option through. Both proposed tests were added. tabulate()'s signature and existing output are unchanged. Suite ran: 368 passed, 17 skipped.

### 2. Add a 'uv' table format that makes invisible characters visible · Pitch #19

Register a new opt-in tablefmt name, 'uv', in tabulate/__init__.py alongside the existing entries in _table_formats. It renders with grid-style borders, but before column widths are measured it replaces hidden characters in cell text with single-width visible markers: non-breaking space becomes ⍽, zero-width space becomes ¦, and tab becomes →. Below the table it adds a one-line caption counting each substitution. The CLI picks it up through the existing -f flag (tabulate -f uv data.csv). Because this is a format name, not a new kwarg, the tabulate() signature and test_api.py stay unchanged, and every existing format renders exactly as before. Example input: rows [['fig\u00a0jam', 3], ['pe\u200bar', 7]] with headers ['item', 'qty'] and tablefmt='uv'. Expected output: a grid table showing 'fig⍽jam' and 'pe¦ar' with aligned borders, followed by the caption 'UV: ⍽ nbsp ×1 · ¦ zwsp ×1'. Proof: add a golden-string test, test_uv_reveals_invisibles, to test_output.py; add test_uv_borders_align_with_glyphs, checking that every table line has the same display width; and confirm that existing simple-format golden tests still pass byte-for-byte. Open question: grid tables come from callables/Line parts in TableFormat, which have no caption slot, so the footer line probably needs a small format-specific step after rendering. Keep that step limited to 'uv'.

Minimal inline change.

[Tests passed](variants/2/test.log) · [Patch](variants/2/patch.diff) · 3961 bytes

Fit · 5/5 · Matches proposal · yes · Boundary crossing · none

**Winner** — Adds 'uv' as an alias for the grid format in _table_formats and multiline_formats. Hidden characters are swapped for markers before widths are measured, and the caption is appended only for 'uv'. The tabulate() signature is unchanged. Both proposed tests were added, and the suite shows 368 passed, 17 skipped, so existing golden tests still pass.
