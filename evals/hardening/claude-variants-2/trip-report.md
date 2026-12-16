# Trip report

what feature would make this table library weirdly delightful?

## Set & setting

Pitch one weirdly delightful tabulate feature that stays easy to add.

Assumes Python >=3.10 and no new hard deps, since wcwidth is optional only. Prefer a new TableFormat or opt-in helper over new tabulate() kwargs. Existing output must stay byte-identical.

**Success** — A sketch with a demo call, the expected rendered snippet, the touchpoints and one new golden test. All existing tests stay green.

**Repo facts**

- `tabulate/__init__.py` — Public API is just tabulate(), tabulate_formats and simple_separated_format(); everything else is private.
- `test/test_api.py` — Tests freeze tabulate()'s exact 20-parameter signature and defaults, so adding a kwarg breaks the test.
- `tabulate/__init__.py` — TableFormat is a namedtuple: 4 line slots, header and data rows, padding, with_header_hide. Line and row slots can be callables.
- `tabulate/__init__.py` — Styles are registered in the _table_formats dict. tabulate_formats is its sorted keys, and github aliases pipe.
- `tabulate/__init__.py` — tablefmt also takes a TableFormat object directly, which is the easiest way to plug in a custom style.
- `tabulate/__init__.py` — multiline_formats limits which styles render multiline cells; other styles flatten them.
- `tabulate/__init__.py` — Column types are inferred (bool, int, float, str) and drive alignment, floatfmt and intfmt.
- `tabulate/__init__.py` — Width handling covers ANSI codes, wide chars via optional wcwidth, and maxcolwidths wrapping through a custom TextWrapper.
- `tabulate/cli.py` — The CLI reads rsv, csv and jsonl input and exposes format, header, float and int options.
- `test/test_output.py` — Golden-string output tests per format are the main way to verify rendering.

**Boundaries**

- Don't change tabulate()'s signature or defaults
- Don't change output of existing formats
- No network, no running code, no file edits during scouting
- No personal details, credentials or absolute paths
- Trip talk is metaphor only, with no substances or real doses
- Only the runner may run tests in isolated scratch copies. Keep private data private.

## Sitter loop

Rounds used 3 · adaptive dose · stopped at max rounds

**inversion** · 2 → 2 → 3

- Round 1 · hold — Stamp the unpadded widths and show the exact demo line.
- Round 2 · trip more — Basically the ruler footer again. Recompute the snippet with header min padding counted.
- Round 3 · hold — Say exactly what gets hashed (rendered cell strings) so verify_seal can't drift.

**cross-domain analogy** · 2 → 3 → 4

- Round 1 · trip more — Say that blank strings get hatched too, and handle all-empty columns that are zero wide.
- Round 2 · trip more — Demo grid checks out. Drop the reuse claim or name the private helpers it would call.
- Round 3 · hold — Close to psql's expanded view. Find a twist this card can do that \x can't.

**constraint removal** · 2 → 2 → 2

- Round 1 · hold — Add the totals as a row before rendering. Gluing text on afterward misaligns, and 'ta-da' widens col 1.
- Round 2 · hold — Most useful pitch. Needs an exact rendered snippet, not 'two stacked tables'.
- Round 3 · trip more — Inline sparkbars are familiar. Bend them, maybe bars that also respect alignment or negatives.

**recombination** · 2 → 3 → 4

- Round 1 · trip more — Make the teeth stateless, e.g. derived from the cells, and drop the registry entry.
- Round 2 · trip more — Genuinely odd. Comparing adjacent columns is rarely meaningful, so pitch a use where it is.
- Round 3 · hold — Strongest one. Show the full simple output including the header lines, and handle wide chars.

**Bad trips caught** · 0

**Original keeper pitches**

- Round 1 · Pitch #1 · inversion · Tape Measure Footer — Villain move: your columns silently clip and you never know how wide anything got. Flip: a new 'ruler' TableFormat whose callable linebelow takes colwidths and stamps each width into the bottom border like a carpenter's tape. tabulate(rows, headers, tablefmt=ruler) ends with └──7──┴───12───┴─4─┘. Touchpoints: one TableFormat built on simple_grid slots, plus an optional _table_formats entry (or pass the object directly so tabulate_formats stays untouched). New golden test: a 3-col table with its exact tape line. Bent convention: the border carries data.
- Round 2 · Pitch #14 · constraint removal · Sawn-in-Half Table — The vanished step is horizontal scrolling. Helper sawn(rows, headers, width=40, **kw) measures each column with tabulate's own width logic and greedily packs columns into halves that fit. Column 1 repeats in every half as the 'head' sticking out of the box. Each half is rendered with plain tabulate(), and the halves are stacked with a `≈≈ saw ≈≈` line between them. Demo: an 8-column report at width=40 becomes two stacked tables that both start with `name`. Touchpoints: one helper, with kw passed through untouched, so every format works and nothing is registered. Golden test: test_sawn_halves snapshots a 5-column table split at width=30. Existing output stays byte-identical.
- Round 3 · Pitch #23 · recombination · proofstitch: the table points at the typo — Verb: proofstitch (proofread + stitch a hem). Adjacent columns matter when they are expected|actual, old SKU|new SKU, or source|transcribed, and your eye can't spot where 1047 became 1074. Two soft assumptions go: rows are only data, and a match must be total. Analogy: a tailor's chalk tick under the exact thread that slipped. How it works: helper proofstitch(rows, headers, pair=(1,2), **kw) finds the first differing char in each mismatched pair and inserts a real row under it with a '↑' padded to that index in the right column, then calls plain tabulate() with colalign forcing left on the pair so the caret lands true. Demo: proofstitch([["sku","AB-1047","AB-1074"]], ["k","want","got"]) renders `sku  AB-1047  AB-1074` then `                  ↑` under the 7. Touchpoints: one helper beside simple_separated_format, existing kwargs only, no registry key. Golden test: test_proofstitch_caret locks the two-row simple string.

