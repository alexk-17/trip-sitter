# Trip report

what feature would make this table library weirdly delightful?

**Partial trip** — time ran out during sitter.

## Set & setting

Pitch one weirdly delightful feature for tabulate that fits its formats and rendering pipeline.

Assumes the pure-Python, near-zero-dependency style stays. Prefer a new TableFormat entry or a callable row/line hook over growing tabulate()'s signature. Existing outputs must stay byte-identical. Any new kwarg needs the signature test updated. ANSI and wide-character width rules still apply.

**Success** — A single concrete feature pitch: what the user sees, which hook it uses (format registry, TableFormat callable, or CLI flag), and one golden-output test that would prove it, with existing tests unchanged.

**Repo facts**

- `tabulate/__init__.py` — Only public names are tabulate, tabulate_formats and simple_separated_format.
- `tabulate/__init__.py` — tablefmt also takes a TableFormat namedtuple. Unknown format names quietly fall back to 'simple'.
- `tabulate/__init__.py` — TableFormat has 4 line slots and 2 row slots. Each can be None, a Line/DataRow, or a callable given widths and aligns. This is the main extension hook.
- `tabulate/__init__.py` — Formats live in the _table_formats registry, with a separate multiline_formats map. 'github' is an alias of 'pipe'.
- `tabulate/__init__.py` — _format_table builds the output line by line: line above, header, rows, then line below. SEPARATING_LINE rows become rules. An HTML table comes back as a Jupyter-renderable str subclass.
- `tabulate/__init__.py` — Width handling strips ANSI codes, measures wide CJK characters when wcwidth is present, and wraps text with a custom TextWrapper via maxcolwidths.
- `test/test_api.py` — A test pins tabulate()'s exact parameter list and defaults. Any new kwarg breaks it unless the test is updated.
- `tabulate/cli.py` — The CLI uses getopt with -f/--format and -F/--float flags. It reads delimited text, CSV and JSONL files.
- `test/test_output.py` — Most behaviour is covered by golden-string output tests, one or more per format, with ANSI and wide-character cases.
- `pyproject.toml` — Requires Python 3.10+. Its only dependency is the optional wcwidth extra for wide characters.

**Boundaries**

- Read-only ideation: no file edits, no running code, no network
- Stay inside this repo; no personal details, credentials or absolute paths
- Don't break the public API or existing format outputs
- No new required dependencies
- Trip language is metaphor only; no substances or real doses
- Keep private data private. Never run proposed code.

## Sitter loop

Rounds used 3 · adaptive dose · stopped at time budget

**inversion** · 2 → 2 → 1

- Round 1 · hold — '-f ?' used to render as simple, so say that change is OK. Drop the duplicate github/pipe output.
- Round 2 · sober up — Don't break the public API. Unknown -f now exits 3; rendering 'simple' changes CLI behaviour.
- Round 3 · hold — Real pain, honest fix. Pin the exact stderr wording and say what happens when several columns are reshaped.

**cross-domain analogy** · 2 → 2 → 3

- Round 1 · hold — Define each label field exactly. Say what happens when the label is wider than the table.
- Round 2 · trip more — Recompute the golden from real widths and the default decimal alignment. Right now the test contradicts itself.
- Round 3 · hold — Clean and correct. Say which slot holds the callable and what happens when headers exist.

**constraint removal** · 2 → 2 → 3

- Round 1 · hold — Strongest so far. Say what the ruler shows past 9: wrap, tens marks or ticks.
- Round 2 · trip more — Too close to Tape Measure. Name the separator and padding so the 12 checks out.
- Round 3 · hold — Surprising and readable. Spell out the no-rstrip rule and what the header and rules look like.

**recombination** · 2 → 2 → 2

- Round 1 · hold — Say whether the hash covers the data or the rendered text. That decides if format changes change the glyphs.
- Round 2 · hold — Say how the header and rule lines line up with the 2-glyph prefix.
- Round 3 · trip more — Recompute the golden with header padding included, and pick one separator.

**Bad trips caught** · 1

- Round 2 · Typo Whisperer — Don't break the public API. Unknown -f now exits 3; rendering 'simple' changes CLI behaviour.

## Keepers

None yet.

## Wildcard

None yet.

## Graveyard

### Tratteggio · cross-domain analogy

