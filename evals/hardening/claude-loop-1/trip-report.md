# Trip report

what feature would make this table library weirdly delightful?

## Set & setting

Pitch one weirdly delightful tabulate feature that grows out of TableFormat, callable rows/lines, or ANSI-safe width handling.

Assume features stay pure-Python with no new required dependencies. Prefer a new TableFormat or an opt-in kwarg. Default output must stay byte-identical. Ideas only for now, no file edits.

**Success** — A concrete feature spec: name, opt-in surface (format name or kwarg), a sample rendered table, where it hooks in, and one test that proves existing formats don't change.

**Repo facts**

- `tabulate/__init__.py` — The single public entry point is tabulate(). It takes about 20 keyword args (formats, alignments, missingval, showindex, maxcolwidths, rowalign, wrap flags) and returns a string.
- `tabulate/__init__.py` — Styles are TableFormat namedtuples: lineabove, linebelowheader, linebetweenrows, linebelow, headerrow, datarow, padding, with_header_hide. Line and row slots can be static tuples or callables.
- `tabulate/__init__.py` — Extension point: tablefmt accepts a TableFormat instance directly, not just a name from the _table_formats registry. simple_separated_format() builds one from a separator.
- `tabulate/__init__.py` — Callable line/row slots receive column widths and alignments, and also cell values for rows. This already powers html, mediawiki, latex, moinmoin, textile and pipe-colon styles.
- `tabulate/__init__.py` — _format_table assembles output top to bottom. A SEPARATING_LINE sentinel row injects a divider. Html output is wrapped in JupyterHTMLStr so notebooks render it.
- `tabulate/__init__.py` — Width math ignores ANSI escapes and OSC8 hyperlinks via _strip_ansi. Wide characters are measured with wcwidth when it's available, so colored cells line up.
- `tabulate/__init__.py` — Column types are inferred per column (bool, int, float, str). Numbers can align on the decimal point, and a custom text wrapper handles wide characters.
- `tabulate/cli.py` — The CLI reads rsv, csv or jsonl and exposes headers, float/int format, output format and output file. It rejects unknown -f values, and only --colalign (no -C short flag) reaches the parser.

**Boundaries**

- Don't change default output of existing formats
- Keep the tabulate() signature unless the change is deliberate and test_api is updated to match
- No new required dependencies
- Read-only: no edits, no running code, no network
- Stay inside this repo
- No personal details or credentials
- Keep private data private. Never run proposed code.

## Sitter loop

Rounds used 3 · adaptive dose · stopped at max rounds

**inversion** · 2 → 1 → 2

- Round 1 · sober up — Keep signature unless test_api updated. Adds redact= without updating test_api.
- Round 2 · trip more — The sort key is backwards. Pick a prefix that really sorts below a space, or drop the data indent.
- Round 3 · hold — Sharper than sortsafe, but still sort-hygiene. Fix the rule-over-header order and find a bigger payoff.

**cross-domain analogy** · 2 → 1 → 2

- Round 1 · sober up — Keep signature unless test_api updated. Adds missingval_style= without updating test_api.
- Round 2 · trip more — Solid but tame. Have the credit line say what was stripped, not just stamp it.
- Round 3 · trip more — The ledger can't see any data. Find a slot that gets the cells, or drop the round-trip promise.

**constraint removal** · 2 → 3 → 4

- Round 1 · trip more — Spell out how the header text reaches the top rule and how the header row is skipped safely.
- Round 2 · trip more — Too close to the earlier palimpsest pitch. Fix the detection hook and say what you do when wcwidth is missing.
- Round 3 · trip more — A surprising mechanism, but it leaves the user's terminal tab stops changed and can't right-align. Handle both.

**recombination** · 2 → 3 → 2

- Round 1 · trip more — Rank columns before rendering and pass the ranks into the wrapper. Decide how html formats are skipped.
- Round 2 · sober up — Keep signature or update test_api. Adds fit= kwarg, no test_api update.
- Round 3 · trip more — Duplicates 22 with a broken hook. Merge the two and keep 22's per-call factory.

**Bad trips caught** · 3

- Round 1 · redact= : The Leak-Proof Screenshot — Keep signature unless test_api updated. Adds redact= without updating test_api.
- Round 1 · Tratteggio Restoration Mode — Keep signature unless test_api updated. Adds missingval_style= without updating test_api.
- Round 2 · foldfit= : Boring Columns Fold Themselves Away — Keep signature or update test_api. Adds fit= kwarg, no test_api update.

**Original keeper pitches**

