# Trip report

what feature would make this table library weirdly delightful?

## Set & setting

Come up with one weirdly delightful feature for tabulate that still feels native: a new format, a TableFormat callable trick, or a CLI flourish.

Stay pure stdlib; wcwidth stays optional. Prefer extending through TableFormat callables, new _table_formats entries or CLI flags over changing the signature. Assumption: if tabulate() gets a new kwarg, test_api must be updated on purpose. Every existing format's output must stay byte-identical.

**Success** — A short pitch for one feature, with a sample of the rendered output, where it hooks into the code, and a sketch of the golden test it would add. Existing tests stay green in principle.

**Repo facts**

- `tabulate/__init__.py` — The public API is just three things: tabulate(), tabulate_formats and simple_separated_format(). They are listed in __all__.
- `tabulate/__init__.py` — tablefmt can be a name or a TableFormat namedtuple. Unknown names quietly fall back to 'simple'.
- `tabulate/__init__.py` — A TableFormat has 8 slots: four lines, two rows, padding and with_header_hide. Each line or row slot can be a static Line/DataRow or a callable that gets widths and alignments. That's the main way to extend it.
- `tabulate/__init__.py` — Built-in styles live in the _table_formats dict. Some formats map to multiline variants through multiline_formats.
- `tabulate/__init__.py` — _format_table puts the output together from top to bottom: line above, header, line below header, rows with optional separators, line below. SEPARATING_LINE rows become rules.
- `tabulate/__init__.py` — Cells already handle ANSI escapes, wide characters (if wcwidth is installed), multiline text, wrapping via maxcolwidths, and number type detection.
- `tabulate/__init__.py` — HTML output comes back as JupyterHTMLStr, so notebooks render it as a real table.
- `tabulate/cli.py` — The CLI reads rsv, csv or jsonl, checks -f against tabulate_formats, and passes options to tabulate(). The --colalign option is registered, but -C is missing from the short-option string.
- `test/test_api.py` — A test locks the tabulate() signature: parameter names, order and defaults. Any new kwarg breaks it.
- `test/test_output.py` — About 200 golden-string output tests, one or more per format. New formats need matching expected-output tests.

**Boundaries**

- Read-only: no file edits, no running code, no network
- Stay inside this repo; no absolute paths or personal details
- Don't change output of existing formats or default behavior
- Don't break the public API in __all__
- No new required dependencies
- Trip language is metaphor only; no substances or doses
- Keep private data private. Never run proposed code.

## Sitter loop

Rounds used 3 · adaptive dose · stopped at max rounds

**inversion** · 2 → 2 → 2

- Round 1 · hold — Align the sample's widths with the data. Say how the internal align names become L/R.
- Round 2 · hold — Clever, cheap hook. Have the callable rstrip like simple, and be honest that it's mirroring, not real bidi.
- Round 3 · hold — A numeric cell that fills its column has no spare space for a tick. Pin that case and negative numbers.

**cross-domain analogy** · 2 → 3 → 4

- Round 1 · trip more — Find a real way for cell data to reach the stamp. Drop the date so tests stay deterministic.
- Round 2 · trip more — Lovely metaphor. Redo the sample with the real widths, and note that a custom missingval or multiline blanks change what gets hatched.
- Round 3 · trip more — Drop the missingval caveat or propose the flag outright. Show the -1 flag in the sample.

**constraint removal** · 2 → 2 → 2

- Round 1 · hold — Fix the sample's alignment. Spell out with_header_hide so the stripped output really matches simple.
- Round 2 · hold — Very useful. Add rstrip, skip ANSI escapes, and use wcwidth so wide characters keep their width. Admit that cell lengths still leak.
- Round 3 · trip more — Recompute the sample widths with header padding. Footnote numbering across multiple files is untested.

**recombination** · 2 → 2 → 3

- Round 1 · hold — Too close to the receipt pitch. Make the tear length match the total width.
- Round 2 · trip more — The counter state is fragile. Find a stateless zigzag source, and recompute the sample with padded header widths.
- Round 3 · hold — Without rstrip, trailing pad from a left-aligned last column stays, so strip-to-simple fails. Decide which you want and pin it.

**Bad trips caught** · 0

**Original keeper pitches**