## Keepers

### 1. proofstitch(): a helper that marks the first mismatched character between two columns

Add one opt-in helper, proofstitch(rows, headers, pair=(1,2), **kw), next to simple_separated_format in tabulate/__init__.py. Use it for side-by-side columns like expected vs actual, old SKU vs new SKU, or source vs transcribed. For each row where the paired cells differ, it finds the first differing character. It then inserts a real extra row whose right-pair cell holds an up-arrow (↑) padded to that index. It renders through plain tabulate(), passing colalign to force left alignment on both pair columns so the arrow lines up, and forwards every other kwarg unchanged. Equal rows get no marker row. There is no new tabulate() kwarg, no registry key and no new dependency. tabulate()'s signature, defaults and existing format output stay unchanged, so test_api and the current golden tests stay green. The one API addition is the new helper's export. Demo: proofstitch([["sku","AB-1047","AB-1074"]], ["k","want","got"]) gives a simple table with header row k / want / got, the data row 'sku AB-1047 AB-1074', and a marker row with a single ↑ in the got column under the 7 at index 5, where 4 became 7. Touchpoints: the helper plus its export, and one new golden test, test_proofstitch_caret, that locks the exact simple-format string.

Pitch #23 · Novelty 4 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — preserve_whitespace defaults to False and gets passed into the column padders, so setting it to True keeps the caret's leading spaces. Wide-char caret placement is unverified.

**Risk** — tabulate strips cell whitespace by default (PRESERVE_WHITESPACE=False), so the space-padded '↑' collapses to the column start under 'A', not under the bad digit.

### 2. Add a sawn() helper that splits wide tables into stacked halves

Add an opt-in public helper, sawn(rows, headers, width=40, **kw), in tabulate/__init__.py. It leaves tabulate() and _table_formats untouched, so the signature freeze test and every existing golden string stay byte-identical. It measures each column with tabulate's own width logic, which covers ANSI codes, optional wcwidth and wide chars. It then greedily packs the columns into chunks that fit the target width. Column 1 repeats at the start of every chunk as the row key. Each chunk is rendered by plain tabulate() with **kw passed through, so any tablefmt, floatfmt or intfmt works. The chunks are joined by a '≈≈ saw ≈≈' separator line. A key column plus one column that is still too wide gets its own chunk and is never dropped. It needs no new deps and runs on Python >=3.10. Demo: sawn(rows, headers=['name','q1','q2','q3','q4'], width=30) on a 5-column report returns two stacked tables, name|q1|q2 and name|q3|q4, with the saw line between them. New golden test: test_sawn_halves in test/test_output.py snapshots that exact 5-column split at width=30. Touchpoints: one new function, plus an export in the public API, plus one test. All existing tests stay green.

Pitch #14 · Novelty 3 · Usefulness 4 · Feasibility 3

`tabulate/__init__.py` — The width helpers like _choose_width_fn are private. A wrapper that calls only tabulate() leaves existing output unchanged. The packing algorithm is unverified.

**Risk** — Packing assumes plain separator widths, so grid or pipe halves overshoot width=. A single column wider than the limit gives an empty half or a loop.

### 3. Ruler format: bottom border labeled with each column's width

Add a TableFormat that copies simple_grid's line and row slots but uses a callable linebelow. The callable takes the padded widths, subtracts 2*padding, centers the true width as digits inside each segment's '─' fill, and joins the segments with the same junction characters as the top border. Pass it as an object, or optionally register it as 'ruler'. Users can see the real column widths when tuning maxcolwidths or layout. Test: a 3-column table should end with a bottom line the same length as the top border, with '┴' at the same indexes and the unpadded width numbers in each segment. Existing format outputs stay byte-identical.

Pitch #1 · Novelty 3 · Usefulness 3 · Feasibility 5

`tabulate/__init__.py` — _format_table passes padded_widths (w + 2*pad) into _build_line, which calls a callable linefmt as linefmt(colwidths, colaligns). The stamp has to subtract 2*padding.