- Round 2 · Pitch #10 · inversion · tablefmt="pastesafe": Fenced Before It Can Fall Apart — Villain move: you paste your first table into chat, the proportional font scrambles every column, and the table becomes word soup. Flip: a 'pastesafe' TableFormat whose callable lineabove returns a ```text fence and whose callable linebelow closes it, so any markdown-aware chat renders it monospaced. One line: same simple layout, now wrapped in a code fence. Sample: ```` ```text\nname   qty\n-----  ---\napple    3\npear     5\n``` ````. Hook: register it in _table_formats and reuse the 'simple' rows. Only the two callable line slots, which ignore widths, are new, so the signature is untouched. Test: snapshot every existing format before and after registration and assert byte-identical output. Also assert that pastesafe output with the first and last lines removed equals tablefmt='simple' output.
- Round 2 · Pitch #11 · cross-domain analogy · tablefmt="facsimile": Original in Storage — Registrars hang a facsimile when the original is too fragile to show. This new TableFormat has a callable datarow that runs each cell through _strip_ansi, which drops the color and OSC8 links, and a linebelow that stamps a credit line. Widths are already measured ANSI-free, so the layout matches the 'simple' format exactly. Sample: `svc   p99` / `----  ---` / `api   412` / `auth   38` / `facsimile; original in storage`. Hook: register it in _table_formats. The signature is untouched, so test_api stays as is. Test: snapshot every existing format before and after registration and assert byte-identical output. Then check that facsimile minus its credit line equals simple on uncolored data.

## Keepers

### 1. Add a 'pastesafe' table format that wraps simple output in a ```text code fence

What it does: when you paste tabulate(rows, headers, tablefmt='pastesafe') into a Markdown chat or issue, it stays monospaced and the columns stay lined up. Hook: add a 'pastesafe' TableFormat to _table_formats in tabulate/__init__.py. Copy simple's linebelowheader, headerrow, datarow and padding. Set lineabove to a callable that returns '```text' and linebelow to a callable that returns '```'. Set with_header_hide=None. Note that, unlike simple, a headerless table gets no top dash rule. The tabulate() signature does not change. Tests: (1) Snapshot every name in the old tabulate_formats before the change and assert each output is byte-identical after it. (2) tabulate([['a',1]], headers=['x','y'], tablefmt='pastesafe').splitlines() has '```text' first and '```' last, and the lines in between equal simple's output exactly. (3) The headerless case still has both fence lines. Known limit: a cell containing ``` breaks out of the fence. Document it or add a cell-aware fence later.

Pitch #10 · Novelty 2 · Usefulness 4 · Feasibility 5

`tabulate/__init__.py` — _build_line calls a callable line slot as linefmt(colwidths, colaligns). _format_table hides slots listed in with_header_hide whenever headers exist, and simple hides lineabove and linebelow, so copying simple's setting would drop both fences. tabulate_formats is sorted(_table_formats.keys()) and the CLI checks -f against it, so the new name becomes valid automatically. Line slots never see cell values, so a backtick-safe fence length can't be chosen there. That mitigation is unverified.

**Risk** — Copying simple's with_header_hide hides both fence lines whenever headers exist, so the common case ships unfenced. Cells containing ``` also break out of the fence.

### 2. Add a 'facsimile' format that renders colored or hyperlinked tables as plain text with the same layout

What it does: data with ANSI colors or OSC8 links renders as clean text with the same column layout. That makes it safe for log files, CI output and plain terminals. Hook: add a 'facsimile' entry to _table_formats in tabulate/__init__.py. Give it callable headerrow and datarow slots that run each padded cell through _strip_ansi, join with two spaces, and rstrip. Static rules come from simple. Add an optional linebelow callable that writes a short note such as 'facsimile: ANSI stripped'. Keep linebelow out of with_header_hide so the note survives when headers are set. Tests: (1) All previously existing formats are byte-identical to snapshots taken before the change. (2) With header '\x1b[31msvc\x1b[0m' and an OSC8 link cell, '\x1b' does not appear anywhere in the output. (3) Without the note line, the output equals tablefmt='simple' run on the same data with colors removed by hand.

Pitch #11 · Novelty 2 · Usefulness 4 · Feasibility 5

`tabulate/__init__.py` — _build_row calls a callable datarow as rowfmt(padded_cells, colwidths, colaligns). The cells come in already padded to their visible width. _strip_ansi removes CSI codes and replaces OSC8 links with their text. _build_simple_row rstrips each row, so the callable has to do the same. The header goes through fmt.headerrow on its own, so stripping only datarow leaves header ANSI in place, as the critic said.

**Risk** — Only datarow is stripped, so colored headers keep their ANSI and OSC8. The 'what was stripped' credit line also hides under simple's with_header_hide.

## Wildcard

### tablefmt="sinker": the invisible sort key · inversion