- Round 2 · Pitch #10 · inversion · Tasting Menu: the CLI that refuses to scroll — Villain move: you pipe 10k rows, the terminal floods for a minute, and your header is gone forever. Flip: a CLI flag --tasting N that serves the first N and last N rows with a ⋮ course between them, plus a footer with the elided count. How it works: cli.py infers column types from all rows first and passes colalign explicitly ('right' for numbers, 'left' for text), so the ⋮ row can't flip the numeric columns to L. Widths come only from the rows shown. Sample (--tasting 1, rows bat 4 / rat 2 / elf 19): `name      hp` / `------  ----` / `bat        4` / `⋮          ⋮` / `elf       19` / `(1 of 3 rows elided)`. Hook: cli.py only. The core and the signature are untouched, and when --tasting is absent the output is byte-identical. Wire up the missing -C in the same patch. Golden test: test_cli_tasting pipes a 3-row csv with '-f simple --tasting 1' and asserts the six lines above. Also assert that --tasting 5 on 3 rows matches the output with no flag.
- Round 2 · Pitch #13 · constraint removal · Redacted: The Vanishing Data — The trick: the data disappears and the table's shape stays. A new 'redacted' entry in _table_formats is a copy of simple, except datarow is a callable. It gets the padded cells and swaps every non-space character for █, so widths and alignment survive. Headers stay readable, so you can paste a table's silhouette into a public bug report without leaking a single value. Sample for tabulate([['apple',3],['pear',12]],['item','qty'],tablefmt='redacted'): `item      qty` / `------  -----` / `█████       █` / `████       ██`. Where the work went: into the callable, which returns '  '.join(re.sub(r'\S','█',c) for c in cells). It reuses tabulate's own padding, so there's no width math of its own. Spelled out: TableFormat(lineabove=Line('','-','  ',''), linebelowheader=Line('','-','  ',''), linebetweenrows=None, linebelow=Line('','-','  ',''), headerrow=DataRow('','  ',''), datarow=_redact_row, padding=0, with_header_hide=['lineabove','linebelow']). These slots match simple exactly, so putting the real characters back gives simple's output byte for byte. Golden test: assert the 4-line string above, plus a twin assert that the output has the same line lengths as tablefmt='simple'. Hook: one new dict key, no signature change.
- Round 2 · Pitch #14 · constraint removal · Forced Card: -f auto — The trick: you never pick a format. The CLI has already picked it from the filename you were going to type anyway. With `tabulate -f auto -o menu.md data.csv`, cli.py maps the -o extension to a format (.md→pipe, .rst→rst, .html→html, .tex→latex, .org→orgtbl). It writes that table and whispers the reveal to stderr: `forced: pipe (from .md)`. Unknown extensions get simple, the same quiet fallback tabulate already uses, but this time the magician tells you. Sample menu.md: `| item   |   qty |` / `|:-------|------:|` / `| apple  |     3 |` / `| pear   |    12 |`. Where the work went: one dict and one check in cli.py that runs before the tabulate_formats lookup. 'auto' only exists in the CLI, so __all__, the signature and default behavior stay unchanged, and test_api stays green. Golden tests: (1) run main with -f auto -o tmp/x.md on a 2-row csv and assert the file equals the pipe string above and stderr equals the reveal line; (2) -f auto -o x.weird should produce exactly what -f simple produces. Wire up the missing -C in the same patch.

## Keepers

### 1. Add a 'redacted' table format that masks cell values

Add a 'redacted' entry to _table_formats. Copy every slot from 'simple' except datarow. Make datarow a callable that swaps each visible non-space character for a block glyph (█), joins the cells with ' ' and rstrips the result the way _build_simple_row does. It must leave ANSI sequences matched by _ansi_codes alone, and when wcwidth is installed it should use one block per display column. Users can then share a table's shape, headers and alignment in public bug reports without exposing the data. It appears in tabulate_formats automatically, and the CLI accepts it. Test: tabulate([['apple',3],['pear',12]],['item','qty'],tablefmt='redacted') should equal 'item qty\n------ -----\n█████ █\n████ ██'. Each line should have the same length as the 'simple' output.

Pitch #13 · Novelty 3 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — _build_row passes padded_cells, colwidths and colaligns to a callable datarow. Simple uses padding 0 and sep '  '. Only _build_simple_row calls rstrip, so a callable row has to rstrip itself. An _ansi_codes regex exists and can protect escapes. Unverified: how wide characters get handled.

**Risk** — \S also matches ANSI escape bytes, so a colored cell turns '[31m' into visible blocks and blows the row width. Wide CJK chars collapse to 1-cell blocks as well.

### 2. Add '-f auto' to the CLI to pick the format from the -o extension

In cli.py, let the -f check pass 'auto' through. After the option loop, map the outfile extension to a format: .md→pipe, .rst→rst, .html→html, .tex→latex, .org→orgtbl. Unknown extensions and stdout fall back to 'simple'. Print 'format: pipe (from .md)' to stderr. Users no longer have to repeat the target format they already chose by naming the file. Leave behavior without 'auto' unchanged, and fix the missing 'C:' short option in the same patch. Test: run _main with '-r csv -1 -f auto -o <tmp>/x.md' on the CSV 'item,qty\napple,3\npear,12'. The file should equal the '-f pipe' output and stderr should contain 'from .md'. With '-o <tmp>/x.weird', the output should match '-f simple' byte for byte.

Pitch #14 · Novelty 3 · Usefulness 4 · Feasibility 4

`tabulate/cli.py` — The -f value is checked against tabulate_formats inside the option loop, which exits with code 3. Because of that, 'auto' has to be allowed in the loop and resolved after it. outfile comes from -o/--output. --colalign is in the long options, but 'C:' is missing from the short-option string.

**Risk** — The -f value is validated inside the option loop, so 'auto' is rejected with exit 3 before -o is seen. The test also omits -r csv and -1, so 'item'/'qty' become a data row.

### 3. Add a '--head-tail N' CLI option that shows the first and last N rows

In cli.py, add a long option --head-tail N. In _pprint_file, when the data has more than 2N rows (after taking out the header row if -1 or firstrow is used), keep the first N and last N rows and put [SEPARATING_LINE] between them. After the table, print '(K rows hidden)' to stderr so stdout stays a valid table. Since tabulate removes separator rows before detecting column types, number alignment and formatting stay the same as the full render. Users can preview huge inputs without flooding the terminal. Test: run '-r csv -1 --head-tail 1' on 'name,hp\nbat,4\nrat,2\nelf,19'. Stdout should be 'name hp\n------ ----\nbat 4\n------ ----\nelf 19', since simple draws the separator from linebelowheader. Stderr should be '(1 rows hidden)'. '--head-tail 5' on the same input should match the no-flag output exactly.