**Risk** — Tape numbers drift: callable linebelow gets padded colwidths, so stamps read 2 too wide or land off the ┴ junctions.

## Wildcard

### weighulate: seams that tip like a scale · recombination

Verb: weighulate (weigh + tabulate). Each column seam becomes a balance that tips toward the heavier neighbor cell, so you get comparisons without writing them. How it works: a seesaw_format() factory returns a TableFormat whose datarow callable strips the two padded cells on either side of each seam. If both parse as numbers it draws '<', '>' or '=', and otherwise it draws '│'. The teeth come only from the cells: no cycle, no state, no _table_formats entry. Demo: tabulate([[3,7,7],[9,2,'x']], tablefmt=seesaw_format()) renders ` 3 < 7 = 7` / ` 9 > 2 │ x`. Touchpoints: one factory next to simple_separated_format, passed as an object so tabulate_formats stays identical. Golden test: test_seesaw_tips locks that two-row string in test/test_output.py.

Round 2 · Pitch #15

**A separator that computes something is genuinely odd. It's a long shot until header seams and formatted ints are handled.**

Novelty 4 · Usefulness 2 · Feasibility 4

`tabulate/__init__.py` — _build_row passes (padded_cells, colwidths, colaligns) to a callable datarow, so the separators can depend on cell values. The header uses its own headerrow slot.

**Bad trip** — The header row skips the datarow callable, so header seams keep the stock separator while data seams get ' < '. intfmt=',' renders '1,000', which won't parse and silently becomes │.

**Cheap check** — Render with headers and intfmt=',' and compare seam columns between the header and data lines.

## Graveyard

### Wax Seal in the Header Rule · inversion

How it works: sealed(rows, headers) hashes the rows with stdlib crc32, then passes plain tabulate() a TableFormat cloned from simple whose callable linebelowheader stamps the hex digest into the dashes, column by column; verify_seal(text) re-parses and re-hashes. Villain minute: a teammate hand-edits '13' to '31' in a pasted Slack table and nobody can tell. Flip: the rule under the header is a tamper seal. Dropped step: keeping the source file to check against. Ritual: seal before you paste, and the reader runs verify_seal before trusting it. Demo: print(sealed([["tea",2],["pie",13]], ["item","qty"])) renders `item      qty` / `3f9a1c  e0---` / `tea         2` / `pie        13`. Widths are 6 and 5 because header min padding adds 2 to 'item' and 'qty', so the seal fills 6 dashes, then 2, then pads with dashes. Touchpoints: two helpers beside simple_separated_format, an object passed as tablefmt, no registry key, no kwargs. Golden test: test_sealed_header_rule locks that 4-line string, and a second assert checks that verify_seal returns False after one digit is flipped.

Round 3 · Pitch #17 · Initial novelty 4 · Initial usefulness 3

**duplicate of #1**

Novelty 4 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — Same trick of stamping data into a callable line. crc32 can't stop someone from just resealing, and short rules cut off the digest.

**Bad trip** — crc32 is not a seal: whoever edits '13' to '31' just reruns sealed(). Narrow tables also have fewer than 8 dashes, so the digest truncates and verify_seal can't recover it.

**Cheap check** — Seal a 1-col table with header 'a' and count the hex chars that survive in the rule.

### Gauge Rivets · inversion

Villain move: numeric columns butt together and you read 3 and 13 as 313. Flip: a 'gauge' TableFormat built on plain whose datarow callable joins cells with a rivet stamped with the left column's unpadded width as a subscript, so every seam tells you its own gauge. Demo: tabulate([["tea",2],["pie",13]], tablefmt=gauge) renders `tea ₃  2` then `pie ₃ 13`. Touchpoints: a _gauge_row(cells, colwidths, colaligns) callable plus one TableFormat object, with no _table_formats key, no kwargs and no signature change. Widths of 10 or more rivet as ₊. Golden test: test_gauge_rivets locks the two-row string in test/test_output.py. Existing formats stay byte-identical. Bent convention: the separator is a measurement, not whitespace.

Round 2 · Pitch #10 · Initial novelty 2 · Initial usefulness 2

**duplicate of #1**

Novelty 2 · Usefulness 1 · Feasibility 4

`tabulate/__init__.py` — Stamps the width again, this time in the seam. The 'columns merge' problem it solves doesn't exist because the separators already exist.

**Bad trip** — The villain is fake: tabulate always puts 2 spaces between columns, so 3|13 never reads as 313. The rivet repeats the same width on every row and adds nothing.

**Cheap check** — Render [[3,13]] in plain and see '3  13' already separated.

### Tratteggio · cross-domain analogy

Borrowing the restorer's tratteggio, where losses are filled with fine vertical hatching so a repair can be seen up close but blends in from afar: a new TableFormat whose callable datarow pads empty cells with ┆┆┆ hatching instead of blank space. Demo: tabulate([[1,None],[2,3]], tablefmt='tratteggio') renders | 1 | ┆┆┆ |. Touchpoints: one _table_formats entry and one golden test. Other formats stay byte-identical.