Villain move: you pipe your first table through `LC_ALL=C sort` and the header drowns mid-table, because right-aligned numbers start with spaces and spaces sort below '#'. Flip: the header and rule lines start with a zero-width `[0m` reset. ESC is 0x1B, which sorts below space, digits and letters, so bytewise sort always floats the header to the top. One line: an escape code nobody can see is the sort key. Data rows get no indent, and screen alignment is unchanged. Sample on screen: `name   qty` / `-----  ---` / `apple    3` / `pear     5`. Raw: `\e[0mname   qty` / `\e[0m-----  ---` / `apple    3`. Hook: register 'sinker' in _table_formats with callable headerrow and linebelowheader slots that prepend the reset to 'simple' output. _strip_ansi already removes it, so widths match 'simple' exactly. Signature untouched. Test: every pre-existing format is byte-identical to its golden snapshot, and _strip_ansi(sinker) == simple. Sort-proof test: with a right-aligned numeric first column like `   7` / `1200`, the first two lines of sorted(out.splitlines()) are the header and the rule.

Round 3 · Pitch #17 · Initial novelty 3 · Initial usefulness 3

**The oddest pitch of the four: an invisible escape code makes the header sort to the top. The ordering bug is easy to fix by giving the header a double reset so it sorts above the rule.**

Novelty 4 · Usefulness 2 · Feasibility 4