Pitch #10 · Novelty 3 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — _remove_separating_lines removes SEPARATING_LINE rows before columns are processed and puts them back as rules afterward. A separator row therefore can't turn numeric columns into text, which the ⋮ row would. cli.py _pprint_file has the full table before it calls tabulate(). Unverified: that numeric formatting is exactly identical with and without the elision.

**Risk** — The '⋮' row turns numeric columns into text, so numparse stops normalizing values: '1.50' stays '1.50' instead of '1.5'. Elided output then disagrees with the no-flag output, beyond just alignment.

## Wildcard

### Tear-Off Receipt · inversion

Villain move: your table looks fine, but the column widths are quietly wrong, so the totals don't line up. Flip: a new 'receipt' format whose line_below is a callable that prints a perforated footer describing the table itself. How it works: the callable gets widths and aligns and stamps them into the bottom rule. Sample: `item   qty` / `-----  ---` / `tea      2` / `- - ✂ 2 cols · 5w+3w · L,R ✂ - -`. Hook: one new _table_formats entry and nothing else; the signature and existing formats are untouched. Golden test: tabulate([['tea',2]],['item','qty'],tablefmt='receipt') == the exact string above.

Round 1 · Pitch #1 · Initial novelty 3 · Initial usefulness 4

**A footer that stamps the table's widths and alignments is a fun self-describing touch. The sample just needs real widths (6+5) and a defined align→letter map.**

Novelty 3 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — _build_line passes (padded colwidths, colaligns) to a callable linefmt. Simple's with_header_hide hides linebelow when headers are present, so 'receipt' has to drop that hide. The sample's 5w+3w is wrong because MIN_PADDING=2 makes the widths 6 and 5.

**Bad trip** — Sample lies about widths: tabulate pads headers by MIN_PADDING, so the columns are 6 and 5, not 5w+3w. The callable also gets internal names like 'left' and 'decimal', not L/R, so the footer stamp is wrong on both counts.

**Cheap check** — Render the same data with tablefmt='simple', measure the rule segments, and print colaligns from a stub line callable.

## Graveyard

### Police Lineup · inversion

Villain move: you type -f girdd, it fails, you shrug and paste ugly output into the PR. Flip: a CLI --lineup flag that turns a typo into a casting call. How it works: difflib.get_close_matches picks the 3 nearest names from tabulate_formats and renders the same data in each, with captions. Sample: `#1 grid` [table] `#2 rst` [table] `#3 pipe` [table], then `pick one: -f grid`. Hook: cli.py only, and only when --lineup is passed, so default exit behavior stays the same. Bonus: fix the missing -C while in there. Golden test: run cli main on a 2-row csv fixture with -f girdd --lineup and assert three captioned tables in order.

Round 1 · Pitch #2 · Initial novelty 3 · Initial usefulness 4

**Relies on an unsupported difflib result (girdd→rst, pipe). The -f check also exits 3 before --lineup is parsed.**

Novelty 3 · Usefulness 3 · Feasibility 2

`tabulate/cli.py` — The -f check prints an error and calls sys.exit(3) inside the option loop. The difflib match quality is unverified.

**Bad trip** — difflib's 0.6 cutoff returns only 'grid' for 'girdd' because rst and pipe score far below it, so the lineup has one suspect. Worse, the in-loop -f check exits 3 before --lineup is ever parsed.

**Cheap check** — Call difflib.get_close_matches('girdd', tabulate_formats, n=3), then trace the cli.py option-loop order for '-f girdd --lineup'.

### Palmed Rule · constraint removal

How it works: a new `palmed` entry in `_table_formats` has no `linebelowheader`. Its `headerrow` callable wraps each header cell in ANSI underline (`\x1b[4m…\x1b[24m`), so the rule moves into the header text itself. Rendered: `[4mname[24m  [4mqty[24m` / `spam       42`, one line shorter than `simple`, with the rule hiding in plain sight. Hook: a DataRow callable in the TableFormat, and the existing ANSI-aware width math keeps the columns aligned. Golden test: in test_output, assert the exact escaped string, `len(lines) == rows + 1`, and that stripping ANSI gives `simple` minus its dashes. Byte-identical risk: zero, since it's a new key only.

Round 1 · Pitch #5 · Initial novelty 4 · Initial usefulness 3

**A callable header skips rstrip, so the underline runs across the padding. The 'stripped equals simple' test is false.**

Novelty 4 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — Only _build_simple_row calls rstrip. _build_row returns the callable's output unchanged.

**Bad trip** — Callable rows skip the rstrip that static rows get, so the ANSI-stripped header keeps trailing pad. The 'equals simple minus dashes' assert fails, and the underline drags across the dead space.

**Cheap check** — Strip ANSI from the palmed output and diff it line by line against simple with the rule line removed, using repr() to expose trailing spaces.

### The Prestige Footer · constraint removal