Round 1 · Pitch #3

**duplicate of #15**

Novelty 4 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — Also rewrites cells in a datarow callable. It can't tell None from '', and zero-width columns overflow.

**Bad trip** — None and '' both arrive as blank padding, and an all-None column is about zero wide, so ┆┆┆ overflows and breaks the borders. ┆ is also ambiguous-width under wcwidth.

**Cheap check** — Render [[1,None],[2,None]] and compare every line's display width against the border line.

### Trapdoor Headers · constraint removal

New registered tablefmt 'trapdoor' whose headerrow is a callable that saws each header into width-matched ghost dots. The names vanish but still size and align the columns, and with_header_hide is left off so the gap stays visible. Demo: tabulate([[1,22]], ["alpha","b"], tablefmt="trapdoor") renders `·····  ··` above `-----  --` above `    1  22`. Touchpoints: one TableFormat entry in _table_formats and a _trapdoor_row(cells, colwidths, colaligns) callable. Check any test that snapshots tabulate_formats, since this adds a key. Golden test: test_trapdoor adds a byte-exact snapshot to test/test_output.py. Every other format is untouched.

Round 1 · Pitch #6 · Initial novelty 4 · Initial usefulness 2

**duplicate of #15**

Novelty 3 · Usefulness 1 · Feasibility 4

`tabulate/__init__.py` — Rewrites a row via callable, here the header. The demo widths ignore MIN_PADDING = 2.

**Bad trip** — The demo widths are wrong. With headers, MIN_PADDING makes 'alpha' 7 wide and 'b' 3 wide, so the rule is '-------  ---', not '-----  --'. The ghost dots also have to fill padded width.

**Cheap check** — Runner prints tabulate([[1,22]],['alpha','b'],'simple') and compares rule lengths to the pitched snippet.

### Spot-the-Difference Gutter · inversion

Villain move: you rerun the report, numbers shift, and the table looks identical enough to fool you. Flip: an opt-in helper tabulate_diff(old, new, **kw) that diffs the rows, adds a one-char gutter column (+ / - / ~), and hands the result to plain tabulate(). Changed cells get ANSI only when color is asked for, and the existing width logic already handles those codes. Demo: tabulate_diff(before, after, headers='keys') renders '~ | bob | 41 → 42'. Touchpoints: a new public helper next to simple_separated_format, with no kwargs added. Golden test: two 3-row inputs give one exact pipe-format string. Bent convention: the table shows what changed, not just what is.

Round 1 · Pitch #2 · Initial novelty 3 · Initial usefulness 4

**Positional row matching breaks on inserts, and the arrow strings break numeric alignment.**

Novelty 3 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — __all__ lists only three names. The diff keying is unverified.

**Bad trip** — '41 → 42' turns an int column into str, so numbers flip to left-align and rematching rows by position mislabels any insert as a cascade of ~.

**Cheap check** — Golden test with one inserted row mid-table: expect a single + and right-aligned unchanged numbers.

### Palmed Subtotals · constraint removal

The vanished step is the groupby. Helper palmed(rows, key=0) sorts by the key column, then inserts a subtotal row after each group and a grand total at the end, all before calling plain tabulate(). Because these are real rows, the widths and alignment come out right. Its label is just 'Σ', so column 1 never widens. Demo: tabulate(palmed([["tea",2],["tea",3],["pie",1]]), ["item","qty"]) renders `pie 1 / Σ 1 / tea 2 / tea 3 / Σ 5 / ΣΣ 6`. The adding went into the rows, not glued on underneath. Touchpoints: one public helper next to simple_separated_format, with no kwargs or registry entry. Golden test: test_palmed_subtotals snapshots that exact simple-format string.

Round 2 · Pitch #13

**Ordinary groupby that reorders rows and raises TypeError on mixed keys.**

Novelty 2 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — A pure preprocessor feeding tabulate(). The sort behavior on mixed keys is unverified.

**Bad trip** — Sorting the key column reorders the user's rows and raises TypeError on mixed or None keys. Σ rows in a str column also turn a numeric key into a left-aligned str.

**Cheap check** — Call palmed on rows with keys ['tea', None, 3] and on an int key column.

### The Prestige Footer · constraint removal

Opt-in helper prestige(rows, headers) calls plain tabulate(), then pulls a totals row out of the bottom border, so you never wrote the sum step. Demo: print(prestige([["tea",2,1.5],["pie",3,4.25]], ["item","qty","cost"])) renders a simple table plus a final `=====  ===  ====` rule followed by `ta-da    5  5.75`. Only int and float columns are revealed, using the inferred types; text columns get the word 'ta-da' once. Touchpoints: a new prestige() in tabulate/__init__.py, exported but never wired into tabulate(), with no signature change and no new kwargs. Golden test: test_prestige_reveals_totals asserts that exact string in test/test_output.py. Existing output stays byte-identical because the helper only appends.