Borrowed from Italian restorers, who fill paint losses with fine vertical hatching so a repair stays visible. A new 'tratteggio' TableFormat whose DataRow callable spots cells left blank by missingval and fills them with ╵╵╵ hatching to the exact column width. Width math stays ANSI- and wcwidth-safe. Gaps read as honest restoration instead of silence. One-liner: missing data is shown as conserved damage. Golden test: tabulate([['vase',None]], headers=['obj','age'], tablefmt='tratteggio') matches a pinned string with a ╵╵╵ age cell. Registry-only addition, so every existing golden test stays untouched.

Round 1

**Unverified premise.**

Novelty 5 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — The DataRow callable only gets padded strings, widths and aligns. It can't tell a missingval cell from an empty string.

### Tearprint: the 'receipt' tablefmt · recombination

Tearprint (v.): to print a table and tear it off in one motion. A new _table_formats entry, 'receipt', whose linebelow is a TableFormat callable that turns the column widths into a perforation like '- - ✂ - - - -' sized to the full table width. linebelow is the hook. Only tablefmt='receipt' renders differently, so every existing output stays byte-identical and the signature test is untouched. The scissor is counted as wide when wcwidth is present, so the cut line stays flush. Golden test: tabulate([['spam', 42]], headers=['item', 'qty'], tablefmt='receipt') ends in a scissor line whose display width exactly matches the header rule.

Round 1

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — The linebelow callable gets widths. The claim that wcwidth counts ✂ as wide is unverified and probably false.

### Typo Whisperer · inversion

Villain minute: you type -f girhub, get a silent 'simple' table, and ship it. Flip: when cli.py sees an unknown -f name, stdout still renders 'simple' byte-for-byte, and stderr whispers the nearest names via stdlib difflib, with aliases collapsed so 'github' and 'pipe' show as one line. -f '?' now lists every format instead of rendering simple, which is an accepted change. One line: the fallback stays, but it confesses. Hook: a CLI branch, with the library and signature test untouched. Golden test: a CLI run with -f girhub on a 1x1 CSV asserts stdout equals the 'simple' golden and stderr equals 'did you mean: github/pipe?'.

Round 2

**Don't break the public API. Unknown -f now exits 3; rendering 'simple' changes CLI behaviour.**

Novelty 2 · Usefulness 2 · Feasibility 4

`tabulate/cli.py` — The -f branch already rejects names outside tabulate_formats, prints to stderr and exits 3. There's no silent fallback in the CLI. The difflib output is unverified.

### Crate Stencil · cross-domain analogy

Borrowed from art shippers, who stencil handling marks on loan crates so movers know which way is up. A new 'crate' registry entry uses a lineabove callable that stamps one mark centred over each column. Field 1, mark: '←' for align 'left', '→' for 'right', '↔' for 'center', '·' for 'decimal', and '?' for anything else. Field 2, fill: '░' padded to the exact column width. A label wider than its column never widens the table. If the column is narrower than the mark's display width, which matters for wide glyphs under wcwidth, the mark degrades to '^', and to nothing for width 0. One-liner: the top border tells you how to carry each column. Golden test: tabulate([['ab',1]], tablefmt='crate') == '░←░ ░→\nab   1' for that exact layout. No new kwarg, so the signature test is untouched.

Round 2

**Unverified premise.**

Novelty 3 · Usefulness 2 · Feasibility 4

`tabulate/__init__.py` — A lineabove callable gets (padded widths, colaligns). But numbers default to 'decimal', so column 1 gets '·', not '→'. The golden segment widths don't match the row either.

### Shove Marks · constraint removal

Trick: alignment happens offstage and leaves no trace. A 'shove' format's linebelowheader callable reads aligns and turns each column's rule into the push that moved it: left '◀───', right '───▶', center '─▶◀─', decimal '──•─', each sized to the exact width. The header rule shows which way each column was pushed. Registry-only, no new kwarg, so existing outputs stay byte-identical. Test: tabulate([['a',1]], headers=['x','n'], tablefmt='shove') has '◀' under x and '▶' under n.

Round 2

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — A linebelowheader callable gets colaligns, but a numeric column defaults to 'decimal', so 'n' gets '──•─', not '▶'. Width-3 truncation of the 4-char glyph is undefined.

### Undertitle: the 'spine' tablefmt · recombination

Undertitle (v.): to underline and title in one stroke. The bent convention is that the header row disappears into the rule. A 'spine' registry entry has a headerrow callable that writes each label into a run of '─' sized to that column's padded width, joined by '┬'. linebelowheader is None. You get the header and the border on one line. There's no hashing, only width math, so ANSI and wcwidth rules still hold, and a CJK label takes its true width in the rule. Hook: TableFormat header callable plus a registry entry, and the signature test is unchanged. Golden test: tabulate([['vase',3]], headers=['obj','age'], tablefmt='spine') starts with '─obj──┬─age─'.