How it works: you feed the CLI a headerless CSV with `--prestige` and no names. The header step disappears, and at the bottom a `linebelow` callable reveals what tabulate's number detection decided each column was. Rendered: `spam  42  1.5` / `eggs   7  2.25` / `────  ───  ─────` / `str   int  float`. Hook: cli.py runs type detection first, then builds a TableFormat whose `linebelow` closure captures those types. The `tabulate()` signature stays untouched, so test_api stays green. Golden test: a test_cli case pipes a 2x3 CSV and asserts the last line is exactly `str   int  float`. Bonus: it also wires up the missing `-C` short flag.

Round 1 · Pitch #6 · Initial novelty 4 · Initial usefulness 4

**Labels like 'float' are wider than their columns, and the CLI would need private type detection that it doesn't import.**

Novelty 4 · Usefulness 3 · Feasibility 2

`tabulate/cli.py` — cli.py imports only _DEFAULT_FLOATFMT, _DEFAULT_INTFMT, _is_file, tabulate and tabulate_formats. There's no _column_type.

**Bad trip** — Type labels are wider than their headerless columns: 'float' is 5 chars in a 4-wide column and 'int' is 3 in a 2-wide one. The footer can't line up, and the private _column_type guess drifts from tabulate's own parsing.

**Cheap check** — Tabulate the 2x3 rows headerless, then compare each column width to len(label) for 'str', 'int' and 'float'.

### Riptint: tables that tear like receipts · recombination

How it works: a new 'torn' entry in _table_formats whose linebelow is a TableFormat callable that hashes colwidths into a deterministic jagged rip, so every table shape gets its own tear fingerprint. Verb: to riptint (rip + print), meaning to print something already torn off the roll. Bent convention: the bottom border stops being a rule and becomes a signature of the table's shape. Sample:
 item   qty
------  ---
 apple    3
 pear    12
╯╲╱╲_╱╲╯╲╱
Hook: a pure-stdlib _torn_line(colwidths, colaligns) that seeds its zigzag from sum(w*(i+1)). Add one 'torn' key; no signature change, and existing formats stay byte-identical. Golden test: test_torn() in test_output.py asserts tabulate([['apple',3],['pear',12]], ['item','qty'], tablefmt='torn') equals the string above. Add test_torn_tear_changes_with_widths(), which asserts that two tables with different widths produce different last lines.

Round 1 · Pitch #7 · Initial novelty 3 · Initial usefulness 3

**duplicate of #23**

Novelty 2 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — Same trick as #23, a decorative callable linebelow. Its hash seed sum(w*(i+1)) collides on different widths.

**Bad trip** — The seed sum(w*(i+1)) collides: widths (6,5) and (4,6) both give 16, so 'different widths give different tears' can fail. The sample tear isn't the full table width either.

**Cheap check** — Compute seeds for a few width pairs looking for collisions, and assert len(last_line) == len(first_data_row).

### Mirror Format: sabotage the reading direction · inversion