Round 1 · Pitch #5 · Initial novelty 3 · Initial usefulness 4

**duplicate of #13**

Novelty 3 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — Simple hides linebelow when there are headers, so gluing totals on after rendering misaligns.

**Bad trip** — The totals are glued on after rendering, so 'ta-da' and the sums ignore the column widths and misalign once a total is wider than its column. Float sums also leak 0.30000000000000004.

**Cheap check** — Render with costs 0.1 and 0.2 plus a 5-digit qty, then compare column start offsets of the ta-da line vs the body.

### Vanishing Chart · constraint removal

The vanished step is plotting: you never open a charting lib, because the bars were palmed into a column. How it works: opt-in helper bars(rows, col=1, width=8) scales one numeric column against its max and appends a cell of round(v/max*width) '█' blocks, then you hand the rows to plain tabulate(). Demo: print(tabulate(bars([["tea",2],["pie",4]], col=1, width=4), ["item","qty","bar"])) renders `item      qty  bar` / `------  -----  -----` / `tea         2  ██` / `pie         4  ████`. Touchpoints: one public helper next to simple_separated_format. It reuses the existing type pass to refuse non-numeric columns. No kwargs, no registry key, tabulate() untouched. Golden test: test_bars_inline_chart asserts that exact 4-line simple string in test/test_output.py. Existing output stays byte-identical. Bent convention: a column of data turns into a column of picture.

Round 3 · Pitch #21

**Common sparkbars, and all-zero or negative values break it.**

Novelty 2 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — _column_type exists but is private. The ZeroDivisionError risk is not handled.

**Bad trip** — An all-zero column raises ZeroDivisionError. Negatives produce '█'*negative, which is silently empty and looks like zero.

**Cheap check** — bars([['a',0],['b',0]]) and bars([['a',-3],['b',4]]).

### siphulate: the leak between the stages · recombination

Verb: siphulate (siphon a tank + tabulate). Adjacent columns matter in a funnel: visits → signups → paid, where each stage pours into the next and the loss is the real story. Two soft assumptions go: columns are peers, and the gap between them is empty. Analogy: a clepsydra, the water clock whose drip between bowls tells the time. How it works: helper siphon(rows, headers, **kw) walks runs of adjacent numeric columns and splices in a narrow real column holding the next/prev pour rate, headed '⌄', with a dry '∅' when the source is 0. Then it calls plain tabulate() so inferred types, floatfmt and widths all still apply. Demo: siphon([["mon",1000,240,12]], ["day","visit","signup","paid"]) renders `day  visit  ⌄    signup  ⌄   paid` over `mon   1000  24%     240  5%    12`. Touchpoints: one helper, no kwargs, no registry key, so tabulate_formats and test_api stay green. Golden test: test_siphon_pours snapshots that exact simple-format output.

Round 3 · Pitch #24

**duplicate of #21**

Novelty 3 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — Also splices in a derived column. Its '24%' str cells left-align and floatfmt skips them.

**Bad trip** — The rate cells are str like '24%', so they left-align while numbers right-align, and floatfmt never touches them. The demo spacing is invented, and it is missing the rule line.

**Cheap check** — Runner renders the exact demo call in scratch and diffs it against the pitched two lines.

### Tombstone Labels · cross-domain analogy

Borrowing the museum wall label, where every object gets its own small stacked card instead of a spreadsheet line. Assumptions thrown out: a record has to read sideways, and a table has to be one grid. How it works: opt-in helper tombstone(rows, headers, **kw) zips each row with the headers and renders it as its own two-column plain tabulate(). The cards are stacked with a '── ◆ ──' plaque rule between them, so each row hangs like an exhibit. Demo: print(tombstone([["tea",2],["pie",13]], ["item","qty"])) renders `item  tea` / `qty   2` / `── ◆ ──` / `item  pie` / `qty   13`. Touchpoints: one public helper beside simple_separated_format that calls only public tabulate(), with no private helpers, kwargs or registry key. Golden test: test_tombstone_labels locks that five-line string in test/test_output.py. Existing output stays byte-identical.

Round 3 · Pitch #19 · Initial novelty 3 · Initial usefulness 3

**psql's \x with a new name, and each card infers alignment separately.**

Novelty 2 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — Plain format uses a two-space separator. Alignment varying between cards is unverified.

**Bad trip** — Each card infers types alone, so an all-numeric row right-aligns and a mixed row left-aligns. Per-card widths make the stack jagged.

**Cheap check** — Tombstone [['tea',2],[7,13]] and compare value alignment across the two cards.

### Levitation · constraint removal

The vanished step is zip(*rows): your records float up and turn on their side, so keys run down the left and each record becomes a column. How it works: opt-in helper levitate(records) turns a list of dicts into rows of [key, *values] and hands them to plain tabulate(). Mixed columns fall back to str through normal inference, so everything aligns left with no special casing. Demo: print(tabulate(levitate([{"name":"tea","qty":2},{"name":"pie","qty":13}]), tablefmt="plain")) renders `name  tea  pie` / `qty   2    13`. Touchpoints: one public helper beside simple_separated_format, with no registry entry and no kwargs, so test_api and tabulate_formats stay green. Golden test: test_levitate_sideways locks that exact 2-line plain string. Bent convention: records read across instead of down.