Round 2

**Unverified premise.**

Novelty 4 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — A headerrow callable gets padded headers and widths, so it can do this. With MIN_PADDING=2, both columns are width 5, but the golden shows unequal segments of 6 and 5.

### Cliff Edge · inversion

Villain minute: a 140-char table wraps in an 80-col terminal and turns to confetti. Flip: a 'cliff' registry entry whose linebelow callable sums widths plus separators. It draws a quiet rule with a single '╳' at column 80 and names the first column that crosses it: '──────╳ amount falls off'. If the table fits, it's a plain rule. CJK widths count true under wcwidth. One line: the table warns you where it will break. Hook: TableFormat callable, no new kwarg. Golden test: tabulate([['a'*70,'b'*20]], headers=['note','amount'], tablefmt='cliff') ends in a pinned line with '╳' at col 80.

Round 3

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — Line callables get only (padded widths, aligns). Header names never reach linebelow, so 'amount falls off' can't be built.

### Thumbtab: the 'thumbtab' tablefmt · recombination

Thumbtab (v.): to skim and bookmark in one motion, like a dictionary's cut-in letter tabs. A new 'thumbtab' registry entry has a DataRow callable that adds a 2-glyph tab to each row: the first cell's initial, uppercased, then '▌', so 'apple' becomes 'A▌'. Prefix alignment: the headerrow callable adds two spaces, and every Line callable (above, belowheader, below, and SEPARATING_LINE rules) adds two of its own fill glyph, so '──' sits over 'A▌' and every column stays flush. With wcwidth, a CJK initial already measures 2, so it fills the tab alone and drops the '▌'. ANSI is stripped before the initial is picked. Hook: TableFormat callables plus a registry entry, no new kwarg, signature test untouched. Golden test: tabulate([['apple',1],['bean',2]], headers=['k','n'], tablefmt='thumbtab') pins '  k      n\n──────── ─\nA▌apple  1\nB▌bean   2', and every existing golden stays byte-identical.

Round 3

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — The hooks fit, but headers add MIN_PADDING=2, so column n is 3 wide. The golden's widths, rule glyph and separator don't match.

## Still in orbit

### Barcode Ruler · inversion

New 'barcode' format whose linebelow callable turns the column widths into a bar-pattern rule, so a silently reshaped table shows up as a changed stripe. Hook: TableFormat callable plus a registry entry, no new kwarg. Test: a golden string for [[1,'ab']] whose bottom rule matches a fixed glyph pattern.

Round 1 · Initial novelty 3 · Initial usefulness 2

**Bad trip** — The stripe encodes only column widths, so a cell edit that keeps every width the same leaves the barcode unchanged. The pitched drift detection never fires.

**Cheap check** — Render [[1,'ab']] and [[2,'cd']] and diff the bottom rules. If they are identical, it's decoration.

### Tasting Menu · inversion

Villain move: a typo like 'girhub' silently drops you into 'simple'. Flip: `tabulate -f '?' data.csv` renders the table once in every format in tabulate_formats, each under its name as a header. Hook: a CLI branch in cli.py; the library is untouched. Test: a golden CLI run on a 1x1 CSV that checks the order of the format headers.

Round 1 · Initial novelty 3 · Initial usefulness 4

**Bad trip** — An unquoted -f ? is a shell glob. It expands to any 1-char filename in the cwd, so the tasting menu silently renders one wrong format or none.

**Cheap check** — In a dir containing a file named 'a', run echo -f ? and see if it prints 'a'.

### Tombstone Label · cross-domain analogy

Borrowed from the museum wall label, the 'tombstone' that lists an object's accession number, medium and dimensions. A 'vitrine' TableFormat draws a box, and its linebelow callable turns the closing rule into a catalogue caption built from widths and aligns, e.g. 'Acc. T.3 · grid on terminal · W 6+4+5 · L,R,C'. The bent convention: the table's bottom border is the object's provenance label. One-liner: the last line catalogues the table itself. Golden test: tabulate([[1,'a']], tablefmt='vitrine') equals a frame ending in that exact label. No new kwarg, so the signature test is unchanged.

Round 1 · Initial novelty 4 · Initial usefulness 3