Villain move: I swap your columns and alignments so numbers hug the wrong edge and every total looks off. Flip: a new 'mirror' entry in _table_formats for right-to-left readers. Column order is reversed, and alignments are flipped so numbers still hug the edge where reading starts. How it works: the headerrow, datarow and linebelowheader callables take (padded_cells, colwidths, colaligns), reverse all three, then strip and re-justify each cell. Align mapping: {'left':'R','right':'L','center':'C','decimal':'L'}[a], so the internal align name becomes the mirrored L/R. Sample (widths 5 and 6, matching simple's MIN_PADDING math): `qty      item` / `-----  ------` / `2         tea` / `12       milk`. Hook: one new dict key; no new kwarg, so test_api stays green and existing formats stay byte-identical. Golden test: tabulate([['tea',2],['milk',12]],['item','qty'],tablefmt='mirror') == 'qty      item\n-----  ------\n2         tea\n12       milk'. Also assert the rule widths are reversed, since 6,5 becomes 5,6.

Round 2 · Pitch #9 · Initial novelty 3 · Initial usefulness 3

**Strip-and-rejustify breaks decimal alignment. It mirrors the columns but does no real bidi, so the RTL benefit is unsupported.**

Novelty 3 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — Callable rows get cells that are already padded and aligned. Re-justifying them throws away the decimal alignment computed earlier.

**Bad trip** — Strip-and-rejustify throws away decimal alignment: floats like 1.5 and 12.25 mapped to 'L' stop lining up on the point. It also mangles any cell whose padding was meaningful.

**Cheap check** — Render mirror on [[1.5],[12.25]] and check that the '.' sits in the same column on every row.

### Gutter Ticks: the whitespace starts talking · inversion

Villain move: your first table shows `rent 1200` next to `tea 2`, and at a glance 1200 reads like 12.00, so the budget sanity check passes when it shouldn't. Flip: a new 'ticked' entry in _table_formats that matches simple except for a DataRow callable that writes a superscript digit-count into the dead space just left of each numeric cell (¹ ² ³ ⁴), so orders of magnitude show up before you read the digits. How it works: the callable receives the padded cells, colwidths and colaligns. For each right- or decimal-aligned cell, it replaces the space before the first digit with the superscript matching that cell's integer digit count, then joins with simple's two-space separator and rstrips the same way simple does. Bent convention: gutter whitespace now carries data, and the widths don't change. Sample, spacing identical to simple: `item      qty` / `------  -----` / `tea        ¹2` / `rent    ⁴1200`. Honest caveat: these ticks count characters. They're not a log scale, and they skip cells that tabulate already treats as text. Hook: one DataRow callable plus simple's Line tuples. No new kwarg, test_api stays green, and existing formats stay byte-identical. Golden tests: assert the exact 4-line string, assert every line has the same len() as tablefmt='simple', and assert that deleting the superscripts gives simple's output byte for byte.

Round 3 · Pitch #17 · Initial novelty 4 · Initial usefulness 4

**duplicate of #13**

Novelty 4 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — Same mechanism as #13, a datarow callable that rewrites padded cells without changing widths. Fails when a number fills its column and leaves no space for the tick.

**Bad trip** — 'Deleting superscripts gives simple' is false: each tick replaced a space, so deleting it shortens the line by one. A number that fills its column, like 12345 under 'qty', has no space to tick at all.

**Cheap check** — Assert output.translate({ord(c): ' ' for c in '¹²³⁴⁵⁶⁷⁸⁹'}) == simple, then render [['x',12345]] with headers ['a','b'].

### Snipprint: pinking-shear rules with a stateless zigzag · recombination

How it works: a new 'pinked' entry in _table_formats whose linebelowheader and linebelow callables cut each rule like pinking shears, picking '^' or 'v' from each character's absolute x position (x % 2) across the whole line. There is no counter and no closure, so the same widths always give the same teeth, and the zigzag stays in phase across the column gaps. Verb: to snipprint (snip + print), meaning to print a table whose edges are already finished so they won't fray. Dropped step: you never pick a separator style, because the shears cut every rule the same way. Ritual: 'the fray check'. Paste the table into a PR; if the teeth come out misaligned, someone hand-edited a column. Sample (simple's MIN_PADDING gives padded header widths 6 and 5 with a 2-space gap): `item      qty` / `^v^v^v  ^v^v^` / `tea         2` / `milk       12` / `^v^v^v  ^v^v^`. The second column starts at x=8, which is even, so it opens on '^'. Hook: a pure-stdlib _pinked_line(colwidths, colaligns) that walks a running x offset; it uses DataRow('', '  ', '') for rows and an empty with_header_hide so the bottom cut always prints. One new key, no new kwarg, and existing formats stay byte-identical. Golden test: tabulate([['tea',2],['milk',12]],['item','qty'],tablefmt='pinked') == the 5 lines above. A purity test calls it twice, then on a wider table, then on the first table again, and asserts the first and third outputs match byte for byte.

Round 3 · Pitch #23 · Initial novelty 2 · Initial usefulness 3

**A decorative border with no real use. The 'fray check' doesn't detect anything.**

Novelty 2 · Usefulness 2 · Feasibility 4

`tabulate/__init__.py` — _format_table treats an empty with_header_hide as hiding nothing, so any lineabove slot prints. That risks a stray top rule.

**Bad trip** — An empty with_header_hide also un-hides lineabove. If simple's Line is reused there, a stray dashed top rule appears and the 5-line golden becomes 6 lines.

**Cheap check** — Render the two-row sample and assert len(out.splitlines()) == 5 with the first line equal to the header.

### Liftset: the table casts a drop shadow · recombination

How it works: a new 'lifted' entry in _table_formats whose datarow callable joins the padded cells and appends ' ▐'. Its linebelow callable draws a row of '▀' shifted one column right, so the data looks like a card raised off the terminal. The header stays flat, so the card appears to lift off its label. Verb: to liftset (lift + typeset), meaning to set a table so it hovers. Dropped step: no borders at all, because the shadow implies the edges. Ritual: 'the lift'. Only a table marked final in review gets liftset; drafts stay flat 'simple'. Sample (padded widths 6 and 5, so rows are 13 wide plus 2 for the shadow): `item      qty` / `------  -----` / `tea         2 ▐` / `milk       12 ▐` / ` ▀▀▀▀▀▀▀▀▀▀▀▀▀▀`. Hook: one DataRow callable plus one Line callable, sized as sum(colwidths) + 2*(n-1) + 2. It reuses simple's header Line tuples and sets with_header_hide=[] so the shadow always lands. Byte-identical risk: zero, since it's a new key only. Golden test: tabulate([['tea',2],['milk',12]],['item','qty'],tablefmt='lifted') == the 5 lines above. A second assert checks that every data line and the shadow line have the same len(). A third asserts that stripping ' ▐' from the rows and dropping the last line gives tablefmt='simple' with its padding intact.

Round 3 · Pitch #24 · Initial novelty 3 · Initial usefulness 3

**with_header_hide=[] plus simple's lineabove prints an extra dashed top rule. The golden and strip-to-simple asserts both fail.**

Novelty 3 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — _format_table: hidden = with_header_hide only if it's truthy, so [] hides nothing and lineabove prints.

**Bad trip** — Setting with_header_hide=[] while reusing simple's Line tuples prints simple's top dash rule. The output gains a line, and the strip-to-simple assert fails before the shadow math matters.

**Cheap check** — Count the lines of the 'lifted' output (expect 5) and check that line 0 is the header, not '------  -----'.

### Condition Report Format · cross-domain analogy

New 'registrar' TableFormat whose callable lines stamp a museum accession tag: line_above renders 'ACC. 2026.0412 | 3 cols × 5 rows | condition: GOOD', and line_below lists 'losses' — truncated cells from maxcolwidths, empty cells, and ANSI 'stains' found during tabulation. Works like a conservator's intake sheet: the table is the object, its flaws get catalogued, not hidden. Hooks in as one _table_formats entry with callables reading widths/aligns; golden test asserts a 2x2 table with one None cell yields 'losses: 1 (row 2, col b)'. Zero signature change.

Round 1 · Pitch #3

**Unverified premise.**

Novelty 4 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — Line callables only get widths and aligns. They can't see row counts, None cells, truncation or ANSI. A date-based tag breaks golden tests.

### Loan Slip CLI · cross-domain analogy

New CLI flag --on-loan-to NAME wraps any format's output in a lending frame: a top rule reading 'ON LOAN FROM tabulate' and a bottom rule 'RETURN BY: next run'. The twist: inverting tabulate's silent fallback, unknown -f names get loaned the 'simple' style with a visible slip ('requested: fancy_moss, lent: simple'). The fallback becomes a gallery placard, not a secret. Lives purely in cli.py post-processing, so every format stays byte-identical; golden test pipes csv with -f bogus --on-loan-to lab and checks the placard. Bonus: fix the missing -C while you're in there.

Round 1 · Pitch #4

**Unverified premise.**

Novelty 3 · Usefulness 2 · Feasibility 3

`tabulate/cli.py` — The CLI rejects an unknown -f with exit 3. Only the API falls back silently. The 'inverting fallback' premise is wrong for the CLI.

### Chorusing: the header comes back like a refrain · recombination

How it works: a CLI flag --chorus N re-sings the header every N rows, inserting SEPARATING_LINE plus the header row, so long jsonl streams never lose their column names while scrolling. Verb: to chorus (scroll + sing along), meaning the header comes back before you miss it. Bent convention: the header becomes a repeating refrain instead of a single one-time label. Sample (--chorus 2):
name  hp
----  --
bat    4
rat    2
----  --
name  hp
----  --
elf    9
Hook: tabulate/cli.py chunks the rows before calling tabulate(), so the core is untouched and test_api stays green. Fix the missing -C in the same patch. Golden test: test_cli_chorus() pipes 3 jsonl rows through '-f simple --chorus 2' and asserts the output above. Also assert that --chorus 0 output is byte-identical to the output with no flag.

Round 1 · Pitch #8

**Unverified premise.**

Novelty 3 · Usefulness 4 · Feasibility 3

`tabulate/cli.py` — Header rows injected as data would go through type detection. 'hp' would turn the column into text and change the number alignment shown in the sample.

### Tratteggio: visible inpainting for blank cells · cross-domain analogy

How it works: a new 'tratteggio' entry in _table_formats uses a DataRow callable that gets the padded cells, finds the all-whitespace ones, and fills each to its exact width with vertical hatching. It borrows the conservator's trick of inpainting a loss in fine lines: from a distance the table reads whole, but up close you can see what was restored. Dropped step: you never pick a missingval, because the format restores the gap itself. Ritual: 'the squint test'. Before merging, the reviewer squints, and any hatching they can still read means data that needs a source. Sample: `item  qty` / `----  ---` / `tea   |||` / `figs   12`. Hook: one DataRow callable for datarow, with the 'simple' Line tuples reused for the rules. No new kwarg, so test_api stays green and existing formats stay byte-identical. Golden test: tabulate([['tea',None],['figs',12]],['item','qty'],tablefmt='tratteggio') == the sample. A second test pins that ANSI-only cells are not hatched.

Round 2 · Pitch #11

**Unverified premise.**

Novelty 4 · Usefulness 2 · Feasibility 4

`tabulate/__init__.py` — A datarow callable does get blank padded cells, because None becomes missingval ''. The sample is wrong, though: simple-style headers add MIN_PADDING, so the columns are 6 and 5 wide, not 4 and 3.

### Crate Seal: a tamper-evident stamp drawn from the cells · cross-domain analogy

How it works: a 'sealed' TableFormat runs the cell data into the stamp. Its datarow callable folds each row's padded cells into a running zlib.crc32. The lineabove callable resets the closure. Then linebelow, which _format_table renders last, stamps the final 4 hex digits into the bottom rule. It borrows the registrar's crate seal: a loaned object travels sealed, and the receiving courier checks the seal before opening anything. Dropped step: no accession date and no number, so the seal is identity by content alone and the output stays deterministic. Ritual: 'break the seal'. The reviewer reruns the command, and if the hex differs, someone hand-edited the pasted table. Sample: `+------+-----+` / `| tea  |   2 |` / `| figs |  12 |` / `+--- seal 3F9C ---+` (the hex shown is illustrative). Hook: the datarow and linebelow callables share one closure in a single _table_formats entry. Thread-safety caveat: build the TableFormat per call through a small factory. Golden test: compute the expected hex in the test from zlib.crc32 of the joined cells, assert the last line, and assert that swapping 2 and 12 changes the seal.

Round 2 · Pitch #12

**Unverified premise.**

Novelty 4 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — linebelow is rendered last, so stamping the seal there works. But a named format resolves through _table_formats.get to one shared object, so a per-call factory isn't possible without changing core code. The seal line is also wider than the table.

### Stitchlist: rows sewn shut · recombination

How it works: a new 'stitched' entry in _table_formats with a linebetweenrows callable that sews a running stitch exactly sum(colwidths)+gaps wide, and shifts the stitch one character on every call so the seams zigzag down the table. Verb: to stitchlist (sew + list), meaning to print rows that look basted together. Bent convention: row separators stop being identical rules and become a seam that moves as you read. Tear length matches total width: the 10-char table gets a 10-char stitch with no overhang. Sample: `item   qty` / `-----  ---` / `apple    3` / `-.-.-.-.-.` / `pear    12` / `.-.-.-.-.-` / `fig      1`. Hook: _stitch_line(colwidths, colaligns) is a closure with a call counter, and the lineabove callable resets that counter so module-level state never leaks between calls. One new key, no signature change, and every existing format stays byte-identical. Golden test: test_stitched() asserts the exact string above and that every stitch line has the same len() as the header line. test_stitched_resets() calls tabulate twice and asserts both outputs are identical.

Round 2 · Pitch #15

**Unverified premise.**

Novelty 3 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — A simple-style with_header_hide drops lineabove when there are headers, so the counter reset never fires. A line callable can't return None, because join would fail. The sample's widths ignore MIN_PADDING.

### Sumscribe: the table signs its own total · recombination

How it works: a CLI flag --sumscribe appends SEPARATING_LINE plus a Σ row with the stdlib sum of every numeric column, and leaves non-numeric columns blank. The existing rule-rendering logic draws the line. Verb: to sumscribe (sum + transcribe), meaning to copy a table and tally it in one pass. Bent convention: tabulate stops being a pure renderer and becomes a quiet bookkeeper, without touching core. Sample: `name   hp   mp` / `-----  --  ---` / `bat     4  1.5` / `rat     2  2.25` / `-----  --  ---` / `Σ       6  3.75`. Hook: tabulate/cli.py only. It reuses tabulate's own number detection on parsed rows before calling tabulate(), so test_api stays green. Wire up the missing -C in the same patch. Golden test: test_cli_sumscribe() pipes a 2-row csv through '-f simple --sumscribe' and asserts the last line is 'Σ' followed by 6 and 3.75. It also asserts that output without the flag is byte-identical to today's output.

Round 2 · Pitch #16

**Unverified premise.**

Novelty 2 · Usefulness 4 · Feasibility 4

`tabulate/cli.py` — _pprint_file can append rows before calling tabulate(), and _format_table turns SEPARATING_LINE into a rule. The sample is wrong, though: the header widths should be 4 each, and the floats should be decimal-aligned.

### Compass Rule: the dashes point where the text leans · inversion

Villain move: every value in a column happens to be the same width, so you can't tell whether tabulate right-aligned it. Then you add one long value and the whole column jumps, right in the middle of the demo. Flip: a new 'compass' entry in _table_formats whose linebelowheader is a callable that bends each column's rule into an arrow pointing at its alignment edge: left `◂────`, right `────▸`, center `◂──▸`, decimal `──·──`. How it works: the callable maps colaligns to an arrow template stretched to the exact colwidth, joins the arrows with simple's two-space gap and rstrips like simple does. The rule shows tabulate's alignment decision rather than leaving you to guess it. Bent convention: the header rule stops being decoration and becomes a legend. Sample: `item    qty` / `◂───  ──▸` / `tea      2` / `figs    12`, with widths following simple's MIN_PADDING math. Honest caveat: it reports the align tabulate computed, including numalign defaults. It doesn't detect what you intended. Hook: a single Line-returning callable, with every other slot copied from simple. No signature change and no edits to existing formats. Golden tests: assert the exact string for a mixed str/int table, assert that colalign=('center','decimal') yields `◂──▸` and `──·──` segments, and assert that len(rule) == len(simple's rule) for the same data.

Round 3 · Pitch #18

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — A callable linebelowheader gets widths and aligns. But numbers default to decimal, not right, and MIN_PADDING makes the widths 6/5, not 4/3. The sample is wrong.

### Pentimento: X-ray the overpaint · cross-domain analogy

Registrar trick: conservators X-ray a canvas to find the pentimento, the first brushstroke painted over. Thrown out: 'the rendered cell is the truth' and 'one row = one line'. How it works: a CLI flag --xray renders each column alone with tablefmt='plain', compares every rendered value to the raw input string, and where tabulate repainted it, rebuilds the cell as a multiline 'shown\n╰raw'. Sample (csv `id,qty` / `007,2.50`, -f simple --xray, real widths 4 and 5): `id    qty` / `----  -----` / `7     2.5` / `╰007  ╰2.50`. Caveats on exhibit: once the cell holds an underlayer it's a string, so the numbers lose right-align; a custom --missingval counts as overpaint, so a blank shows `—` / `╰∅`; blank lines inside multiline cells stay unmarked. Hook: cli.py only, and existing multiline handling does the layout. No kwarg, test_api green, byte-identical without the flag. Golden test: test_cli_xray pipes that csv and asserts the four lines above. A twin test pipes an untouched `a,b` / `x,y` and asserts the output equals plain -f simple, because no repaint means no ghosts.

Round 3 · Pitch #19

**Unverified premise.**

Novelty 4 · Usefulness 3 · Feasibility 3

`tabulate/cli.py` — The CLI has no missingval option, and headers need -1. Simple is in multiline_formats, so the stacked cells would render. The --missingval caveat is unverified.

### Reversibility Clause: --unframe · cross-domain analogy

Registrar trick: every treatment must be reversible, so a good restorer can take the fill back out. Thrown out: 'tabulate only flows one way' and 'pasted output is a dead end'. How it works: --unframe reads a pasted simple or pipe table from stdin, uses the dash rule as a ruler (each run of dashes marks one column's exact span), slices every line on those spans, strips the cells, and writes csv. Sample: in `item      qty` / `------  -----` / `apple       3` / `pear       12` (spans 0-6 and 8-13). Out: `item,qty` / `apple,3` / `pear,12`. Placard on stderr when the round trip was lossy: `irreversible: 2.50→2.5 (row 1, qty)`. Caveats: multiline rows break the slicer, so it refuses with `unframe: multiline object, handle by hand`; pass the same --missingval and those cells come back blank, otherwise `—` returns as a literal value. Hook: cli.py, a new reader next to rsv/csv/jsonl, and the core is untouched. Golden test: csv → -f simple → --unframe == the original csv for a 2x2 fixture. Bonus: wire up the missing -C.

Round 3 · Pitch #20

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 2

`tabulate/cli.py` — A new reader could sit next to rsv/csv/jsonl. But a pasted table can't reveal that 2.5 was once 2.50, and the CLI has no missingval flag. The lossy placard is unverified.

### Cut and Restored Rope: --rope N · constraint removal

How it works: cli.py cuts each overlong cell at N display columns before calling tabulate(), stamps a ✂k marker at the cut, then prints the cut-off tails as numbered footnotes under the table. The vanished step is picking maxcolwidths and squinting at wrapped rows. The work went into the footnotes: the rope looks cut, and the full text is restored at the bottom. Bent convention: truncation stops being lossy and becomes a reveal. Sample (--rope 6): `item      qty` / `--------  ---` / `tea ce✂1    2` / `figs       12` / `✂1 …remony kit`. Cut rules: measure with wcwidth when it's installed so a wide glyph is never halved. Step over ANSI escapes so no cut lands mid-escape, and close open colors with \x1b[0m. rstrip each tail so footnotes don't carry padding. Honest leak: the footnotes still reveal each cell's full length. Hook: cli.py only, so the core, the signature and test_api are untouched. Without the flag, output is byte-identical. Golden test: test_cli_rope pipes a 2-row csv with '-f simple --rope 6' and asserts the five lines above. Twin tests: a red ANSI cell cut at 3 keeps a closing reset, and a CJK cell is never split mid-glyph.

Round 3 · Pitch #21

**Unverified premise.**

Novelty 3 · Usefulness 4 · Feasibility 3

`tabulate/cli.py` — CLI pre-processing before tabulate() fits. But MIN_PADDING makes the qty rule 5 dashes, not 3. The sample output is wrong.

### Sawing the Table in Half: --fold W · constraint removal

How it works: when the rendered table is wider than W, cli.py saws off the rightmost columns that don't fit. They reappear as a second panel below, with column 1 repeated as the key, so you never scroll sideways. The vanished step is the horizontal scroll, or dropping columns by hand. The work went into a column-packing pass: add up wcwidth-aware widths left to right, then split the columns into panels and render each one with the same -f. Bent convention: wide tables stack top to bottom instead of left to right. Sample (--fold 14): `name  hp  mp` / `----  --  --` / `bat    4   1` / `rat    2   3` / `⋯ sawn ⋯` / `name  xp` / `----  --` / `bat   90` / `rat   12`. Width math: rstrip each line, strip ANSI before measuring, and use wcwidth so emoji and CJK cells count as 2. Honest leak: each panel shows its own column widths, so cell lengths still leak across panels. Hook: cli.py only, with one tabulate() call per panel. If the table fits within W, the output is byte-identical to today's. Golden test: test_cli_fold pipes a 4-col csv with '-f simple --fold 14' and asserts the nine lines above, and that every line is no wider than 14 after rstrip. A second test checks that --fold 999 matches the output with no flag.

Round 3 · Pitch #22

**Unverified premise.**

Novelty 3 · Usefulness 4 · Feasibility 3

`tabulate/__init__.py` — With headers, simple pads columns to 6/4/4, so the sample's 4/2/2 and its 14-col fold point are wrong. The per-panel tabulate() calls are feasible.

## Integration

**Try to disprove Add a 'redacted' table format that masks cell values**

Falsify the one claim the idea rests on: 'redacted' keeps the exact shape of 'simple'. Render a 3-row adversarial fixture with both formats: [['apple',3],['\x1b[31mred\x1b[0m',12],['日本',-1.5]] with headers ['item','qty']. Strip the ANSI escapes with tabulate's own _ansi_codes regex, then compare each line pairwise. Kill it if any of these happen: (1) any line's display width differs from 'simple' by more than 0 columns (wcwidth if installed, len otherwise); (2) any byte of an ANSI escape becomes █; (3) any line ends in trailing whitespace; (4) the header or rule lines differ from 'simple' byte for byte; (5) the separator is not the two spaces 'simple' uses. The plain summary's single-space sample looks like a typo, and this test should settle it. Any one hit means the 'free width math' claim is false.

**First step** — One commit, test only: add test_redacted_shape_parity to test/test_output.py. It runs the fixture above through tablefmt='simple' and tablefmt='redacted' and asserts per-line width parity and no trailing spaces. It also asserts the golden string 'item      qty\n------  -----\n█████       █\n████       ██'. The test is expected to fail until the _table_formats['redacted'] entry and the _redact_row callable land in the next commit.