Round 3 · Pitch #22

**duplicate of #19**

Novelty 2 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — Same transpose mechanism. Ragged dict keys misalign silently.

**Bad trip** — Records with different or reordered keys misalign silently, because a dict missing a key shifts values left or drops them.

**Cheap check** — levitate([{'a':1,'b':2},{'b':3}]) and confirm 'b' lines up 2 and 3 in the right columns.

### Light Rotation · cross-domain analogy

Borrowing the textile rotation schedule, where fragile works go on view for one season and then rest in the dark. Assumptions thrown out: a render shows every row, and every render looks the same. How it works: opt-in helper on_view(rows, slots=3, season=0, **kw) puts a wrapping window of `slots` rows on display for that season. The rest collapse into one real row, '⋯ in storage ×N', and the result goes to plain tabulate(), so widths still come out right. Demo: on_view([[1],[2],[3],[4],[5]], slots=2, season=1) renders `3` / `4` / `⋯ in storage ×3`, and season=2 wraps to `5` / `1`. Touchpoints: one public helper doing pure slicing before tabulate(), with no private calls, kwargs or registry key. Golden test: test_light_rotation_wraps snapshots seasons 1 and 2. Existing output stays byte-identical.

Round 3 · Pitch #20 · Initial novelty 3 · Initial usefulness 2

**No real need, and the storage row breaks numeric alignment.**

Novelty 3 · Usefulness 1 · Feasibility 4

`tabulate/__init__.py` — Pure slicing before tabulate(). The ×0 edge case is not handled.

**Bad trip** — Edge seasons break: slots >= len(rows) emits a '⋯ in storage ×0' row, and the storage row's empty other cells plus str inference left-align every number.

**Cheap check** — on_view(5 rows, slots=5) and a 2-col input, and assert no ×0 row and numbers stay right-aligned.

### Condition Report · cross-domain analogy

Borrowing the loan condition report that travels with every lent artwork: an opt-in helper, tabulate.with_condition_report(rows, **kw), calls tabulate() unchanged and adds a registrar's footer that lists damage done in transit, such as 'flattened 2 multiline cells', 'wrapped col 3 at 12' and 'inferred float in col 2'. The table finally confesses what it did to your data. tabulate() keeps its signature, so test_api stays green. Add one golden test for the footer.

Round 1 · Pitch #4

**Unverified premise.**

Novelty 4 · Usefulness 4 · Feasibility 2

`unverified` — tabulate() reports nothing about flattening, wrapping or inferred types. The helper would have to re-run private steps, and that path is unverified.

### zipulate: tables that zip shut · recombination

Verb: zipulate (zip a jacket + tabulate). A new `zipper` TableFormat built by a `zipper_format()` factory whose datarow callable closes over a fresh cycle and alternates its column separator between '╲' and '╱' each row, so the seams read as zipper teeth. Demo: tabulate([[1,'a'],[2,'b'],[3,'c']], tablefmt=zipper_format()) renders `1 ╲ a` / `2 ╱ b` / `3 ╲ c` above a closing pull-tab line '──┴▼┴──'. Touchpoints: one factory plus one _table_formats entry. The registry key gets a fresh cycle on each call, so output stays deterministic. One golden test locks the three-row teeth pattern. No kwargs, existing formats unchanged.

Round 1 · Pitch #7

**Unverified premise.**

Novelty 4 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — Each registry entry is a single object, so one cycle carries state across calls. A 'fresh cycle per call' is unsupported, and multiline cells advance it once per line.

### tearulate: perforate any table · recombination

Verb: tearulate (tear off a ticket stub + tabulate). An opt-in `perforated(fmt)` helper wraps any existing TableFormat and returns a copy whose linebelow is a callable. It draws a dashed perforation from colwidths and drops a '✂' at every column boundary, so any style becomes a tear-off receipt. Demo: tabulate(rows, headers, tablefmt=perforated(tabulate_formats lookup 'simple')) ends with `- - ✂ - - - ✂ - - -`. Touchpoints: one helper using namedtuple._replace on a looked-up format. Nothing is registered, so tabulate_formats stays identical. One golden test covers perforated('simple').

Round 1 · Pitch #8

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — tabulate_formats holds only names, so the lookup needs the private _table_formats. Simple hides linebelow when headers are present, so the demo shows no cut line.

### Size Tag in the Seam · inversion