**Bad trip** — For tiny tables the caption is far wider than the frame, and 'Acc. T.3' has no source because the callable gets no row count or counter. The label is either clipped garbage or made up.

**Cheap check** — For [[1,'a']], compare len(label) to len(top border) and trace where the '3' comes from.

### Tape Measure · constraint removal

The magician reveals the invisible step: column measuring. A new 'tape' registry entry uses a linebelow callable that turns the widths tabulate already computed into a counting ruler under each column. tabulate([['ab','cde']], tablefmt='tape') == 'ab  cde\n12  123'. Wide characters show their true width: '日本' gets '1234' when wcwidth is installed. No new kwarg, and every existing golden output stays byte-identical.

Round 1 · Initial novelty 3 · Initial usefulness 4

**Bad trip** — Rulers past width 9 are ambiguous. '1234567891' reads as a count of 1, not 10, so the reveal lies on the columns where it matters most.

**Cheap check** — Render a 12-char cell and read the ruler aloud. If the last mark doesn't say 12, it fails.

### Menu Leaders · constraint removal

The column separator vanishes, and the gap fills itself with dot leaders like a diner menu. A 'menu' registry entry uses a DataRow callable that swaps the padding spaces after a left-aligned cell and the separator for dots. tabulate([['tea',3],['coffee',12]], tablefmt='menu') == 'tea.....3\ncoffee.12'. Dots fill only the measured padding, so ANSI and CJK widths hold. tabulate_formats gains one name, and the API signature test stays untouched.

Round 1 · Initial novelty 4 · Initial usefulness 4

**Bad trip** — The right-aligned 3 arrives padded as ' 3'. Swapping only the left cell's padding and the separator gives 'tea.... 3', not the pinned 'tea.....3'.

**Cheap check** — Hand-build row 1: 'tea   ' to dots, then the separator to a dot, then ' 3'. Compare to the golden string.

### Glyphsum: a CLI fingerprint footer · recombination

Glyphsum (v.): to checksum a table and sign it in one motion. A new -G/--glyphsum flag in cli.py hashes the rendered table with stdlib hashlib and adds an 8-glyph footer built from the hash, such as '▚▞▖▜▙▗▛▘'. Two tables that differ by one cell get different glyph signatures you can compare by eye. The hook is a CLI flag, so tabulate() is untouched. There are no new dependencies and default output is unchanged. Golden test: run the CLI with -G on a fixed CSV and assert the last line equals one pinned glyph string. Flip one cell and assert the last line differs.

Round 1 · Initial novelty 4 · Initial usefulness 3

**Bad trip** — The quadrant glyphs crash with UnicodeEncodeError on non-UTF-8 stdout, such as a Windows console or a piped C locale. -G kills the whole run.

**Cheap check** — Run the CLI with -G under PYTHONIOENCODING=ascii.

### Mirror Mode · inversion

Villain minute: your right-to-left data reads backwards, with the key column stranded on the far left. Flip: a new 'mirror' registry entry whose headerrow and datarow callables reverse the cells, widths and aligns together, so the table reads right to left. Left-aligned becomes right-aligned, and ANSI and wcwidth widths are reused untouched. One line: the bent convention is column order itself. Hook: TableFormat row callables, no new kwarg. Golden test: tabulate([['a','bb']], headers=['x','yy'], tablefmt='mirror') equals a pinned string with 'yy' first, and every existing golden test stays byte-identical.

Round 2 · Initial novelty 3 · Initial usefulness 3

**Bad trip** — Only the rows get reversed. Rules built from colwidths keep the original order, so with unequal widths the header rule sits under the wrong columns.

**Cheap check** — Render headers ['x','yy'] in simple style and check the dash runs line up under 'yy  x'.

### Window Mat · cross-domain analogy

Borrowed from paper conservators, who float a print in a bevelled mat window and pencil the inventory number on the mat, not on the art. A 'mat' format wraps the table in a bevelled frame. Its lineabove callable draws '╱' bevels, and its DataRow callable adds a 1-char mat margin. Its linebelow callable pencils a label into the lower-right mat. The label has exactly three fields joined by ' · '. Field 1, 'C{n}': the column count, len(widths). Field 2, 'W{t}': the inner width, sum(widths) plus the separators. Field 3, 'A{codes}': one letter per column from aligns, L/R/C/D. If the label is wider than the mat, the table never grows. Fields drop from the right (A, then W) until the label fits. If 'C{n}' alone still overflows, it is clipped to the mat width minus 1 and ends in '…'. Golden test: tabulate([[1]], tablefmt='mat') ends in a mat line whose label is exactly 'C1…' or 'C1 · W1', pinned. Existing formats stay byte-identical.