`tabulate/__init__.py` — _build_row and _build_line accept callable header and rule slots, and _strip_ansi removes ESC[0m, so widths are unaffected. With one shared prefix, '-' (0x2D) sorts before 'n', so the rule sorts above the header. A double ESC[0m prefix on the header would fix that (unverified). Colored data cells that begin with ESC can still sort above both lines (unverified).

**Bad trip** — Both lines share the ESC[0m prefix, so the next byte decides the order. '-' (0x2D) sorts before 'n', so the rule floats above the header. Any header starting with a space or digit sorts the same way.

**Cheap check** — Assert sorted(out.splitlines())[:2] == out.splitlines()[:2] for header 'name' and for header ' 9id'. It fails today.

## Graveyard

### podiumize= : Columns Compete for the Left Seat · recombination

New verb: to podiumize = rank + seat. Opt-in kwarg podium="spread", default None. One line: before rendering, every column is scored by how much its values vary (stdev for numbers, distinct count for strings). The columns are then reseated left to right by rank, and each header gets a medal glyph. Dropped step: you never pick column order, because the data argues for it. Ritual: the winner always sits next to the index. Sample: `①latency  ②region  ③svc\n---------  --------  -----\n      412  eu        api\n       38  us        auth`. Hook: in tabulate(), after per-column type inference and before _format_table, compute ranks, permute the columns, and pass the ranks into a headerrow wrapper via functools.partial. The glyphs count as width 1 through wcwidth, so alignment holds. Html rule: html and unsafehtml get the reorder only, no glyphs, because injected glyphs would bypass the escaping path. Signature change is deliberate, so update test_api. Test: for every name in _table_formats, tabulate(d, tablefmt=f) == tabulate(d, tablefmt=f, podium=None), byte for byte. Also assert that html with podium equals html of the manually reordered data.

Round 2 · Pitch #15 · Initial novelty 3 · Initial usefulness 3

**The html rule rests on a false claim, since htmlescape already runs on header cells. Reordering columns silently also attaches colalign, maxcolwidths and missingval lists to the wrong columns.**

Novelty 3 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — _html_row_with_attrs applies htmlescape to every cell unless unsafe is set, so glyphs would go through escaping and never bypass it. test/test_api.py checks the exact parameter list, so the new kwarg would need that test updated.

**Bad trip** — The permute skips per-column kwargs, so colalign, maxcolwidths and missingval lists stay in input order and attach to the wrong columns. Circled digits are ambiguous-width, render 2 wide in CJK terminals, and stop at 20 columns.

**Cheap check** — Use podium='spread' with colalign=('left','right','center') on data that reorders. Assert each column keeps its own alignment by locating the header in the rendered output.

### redact= : The Leak-Proof Screenshot · inversion

Villain move: your first table leaks a customer email in a shared screenshot. Flip: opt-in kwarg redact=callable(row, col, value) -> bool, default None. One line: matching cells become solid █ bars of the exact cell width, so the layout never shifts and nothing leaks. Bent convention: tables exist to reveal; this one hides on purpose. Sample:
name    email
------  -----------------
ada     █████████████████
grace   ███████████
Hook: tabulate() wraps the chosen TableFormat's datarow in a callable that swaps flagged cells after width math, using the same _strip_ansi and wcwidth measuring so colored or wide cells still line up. Test: for every name in _table_formats, tabulate(data, tablefmt=f) == tabulate(data, tablefmt=f, redact=None), byte for byte.

Round 1 · Pitch #1

**Keep signature unless test_api updated. Adds redact= without updating test_api.**

Novelty 3 · Usefulness 4 · Feasibility 3

`tabulate/__init__.py` — Callable datarow gets padded cell strings, widths and aligns only. It gets no row index, column or raw value, so the redact(row, col, value) hook can't be called that way. Unverified.

### tablefmt='receipt' : Headers Go Last · inversion

Villain move: the header row slides to the bottom and nobody can read the table. Flip: a new 'receipt' TableFormat where the header prints under the data, like a store receipt, and a callable linebelow adds a TOTAL line for every int or float column. One line: the column types tabulate already infers decide what gets summed, and the totals line up on the decimal point. Sample:
  3.50  coffee
 12.00  lunch
------  ------
 15.50  TOTAL
  cost  item
Hook: register 'receipt' in _table_formats. Add a small footer-header flag that _format_table checks to emit the header after the rows. linebelow is a callable that gets the widths and alignments, so it can render the totals. Test: snapshot every existing format before and after the change and assert the outputs are identical, plus assert that 'receipt' is the only new key in the registry.

Round 1 · Pitch #2

**Unverified premise.**

Novelty 4 · Usefulness 4 · Feasibility 2

`tabulate/__init__.py` — Callable linebelow gets only column widths and aligns, with no cell data, so it can't sum totals. The table builder always puts headers before rows. Footer flag and totals are unverified.

### Tratteggio Restoration Mode · cross-domain analogy

Borrowed from Italian fresco conservators, who infill losses with fine vertical hatching so repairs read whole from afar and honest up close. Opt-in kwarg missingval_style="tratteggio" fills each missing cell with ‖‖‖ hatching sized to the column width, never a fake value. Sample: `name   qty\n-----  ----\napple  3\npear   ‖‖‖‖`. Hook: a callable datarow wrapper over any TableFormat swaps missing cells after width math. Hatching is plain ASCII, so _strip_ansi and wcwidth widths still hold. Test: render every _table_formats entry with and without the kwarg left unset and assert the bytes match. Twist: gaps become visible conservation work, not blanks.

Round 1 · Pitch #3

**Keep signature unless test_api updated. Adds missingval_style= without updating test_api.**

Novelty 4 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — Row callables only see padded strings, so a missing cell looks like the missingval text. ‖ (U+2016) isn't ASCII. Detecting missing cells is unverified.

### Vitrine + Tombstone Label · cross-domain analogy

Every museum object sits in a case with a wall label: accession no., medium, dimensions. tablefmt="vitrine" draws a glass-case border and a linebelow callable prints a tombstone label under it. Sample: `╔═══════════╗\n║ apple   3 ║\n║ pear    5 ║\n╚═══════════╝\nAcc. T.2026.4f1a · str, int · 2×2 · on loan from stdin`. The accession no. is a short hash of the cell data, the medium comes from inferred column types, and the size is rows×cols. Hook: a new TableFormat registered in _table_formats, so the tabulate() signature is untouched. Test: snapshot all existing formats and assert byte-identical output, plus check the hash is stable. Twist: the table describes itself the way a curator would.

Round 1 · Pitch #4

**Unverified premise.**

Novelty 4 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — Line callables get only widths and aligns. There's no cell data for a hash, no types and no row count. 'From stdin' provenance is unverified.

### Palimpsest Borders · constraint removal

The header row vanishes, and its names reappear stitched into the top rule. A new tablefmt="palimpsest" uses a callable lineabove that receives column widths and writes each name into the border: ┌─ item ─┬─ qty ─┐ then │ apple │    3 │ then └────────┴───────┘. The header line's work moves into the frame, so the table is one row shorter. Hooks into the TableFormat registry with headerrow=None. Test: render every name in _table_formats before and after registration and assert byte-identical output.

Round 1 · Pitch #5

**Unverified premise.**

Novelty 4 · Usefulness 4 · Feasibility 3

`tabulate/__init__.py` — Callable lineabove gets no header names. A falsy headerrow adds None to the output lines, which would break the final join. Both parts are unverified.

### Invisible Ink Rows · constraint removal

Every divider line vanishes, and rows are separated by alternating ANSI background bands. tablefmt="invisible_ink" has a callable datarow that wraps each padded row in a dim or plain SGR code. linebetweenrows stays empty, and SEPARATING_LINE flips the band phase instead of drawing a rule. The work hides in escapes that _strip_ansi already skips, so columns still line up. Test: _strip_ansi(output) equals the plain-format output for the same data, and the default format's output stays unchanged.

Round 1 · Pitch #6

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — Callable datarow can wrap padded cells in SGR codes. A separator row draws a fallback line and can't flip phase. Stateless calls have no row parity. Both unverified.

### Glintulate: tables that gossip about their own numbers · recombination

New verb: to glintulate = tabulate + highlight. Opt in with glint="heat". It wraps whatever datarow the chosen TableFormat already has in a callable that reads cell values, ranks each numeric column, and paints ANSI shades so the max glows and the min sulks. It works on any style because the wrapper is applied at the edge. Alignment holds for free since _strip_ansi already ignores escapes in width math. Sample: `| svc  | p99 |` / `| api  | [31m412[0m |` / `| auth | [2m 38[0m |`. Hook: in tabulate(), after tablefmt is resolved to a TableFormat, swap datarow with _glint_row(orig) only when glint is set. Signature change is deliberate, so update test_api. Proof test: for every name in _table_formats, tabulate(data, tablefmt=name) == tabulate(data, tablefmt=name, glint=None), checked against the existing golden strings.

Round 1 · Pitch #7

**Unverified premise.**

Novelty 3 · Usefulness 4 · Feasibility 3

`tabulate/__init__.py` — A datarow wrapper sees one padded row per call, so it can't rank a column by itself. Escapes are added after width math. Pre-ranking is unverified.

### Receiptify: every table prints like it just left a till · recombination

New verb: to receiptify = tabulate + checkout. Opt in with tablefmt="receipt", a new TableFormat whose callable linebelow takes column widths and tears the paper with a zigzag edge. A SEPARATING_LINE-style TOTAL row sums every column inferred as int or float, and dot leaders join the label to its number. Sample: `ITEM........QTY` / `bagel.........2` / `latte.........1` / `===============` / `TOTAL.........3` / `/\/\/\/\/\/\/\/`. Hook: register "receipt" in _table_formats. The total row is injected in _format_table only when fmt.name == "receipt", using the per-column types it already has. The tabulate() signature does not change. Proof test: snapshot the output of all pre-existing format names before and after registration and assert they are byte-identical, and that "receipt" is the only new key.

Round 1 · Pitch #8

**Unverified premise.**

Novelty 2 · Usefulness 4 · Feasibility 2

`tabulate/__init__.py` — The table builder gets the format, headers, rows, widths and aligns, but no column types. Summing by inferred type inside it is unverified.

### tablefmt="sortsafe": The Header That Floats Back Up · inversion

Villain move: your first table gets piped through `sort` and the header sinks into the middle of the data. Flip: a new 'sortsafe' TableFormat that prefixes the header row and rules with '# ' and indents data rows by two spaces. In the C locale, '#' sorts before digits and letters, so the header ends up back on top. One line: the comment marker is also the sort key. Sample: `# name   qty\n# -----  ---\n  apple    3\n  pear     5`. Hook: register it in _table_formats with headerrow=DataRow('# ','  ',''), datarow=DataRow('  ','  ',''), and linebelowheader=Line('# ','-','  ',''). The tabulate() signature doesn't change. Test: snapshot every existing format before and after registration and assert byte-identical output. Also assert that sorted(out.splitlines())[0] starts with '# '.

Round 2 · Pitch #9

**Unverified premise.**

Novelty 4 · Usefulness 2 · Feasibility 4

`tabulate/__init__.py` — DataRow and Line accept these prefixes. The sort claim fails: space (0x20) sorts before '#' (0x23), so data rows come first.

### tablefmt="condition_report": Retouching Noted · cross-domain analogy

Conservators log every retouch in the margin rather than hiding it. This TableFormat's callable datarow compares each cell to _strip_ansi(cell). When they differ, it adds a margin note to that row naming the columns that were color-retouched or hyperlinked. Sample: `name   status` / `-----  ------` / `api    ok      | retouched: status` / `auth   down    | retouched: status, link: name`. Hook: register it in _table_formats and reuse the existing ANSI-safe widths, with the note sitting outside the measured columns. The signature is untouched. Test: all pre-existing format outputs stay byte-identical, and a table with no escapes renders with no margin notes.

Round 2 · Pitch #12

**Unverified premise.**

Novelty 4 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — A callable datarow gets (cells, widths, aligns) but no headers. Naming columns needs headers bound in somewhere, which is unverified.

### tablefmt="ransom": the header is the ruler · constraint removal

How it works: the header row disappears and the top rule is woven from the header's own letters, repeated like ransom-note tape, so each column's border spells its name. Sample: `itemitemit┬qtyqty` / `apple     │    3` / `pear      │    5` / `──────────┴──────`. How the header reaches the rule: at resolve time, tabulate() sees fmt.name == "ransom" and builds a throwaway copy with fmt._replace(lineabove=functools.partial(_ransom_rule, headers=headers)). The callable already receives widths, so it tiles each name with itertools.cycle and cuts it to width. Wide characters are cut by wcwidth, never by len. How the header row is skipped safely: tabulate() then calls _format_table with headers=(). No header row is padded, and no linebelowheader runs. The header is skipped because it is absent, not because a slot is None, so with_header_hide and the headerrow code paths are never touched. Dropped step: the header line. Ritual: squint at the border to read the column names. Test: for every name in the original _table_formats, the output is byte-identical against the golden strings. Also assert no output line of 'ransom' equals the plain header row, and that the global registry entry is never mutated.

Round 2 · Pitch #13

**Unverified premise.**

Novelty 3 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — TableFormat has no 'name' field, so fmt.name == 'ransom' fails. Use the tablefmt string before it's resolved to a TableFormat.

### tablefmt="seance": hover the rule to hear the header · constraint removal

How it works: the header row vanishes from view, and each column's stretch of the top rule becomes an OSC8 hyperlink whose URI is the column's name. Hover or cmd-click the dashes and the terminal whispers the name. Sample as the user sees it: `────────┬─────` / `apple   │    3` / `pear    │    5`. Raw bytes for the first column: `\e]8;;col:item\e\\────────\e]8;;\e\\┬…`. How the header reaches the rule: the headers are smuggled in as payload. tabulate() binds them into a callable lineabove, and each segment is wrapped in an OSC8 open/close pair. _strip_ansi already removes OSC8, so the widths match the plain style exactly. How the header row is skipped safely: the same headers=() handoff, so _format_table never builds it. The header still drives column widths, because widths are computed from max(header, cells) before the handoff and then passed through. Dropped step: reading. Ritual: the operator has to touch the border to summon the names. Test: _strip_ansi(seance output) == the same table rendered as 'simple' with headers=() and the same column widths. Plus every pre-existing format is byte-identical to its golden snapshot.

Round 2 · Pitch #14

**Unverified premise.**

Novelty 4 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — _strip_ansi turns OSC8 into the link text. The test fails: headerless 'simple' draws '-' rules, not ─┬│. The detection hook is unverified.

### foldfit= : Boring Columns Fold Themselves Away · recombination

New verb: to foldfit = fold + fit. Opt-in kwarg fit=80, default None. One line: rank columns by entropy, then fold the least-informative columns one by one into a single ⋯ column until the table fits the width budget. Dropped step: you never trim columns by hand before pasting into a narrow terminal. Ritual: a roll call line under the table names everything that was folded, so nothing vanishes silently. Sample: `latency  region  ⋯\n-------  ------  -\n    412  eu      ⋯\n     38  us      ⋯\nfolded: svc, owner`. Hook: rank before width math, reuse the existing ANSI-safe width computation in a shrink loop, and let a callable linebelow wrapper print the roll call from the folded ranks. Html rule: fit is ignored for html formats and JupyterHTMLStr output, because browsers scroll and a fold there would only hide data. Test: every _table_formats name renders byte-identical with fit=None. Also assert that tabulate(d, tablefmt="html", fit=10) equals the plain html output.

Round 2 · Pitch #16

**Keep signature or update test_api. Adds fit= kwarg, no test_api update.**

Novelty 3 · Usefulness 4 · Feasibility 3

`tabulate/__init__.py` — A callable linebelow gets (widths, aligns) and can print the roll call. Width math is ANSI-safe. The entropy ranking is new code.

### headecho= : the header that haunts long tables · inversion

Villain move: your first long table scrolls, the header leaves the screen, and row 300 is a wall of numbers with no names. Flip: opt-in kwarg headecho=N, default None. One line: every N rows the header comes back as an echo, each echo dimmer than the last, like a voice in a canyon, until it settles at a faint gray. Bent convention: the header is printed once; this one keeps coming back. Sample: `svc   p99` / `----  ---` / `api   412` / `auth   38` / `\e[2msvc   p99\e[0m` / `db     97`. Hook: tabulate() splices an internal HEADER_ECHO sentinel into the rows every N rows, and _format_table treats it like SEPARATING_LINE: it emits fmt.headerrow wrapped in progressively deeper dim SGR. _strip_ansi keeps widths exact, and widths are computed before the splice, so the sentinel never skews a column. Html and latex formats ignore it, since their native header markup already does this job. Signature change is deliberate, so update test_api. Test: for every name in _table_formats, tabulate(d, tablefmt=f) == tabulate(d, tablefmt=f, headecho=None), byte for byte.

Round 3 · Pitch #18

**Unverified premise.**

Novelty 2 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — The row loop handles a sentinel the way it handles SEPARATING_LINE, but it has two branches. 'Deeper dim' isn't a standard SGR level, and the html repeat-header claim is unverified.

### tablefmt="reversible": Strip It, Shelve It, Put It Back · cross-domain analogy

Borrowed from conservation's reversibility rule: nothing comes off an object unless it can go back on. How it works: a callable datarow strips each cell's ANSI and OSC8 for display, and a callable linebelow writes an itemized credit line plus a base64 storage tag that tabulate.restore(text) uses to put every escape back, byte for byte. Sample: `svc p99` / `---- ---` / `api 412` / `auth 38` / `Removed for display: 2 SGR hues (p99@api red, p99@auth dim), 1 OSC8 link (svc@api to dash). Held in storage: ⟦rv1:eJyrVkos…⟧`. Hook: register it in _table_formats and reuse the existing _strip_ansi measurements, so the widths already match plain. The ledger is keyed by (row, col) and captured before stripping. restore() is a new helper, so the tabulate() signature is untouched. Test: every pre-existing format renders byte-identical against its golden snapshot. Also assert restore(tabulate(d, tablefmt='reversible')) equals the cells of d, escapes included.

Round 3 · Pitch #19

**Unverified premise.**

Novelty 4 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — Callable lines get only widths and aligns, never cells. The ledger would need hidden shared state on a global format. Restoring the original d fails once floats are formatted.

### tablefmt="verso": Turn the Canvas Around · cross-domain analogy

Borrowed from shows that hang a painting backwards so visitors read the stretcher stamps, customs chalk and lender labels. How it works: the table is flipped like a canvas, with columns mirrored right to left, and every cell is replaced by its back-of-object stamp: inferred type, measured width, alignment, and an ANSI or wide-character mark. Sample: `p99 │ svc` / `int·3w·→dec │ str·3w·← ✦ansi` / `int·2w·→dec │ str·4w·← ⛓link` / `Verso shown. Stripped for display: 4 values, 1 hue, 1 link, 0 wide glyphs; recto in storage.` Hook: register it in _table_formats. A callable datarow receives the cell values, widths and alignments already computed by the type-inference and wcwidth passes, then emits stamps in reversed order. A linebelow callable tallies what was hidden. The signature is unchanged. Test: snapshot every existing format before and after registration and assert byte-identical output. Also assert verso's credit-line count equals rows×cols, and that the stamps reverse back to the column order of 'simple'.

Round 3 · Pitch #20

**Unverified premise.**

Novelty 4 · Usefulness 1 · Feasibility 2

`tabulate/__init__.py` — Callable rows get padded strings, widths and aligns, but not inferred types. Stamps overflow the measured widths, and the footer tally has no access to the cells.

### tablefmt="tabstops": The Padding Was in the Terminal All Along · constraint removal

How it works: the padding step vanishes. Rows ship with no alignment spaces, just cells joined by \t, and the alignment work is hidden in a preamble that programs the terminal's own tab stops (ESC[3g clears them, then ESC[nG ESC H sets each column boundary from tabulate's width math). Dropped assumptions: that the library must pad, and that a table is self-contained text. Analogy: a ventriloquist, where the terminal speaks the layout and tabulate's lips never move. Sample, raw: `\e[3g\e[8G\eH\e[14G\eH\r` / `name\tqty\tok` / `apple\t3\tyes` / `pear\t5\tno`. Sample, as seen: `name   qty   ok` / `apple  3     yes`. Detection hook: no name sniffing and no registry mutation. tabulate() checks `fmt is _TABSTOPS` by identity after resolution, so a user's lookalike TableFormat never triggers it. The preamble is emitted only in the lineabove slot and never enters measured cells. Missing wcwidth: tab stops are absolute screen columns, so a wrong width means a broken table. If wcwidth is absent and any cell is non-ASCII, it returns exactly the 'simple' output with no escapes, a quiet honest fallback. Test: every pre-existing format matches its golden bytes. A 30-line tab-stop emulator replays the tabstops output and must equal 'simple' on ASCII data. With wcwidth patched to None and a wide-char cell, the output == tabulate(d, tablefmt='simple').

Round 3 · Pitch #21

**Unverified premise.**

Novelty 5 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — The wcwidth-None fallback and identity check are plausible. But tab stops only left-align, so right/decimal numbers break the equals-simple test. Rows are padded before the datarow.

### tablefmt="ditto": Repeats Vanish Into Ledger Marks · constraint removal

How it works: the repetition step vanishes. Any cell equal to the cell directly above it is replaced by a centered ditto mark ″, so the reader's eye does the copying. Dropped assumptions: that every row stands alone, and that a callable datarow is stateless. Analogy: a 1900s clerk's ledger, where the ink saved is the trick and memory carries the value down. Sample: `city   day  temp` / `-----  ---  ----` / `Oslo   Mon    -3` / ` ″     Tue    -5` / `Lima   Mon    19`. A SEPARATING_LINE resets the memory, so each block opens with full values. Detection hook: 'ditto' lives in a separate _format_factories dict, not in _table_formats. tabulate() looks there first and calls the factory, which returns a fresh TableFormat whose datarow closes over a new previous-row cell, so state can never leak between calls or threads. Comparison runs on raw values before formatting, so 1 and 1.0 in a float column still match, and ANSI-colored repeats compare by _strip_ansi text. Missing wcwidth: ″ is a non-ASCII glyph whose width len() can't vouch for, so the factory swaps in an ASCII '"' and the columns still line up. Test: every _table_formats entry stays byte-identical and the registry keys are unchanged. Ditto with no adjacent repeats == 'simple'. Two back-to-back renders are identical, which proves no leaked state. With wcwidth patched to None, the output contains no characters outside ASCII.

Round 3 · Pitch #22

**Unverified premise.**

Novelty 3 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — Per-call factory closures avoid leaks, and the SEPARATING_LINE reset fits. But callable rows get padded strings, not raw values, so the raw-value comparison is unsupported.

### tablefmt="ditto": Ledger Clerk Mode · recombination

New verb: to dittolate = tabulate + repeat. How it works: any cell that matches the cell directly above it in the same column prints as a ″ mark, the way clerks did in paper ledgers. Changes jump out and runs go quiet. Sample: `region  svc   p99\n------  ----  ---\neu      api   412\n″       auth   38\nus      ″      91`. Hook: register 'ditto' in _table_formats and reuse the 'simple' lines. In tabulate(), when fmt.name == 'ditto', swap repeats for ″ after column widths are computed from the original values. The layout then matches 'simple' exactly. ″ (U+2033) is width 1 under wcwidth. SEPARATING_LINE resets the memory so each block starts fresh. The signature is untouched, so test_api stays as is. Test: snapshot every existing format before and after registration and assert byte-identical output. Also assert that ditto equals simple on data with no repeats.

Round 3 · Pitch #23

**Unverified premise.**

Novelty 2 · Usefulness 4 · Feasibility 3

`tabulate/__init__.py` — TableFormat has no name field, so the fmt.name hook can't work as written. The tablefmt string must be checked before it resolves.

### tablefmt="cutmarks": The Table Prints Its Own Scissors · recombination

New verb: to cutmark = measure + slice. How it works: a callable linebelow receives the column widths and padding, then stamps each column's 1-based character range under the table. You can pipe straight into `cut -c` with no counting. Sample: `name   qty\n-----  ---\napple    3\npear     5\n^1-5   ^8-10`. Hook: register 'cutmarks' in _table_formats. It reuses the 'simple' rows, and only linebelow is a new callable. Offsets are summed from the ANSI-stripped, wcwidth-measured widths tabulate already passes in, so colored cells still give honest ranges. The signature is untouched. Test: every pre-existing format stays byte-identical to its golden snapshot. Then, for every data line, slicing with each printed range and stripping must return exactly that row's cell.

Round 3 · Pitch #24

**Unverified premise.**

Novelty 4 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — A callable linebelow gets padded widths, so the ranges are computable. Simple hides linebelow when headers exist, so it needs its own format. cut -c counts characters and ignores display width, so color and wide characters break the ranges.

## Integration

**Try to disprove Add a 'pastesafe' table format that wraps simple output in a ```text code fence**

Falsify the core claim: pastesafe minus its fences equals simple, byte for byte. Use a small TableFormat instance passed straight to tablefmt, with no registry edit. lineabove=lambda w,a:'```text', linebelow=lambda w,a:'```', with_header_hide=None, and every other slot copied from simple. Run it over 6 cases: headers plus mixed int/float/str, headerless, an empty rows list, ANSI-colored cells, wide CJK cells, and a SEPARATING_LINE row. For each case, assert lines[0]=='```text', lines[-1]=='```', and that the middle matches simple. Headerless is the exception: compare against simple with its top dash rule removed. Kill threshold: one mismatched byte, a missing fence in any case, or any change in output for any name in tabulate_formats. Any of these means the idea as pitched is wrong.

**First step** — One commit, tests only: add test/test_pastesafe_probe.py with the inline TableFormat, the 6 cases, and a loop that compares every tabulate_formats output against a hardcoded expected string, written before any source change. No edits to tabulate/__init__.py yet. The idea fails if this test fails as specified.