Villain move: you can't tell how wide any column really got, because padding hides the true size. Flip: a 'sizetag' TableFormat cloned from pipe with a callable headerrow (cells, colwidths, colaligns). It overwrites each header's right padding space with a superscript of the unpadded width (colwidth minus 2), like a clothing tag sewn into a seam. Demo: tabulate([["tea",2],["pie",13]], ["item","qty"], tablefmt=sizetag) renders the header `| item⁴| qty³|`. Data rows stay as plain pipe. Touchpoints: a _sizetag_row callable plus one TableFormat object passed directly, so tabulate_formats stays untouched. Widths of 10 or more show as ⁺. Golden test: test_sizetag_header asserts that exact line. Bent convention: padding carries data.

Round 2 · Pitch #9

**Unverified premise.**

Novelty 2 · Usefulness 2 · Feasibility 4

`tabulate/__init__.py` — Callable headerrow gets padded cells, padded widths, aligns. With headers, widths include +2 min padding, so the snippet's ⁴/³ is wrong.

### Condition Map · cross-domain analogy

Borrowing the conservator's condition map, a tracing laid over a photo of the object with every loss shaded in: an opt-in helper condition_map(rows) returns a one-glyph-per-cell sketch of the grid, where █ is intact and ▒ is a loss. None is hatched and blank strings get hatched too, because an empty string is still a missing object. An all-empty column that would render zero wide gets a ⌀ plinth glyph, so it can't silently vanish from the vitrine. Ritual: before shipping a report, the operator prints the map and signs it off. The dropped step is squinting through the table for holes. Demo: print(condition_map([[1,'',''],[None,3,'']])) renders `█▒⌀` / `▒█⌀`. Touchpoints: one new helper beside simple_separated_format that reuses the existing width and type pass, with no kwargs and tabulate() untouched. Golden test: test_condition_map_hatches_blanks_and_zero_width asserts that exact two-line string. Existing output stays byte-identical.

Round 2 · Pitch #11

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — Width and type inference run inline in tabulate(). No reusable pass exists, so 'reuses existing pass' is unverified.

### Reversible Mount · cross-domain analogy

Borrowing conservation's first commandment, that every intervention must be reversible: an opt-in helper unmount(text, tablefmt='pipe') lifts a rendered table back off the wall into rows and re-runs the same inferred types, so '41' returns as int 41. It counts separators, not glyphs, so an all-empty zero-wide column comes back as a column of '' instead of being dropped. Ritual: hang the table, then deinstall it to prove nothing was damaged in transit. The dropped step is keeping the source data around. Demo: unmount(tabulate([[1,'',2.5]], tablefmt='pipe'), 'pipe') returns [[1,'',2.5]]. Touchpoints: one public helper with simple and pipe parsers only, no registry entry, so tabulate_formats and test_api stay green. Golden test: test_unmount_roundtrip_pipe asserts that rows equal unmount(tabulate(rows)) on a 3-row fixture with a blank column.

Round 2 · Pitch #12

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — _column_type exists for re-inference. 'Fully reversible' is unverified: digit strings come back as ints and floatfmt rounds.

### dubulate: the table names its own columns · recombination

Verb: dubulate (dub a track + tabulate). It drops the header-writing step entirely: the table sniffs each column and dubs it a header from what it finds. How it works: an opt-in dubulate(rows, **kw) helper runs the existing type inference per column, builds tags like 'int 1–22', 'float ~4.25' or 'str ×2', then calls plain tabulate(rows, headers=tags, **kw). It adds no kwargs and keeps no state, since each tag comes from the cells alone. Demo: print(dubulate([[1,'tea'],[22,'pie']])) renders `int 1–22    str ×2` / `----------  ------` / `         1  tea` / `        22  pie`. Touchpoints: one helper in tabulate/__init__.py that reuses the private _column_type and never touches tabulate() or the registry. Golden test: test_dubulate_names_columns asserts that exact 4-line output.

Round 2 · Pitch #16

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — _column_type is real. The snippet is wrong: header min padding makes the second rule 8 dashes, and the int header right-aligns.

### Casting Call · inversion

How it works: audition(rows, headers, **kw) scans the cells for multiline text, ANSI codes and wide chars, picks the first entry from tabulate_formats that renders all of them honestly (for example, a multiline_formats member when needed), and prints a one-line casting slip above a plain tabulate() call. Villain minute: you pick 'github', your two-line notes flatten silently, and the onboarding video smirks. Flip: the table auditions its own style and states why. Dropped step: choosing tablefmt. Ritual: read the slip aloud, then pin the format if you agree. Demo: print(audition([["tea",2],["pie",13]], ["item","qty"])) renders `# cast: simple (no multiline, no ansi)` / `item      qty` / `------  -----` / `tea         2` / `pie        13`. Header min padding keeps 'item' at 6 and 'qty' at 5. Touchpoints: one helper that reads tabulate_formats and multiline_formats, with tabulate() and its signature untouched. Golden test: test_audition_casts_grid_for_multiline feeds a 'a\nb' cell and asserts that the slip names a multiline format and that the exact grid snapshot follows.

Round 3 · Pitch #18

**Unverified premise.**

Novelty 3 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — Wrong villain: multiline_formats includes github, so multiline cells don't flatten there. Picking the 'first' sorted format would choose asciidoc, not the simple shown in the demo.