Round 2 · Initial novelty 3 · Initial usefulness 2

**Bad trip** — For [[1]] the mat is too narrow even for 'C1'. Clipping to width minus 1 leaves a bare '…', which matches neither pinned option. The fit rule also ignores the margin width.

**Cheap check** — Compute the mat inner width for [[1]] by hand and apply the clip rule. Compare to 'C1…'.

### Mainframe Scale · constraint removal

Trick: the step where you count characters by hand is gone. New 'scale' registry entry whose lineabove callable sums widths plus separators and prints a continuous ISPF-style column ruler across the full line, '----+----1----+----2'. Past 9 there is no wrap: every 5th cell gets '+' and every 10th gets the tens digit, with '0' at 100 and the cycle restarting. Wide CJK cells count 2 when wcwidth is present, so `cut -c` lands true. Test: tabulate([['abcdef','ghijk']], tablefmt='scale') starts with '----+----1--' over the 12-column row.

Round 2 · Initial novelty 2 · Initial usefulness 4

**Bad trip** — The callable never sees the separator. 'simple' uses two spaces, so the row is 13 wide while the ruler assumes 12, and every tick after column 1 is off by one.

**Cheap check** — Assert len('abcdef  ghijk') == len(ruler).

### Rollprint: the 'roster' tablefmt · recombination

Rollprint (v.): to take roll call and fingerprint each row in one motion. A new 'roster' registry entry whose DataRow callable prepends a 2-glyph tag like '▚▖' to every row, hashed with stdlib hashlib. The hash covers the data: each cell's formatted value after ANSI stripping and padding trim, never borders, padding or alignment. Rows keep their glyphs when you re-sort, widen or realign the table. Floatfmt changes do change them, because a rounded value is a different value. One-liner: every record wears its own face. Hook: TableFormat row callable plus a registry entry, with no new kwarg. Golden test: tabulate([['a',1],['b',2]], tablefmt='roster') pins two tags. Reversing the rows swaps the lines, but each tag stays with its row.

Round 2 · Initial novelty 4 · Initial usefulness 3

**Bad trip** — Two glyphs from a 16-glyph quadrant set give about 256 tags. By the birthday paradox, distinct rows collide by around 20 rows, so 'every record wears its own face' is false.

**Cheap check** — Tag 30 distinct rows and count unique tags.

### Zero Witness · inversion

Villain minute: your ZIP column '02134' renders as 2134. Numparse ate the zero and nobody noticed. Flip: the CLI compares each parsed cell to its raw text. If a column lost characters (leading zeros, '1.50' to 1.5, '1e3' to 1000), stdout stays byte-identical and stderr names the column: 'zip: 3 cells reshaped, try -P'. The new -P flag passes disable_numparse=True. One line: numbers can't change quietly anymore. Hook: CLI flag plus check in cli.py, library and signature test untouched. Golden test: a CSV with '007' asserts the usual stdout and pins the stderr line.

Round 3 · Initial novelty 3 · Initial usefulness 4

**Bad trip** — Type inference is per column, so a column like ['007','abc'] stays strings. A naive raw-vs-parsed check reports a reshape that never happened.

**Cheap check** — Feed a mixed column through tabulate, then the witness. Compare stdout to the stderr claim.

### Kintsugi Rule · cross-domain analogy

Borrowed from kintsugi, the Japanese practice of mending a break with a visible gold seam. A new 'kintsugi' registry entry renders each SEPARATING_LINE as a crack: a repeating '╱╲' zigzag clipped to each column's exact width, with '  ' between columns as in 'plain'. The dropped step is the polite blank rule: a split in the data shows as a mended fracture. Hook: a TableFormat line callable plus a registry entry, with no new kwarg. Golden test, recomputed from real widths (col 1 is 2 wide; col 2 is 1 wide because 1 and 2 decimal-align to width 1): tabulate([['ab',1],SEPARATING_LINE,['cd',2]], tablefmt='kintsugi') == 'ab  1\n╱╲  ╱\ncd  2'. Existing goldens stay byte-identical.

Round 3 · Initial novelty 3 · Initial usefulness 4

**Bad trip** — Putting the callable in linebelowheader cracks the header rule too. If it goes in linebetweenrows, every row gets a zigzag, not just SEPARATING_LINE.

**Cheap check** — Render the same data with headers=['h','n'] and count the zigzag lines.

### Pendant Hang · cross-domain analogy

Borrowed from curators who hang 'pendants', paired works mounted side by side on one wall so they are compared, not viewed in turn. A new -P/--pendant CLI flag renders each input file as its own table and stitches them line by line with a '  ║  ' gutter. The shorter table is padded with blank lines, and each line is padded to its table's ANSI-stripped, wcwidth-aware width. The dropped step is the diff you would run by eye across two terminal scrolls. Hook: a CLI branch only, so tabulate() and the signature test are untouched. Golden test: files 'a,1' and 'b,22' with -f plain -P give exactly 'a  1  ║  b  22'. Each single-row numeric column decimal-aligns to its own width, 1 and 2.

Round 3 · Initial novelty 3 · Initial usefulness 4

**Bad trip** — The CLI splits on whitespace by default, so 'a,1' is one cell and the golden string 'a  1  ║  b  22' never appears. -P also collides with Zero Witness.

**Cheap check** — Run the pitched test without -s ',' and inspect the output.

### Cups and Balls · constraint removal

Trick: the column separator vanishes, and column boundaries are carried by alternating shade instead. A new 'cups' registry entry sets separator '' (zero chars) and padding 1 per side. Its DataRow callable wraps every odd column, padding included, in ANSI reverse video '\x1b[7m…\x1b[0m'. The existing ANSI stripping keeps the width math intact. One line: the separator went into the paint. Ritual: squint, and the columns become cups you can follow. Test: tabulate([['ab','cde']], tablefmt='cups') == '\x1b[7m ab \x1b[0m cde '. Visible width is 4+0+5=9, with col 1 as 2+1+1, no separator, and col 2 as 3+1+1. No new kwarg, so every existing golden stays byte-identical.

Round 3 · Initial novelty 4 · Initial usefulness 4

**Bad trip** — A cell with its own ANSI color ends in '\x1b[0m', which cancels the reverse video mid-cell. The shaded column breaks exactly where the data is colored.

**Cheap check** — Render [['\x1b[31mab\x1b[0m','cde']] and look at the padding after 'ab'.

### Pocketed Slack · constraint removal

Trick: alignment padding is silent work. Here the spaces are palmed, and each cell shows how many it hid. A new 'slack' registry entry has separator ' ' (one char) and padding 0. Its DataRow callable puts the cell's slack count, width minus display width, as a superscript digit at the end of the pad run, so column width never changes. A slack of 1 is just '¹'. Zero slack shows nothing. Slack of 10 or more shows multiple digits inside the run, and degrades to '⁺' when the run is too short. One line: every gap confesses its size. Ritual: read the ragged edge as a tally. Test: tabulate([['a'],['ccc']], tablefmt='slack') == 'a ²\nccc' for width 3, slack 2, separator unused. CJK cells count 2 under wcwidth. The signature test is unchanged.

Round 3 · Initial novelty 4 · Initial usefulness 3

**Bad trip** — With slack 1 the digit sits right against the data, so 10 plus '¹' reads as 10¹. The tally reads as math, and the same happens next to the numbers in right-aligned cells.

**Cheap check** — Render [['10'],['100']] and eyeball row 1.

### Vumark: the 'levels' tablefmt · recombination

Vumark (v.): to count a row and meter it in one motion, like the needle on a mixer channel. A new 'levels' registry entry has a DataRow callable that prefixes a 2-glyph VU bar showing each row's filled-cell ratio, using cells that aren't missingval after ANSI stripping. The ratio rounds to quarters: '  ', '▌ ', '█ ', '█▌', '██'. Prefix alignment: the header gets '  ', and every rule gets two copies of its own fill glyph, so the meter gutter runs as a clean 2-wide lane from the top border to the bottom. Every bar glyph is single-width, so width math holds with or without wcwidth. One line: sparse rows show up at a glance. Hook: TableFormat callables plus a registry entry, no new kwarg. Golden test: tabulate([['a','b'],['c',None]], headers=['x','y'], tablefmt='levels') pins '██' on row 1 and '█ ' on row 2, with header and rules both 2 glyphs wider.

Round 3 · Initial novelty 2 · Initial usefulness 3

**Bad trip** — The callable sees padded strings, not None, so a real '' counts as missing. A non-blank missingval such as 'n/a' counts as filled, and the meter lies.

**Cheap check** — Render [['a',None]] with missingval='?' and read the bar.

## Integration

Time ran out before the experiment.