## Integration

**Try to disprove proofstitch(): a helper that marks the first mismatched character between two columns**

Falsify the caret claim. In a scratch copy, the runner calls tabulate() directly the way proofstitch would: tablefmt=simple, colalign left on the pair, preserve_whitespace=True, disable_numparse=True. The got cell is followed by a marker row of ' '*i + '↑'. Cases: AB-1047/AB-1074 (i=5), 1047/1074 (numeric-looking, i=2), diff at index 0, got shorter than want (i=len(got)), an ANSI-colored got cell, and a CJK got cell with wcwidth installed and then without it. For each output, measure the display column of ↑ against the display column of got[i] in the line above. Failure threshold: any nonzero offset in the ASCII, numeric, index-0 or short-got cases kills the helper as pitched. A nonzero offset in the ANSI or wide-char cases means the padding must count display width, not str index. Passing that case is required before the pitch can claim wide-char support. Also fail if any existing test in test_api or test_output changes.

**First step** — Add test/test_proofstitch_spike.py with one parametrized test. It builds the marker row by hand, renders with the kwargs above, and asserts lines[-1].index('↑') == lines[-2].index(got_cell) + i. It locks the full AB-1047 golden string: header row 'k  want  got', the dashed rule, the data row and the caret row. No library code changes yet. A red run kills the idea for the price of one file.

## Variant comparison

**Variant 2**

2 variants from 2 distinct pitches

Tests · `python3 -m pytest`

### 1. proofstitch(): a helper that marks the first mismatched character between two columns · Pitch #23

Add one opt-in helper, proofstitch(rows, headers, pair=(1,2), **kw), next to simple_separated_format in tabulate/__init__.py. Use it for side-by-side columns like expected vs actual, old SKU vs new SKU, or source vs transcribed. For each row where the paired cells differ, it finds the first differing character. It then inserts a real extra row whose right-pair cell holds an up-arrow (↑) padded to that index. It renders through plain tabulate(), passing colalign to force left alignment on both pair columns so the arrow lines up, and forwards every other kwarg unchanged. Equal rows get no marker row. There is no new tabulate() kwarg, no registry key and no new dependency. tabulate()'s signature, defaults and existing format output stay unchanged, so test_api and the current golden tests stay green. The one API addition is the new helper's export. Demo: proofstitch([["sku","AB-1047","AB-1074"]], ["k","want","got"]) gives a simple table with header row k / want / got, the data row 'sku AB-1047 AB-1074', and a marker row with a single ↑ in the got column under the 7 at index 5, where 4 became 7. Touchpoints: the helper plus its export, and one new golden test, test_proofstitch_caret, that locks the exact simple-format string.

Minimal inline change.

[Tests failed](variants/1/test.log) · [Patch](variants/1/patch.diff) · 2826 bytes

Fit · 3/5 · Matches proposal · no · Boundary crossing · none

**Cause of death** — Tests failed. Helper fits the proposal: export added, colalign set to left, preserve_whitespace keeps the ↑ at index 5, tabulate() untouched. But the new golden test fails: it expects trailing spaces that simple format strips, so 1 failed and 366 passed.

### 2. Add a sawn() helper that splits wide tables into stacked halves · Pitch #14

Add an opt-in public helper, sawn(rows, headers, width=40, **kw), in tabulate/__init__.py. It leaves tabulate() and _table_formats untouched, so the signature freeze test and every existing golden string stay byte-identical. It measures each column with tabulate's own width logic, which covers ANSI codes, optional wcwidth and wide chars. It then greedily packs the columns into chunks that fit the target width. Column 1 repeats at the start of every chunk as the row key. Each chunk is rendered by plain tabulate() with **kw passed through, so any tablefmt, floatfmt or intfmt works. The chunks are joined by a '≈≈ saw ≈≈' separator line. A key column plus one column that is still too wide gets its own chunk and is never dropped. It needs no new deps and runs on Python >=3.10. Demo: sawn(rows, headers=['name','q1','q2','q3','q4'], width=30) on a 5-column report returns two stacked tables, name|q1|q2 and name|q3|q4, with the saw line between them. New golden test: test_sawn_halves in test/test_output.py snapshots that exact 5-column split at width=30. Touchpoints: one new function, plus an export in the public API, plus one test. All existing tests stay green.

Minimal inline change.

[Tests passed](variants/2/test.log) · [Patch](variants/2/patch.diff) · 3406 bytes

Fit · 4/5 · Matches proposal · yes · Boundary crossing · none

**Winner** — sawn() is opt-in and added to __all__. It packs columns greedily, using _visible_width on the rendered chunks, repeats column 0 in each chunk, passes **kw through and joins chunks with the saw line. tabulate()'s signature and existing formats are untouched. test_sawn_halves snapshots the 30-width split, and the suite passed: 368 passed, 17 skipped. Nit: list(headers) breaks headers='keys' and headers='firstrow', and dict rows aren't handled.
