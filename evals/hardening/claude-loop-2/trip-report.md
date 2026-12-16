# Trip report

what feature would make this table library weirdly delightful?

## Set & setting

Find one feature that makes tabulate weirdly delightful but still feels native.

Keep it zero-dependency and pure stdlib. Don't change existing defaults or output. Prefer extending through a new TableFormat, a callable slot, or a module global over new kwargs. Assume the delight lives in the rendered text output.

**Success** — A short demo prints a table that makes someone grin. All existing tests pass unchanged, and 1-2 new tests pin the new output.

**Repo facts**

- `tabulate/__init__.py` — tabulate() is the main entry point. It takes lists, dicts, dataclasses, NumPy arrays and DataFrames and returns a single string.
- `test/test_api.py` — A test locks the exact tabulate() signature: 20 named params with fixed defaults. Any new keyword argument breaks it.
- `tabulate/__init__.py` — A TableFormat holds 4 line slots and 2 row slots, plus padding and with_header_hide. Each slot can be None, a Line/DataRow, or a callable.
- `tabulate/__init__.py` — _table_formats is a plain dict, and tabulate_formats is its sorted keys. Adding a named format is the cheapest way to extend the library.
- `tabulate/__init__.py` — multiline_formats maps formats to their multiline variants. SEPARATING_LINE is a sentinel row that becomes a divider.
- `tabulate/__init__.py` — Width is aware of ANSI codes and of wide or emoji characters through wcwidth when installed. Cells can be wrapped with maxcolwidths using a custom TextWrapper.
- `tabulate/__init__.py` — Module globals MIN_PADDING, PRESERVE_WHITESPACE and WIDE_CHARS_MODE change behavior without touching the signature.
- `tabulate/cli.py` — The CLI parses flags with getopt. It reads CSV, JSONL and RSV, and passes tablefmt, floatfmt, intfmt and colalign through.
- `test/test_regression.py` — Regression tests cover custom TableFormat objects, ANSI colors and maxcolwidths edge cases. These are good templates for new tests.
- `pyproject.toml` — Requires Python 3.10 or later. The only optional dependency is wcwidth, so the core has zero required dependencies.

**Boundaries**

- Don't change the tabulate() signature test or existing format output
- No new required dependencies
- No network or external services
- Don't touch CHANGELOG, LICENSE or HOWTOPUBLISH
- Trip language is metaphor only: no substances or real doses
- Keep private data private. Never run proposed code.

## Sitter loop

Rounds used 3 · adaptive dose · stopped at max rounds

**inversion** · 2 → 2 → 3

- Round 1 · hold — Label inner widths, not padded ones. Pin a ruler for a 2-column table.
- Round 2 · trip more — Same idea as the earlier tape_measure ruler, just moved. Find a new delight, not a new spot.
- Round 3 · hold — Strong. Say whether repeats are checked on raw or formatted values, and handle showindex.

**cross-domain analogy** · 2 → 3 → 4

- Round 1 · trip more — Hatch whitespace-only cells, or use a sentinel missingval the slot can spot.
- Round 2 · trip more — Every None becomes 'on loan', so nothing is lent on purpose. Give the user a real per-cell way to mark it.
- Round 3 · hold — Reset state in lineabove, and handle a column narrower than the tag.

**constraint removal** · 2 → 2 → 3

- Round 1 · hold — Cover the no-headers fallback and the multiline header path.
- Round 2 · trip more — Lovely reveal. Find a real signal for 'no headers', or always stamp suits. colalign overrides also break the type guess.
- Round 3 · trip more — Rehash of Card Force. Move the suits off the gutter-stamp mechanic.

**recombination** · 2 → 3 → 4

- Round 1 · trip more — Count rows with a datarow closure, or drop the count and keep the tear.
- Round 2 · trip more — Strong demo. Fix the counter: reset it in lineabove and say what happens in multiline mode.
- Round 3 · hold — Add the gutter to the header and divider lines too. Drop the 'renders flat' claim.

**Bad trips caught** · 0

**Original keeper pitches**

- Round 1 · Pitch #1 · inversion · tape_measure — Villain move: stretch every column until nothing lines up. Feature: a new `tape_measure` format whose callable bottom-line slot gets colwidths and draws a ruler under the table, like `├──12──┼─7─┤`, so the table measures itself. Twist: the border becomes a debugger.
- Round 1 · Pitch #5 · constraint removal · Header Vanish — tablefmt='vanish' drops the header row and engraves the names into the top border, like ┌─name──┬─qty─┐. How: lineabove is None and a headerrow callable draws the rule with the names inside it, so the work moved into the border.
- Round 3 · Pitch #17 · inversion · Ditto Clerk — Villain move: 300 rows say 'Berlin' and the one 'Bern' hides in the flood. Feature: a module global DITTO=None, off by default. Set it to '〃' and any cell identical to the one above it renders as a centered ditto mark at full wcwidth, like an old ledger clerk's shorthand. How: a per-column memory compares each cell to the previous row and resets after a SEPARATING_LINE. Dropped step: no groupby, the repeats fold themselves. Ritual: scan down until the ditto breaks, and that's your anomaly. Test: pin a 4-row table where row 3 breaks the run.

## Keepers

### 1. Optional DITTO module global that replaces repeated cells with a ditto mark

Add a module global DITTO = None next to PRESERVE_WHITESPACE in tabulate/__init__.py. When it is set to a string like '〃', any cell whose raw value equals the raw value directly above it in the same column renders as that mark, centered at the column width. Runs reset at SEPARATING_LINE positions, using the separating_lines indices from _remove_separating_lines. Do the comparison on raw list_of_lists values before formatting, so values that format identically, like 1.0001 and 1.0002 with floatfmt='.2f', never collapse. Swap the mark in after _format and before _align_column, and keep the coltypes already inferred so numeric alignment doesn't change. The index column from showindex never repeats, so it is unaffected. Users can scan long tables and spot exactly where a run breaks. Test 1: tabulate([['Berlin'],['Berlin'],['Bern'],['Bern']]) with DITTO='〃' prints 'Berlin', '〃', 'Bern', '〃'. Test 2: tabulate([[1.0001],[1.0002]], floatfmt='.2f') with DITTO set shows '1.00' on both rows. With DITTO=None, all existing tests pass unchanged.

Pitch #17 · Novelty 4 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — PRESERVE_WHITESPACE is a module global. Raw list_of_lists exists before _format runs per column, and _remove_separating_lines returns separating_lines indices for resetting the run. The DITTO hook itself is new code.

**Risk** — Comparing formatted values hides the very anomaly it promises to reveal. 1.0001 and 1.0002 both format to '1.00' with floatfmt='.2f', so the second one becomes a ditto.

### 2. New 'tape_measure' table format with a column-width ruler as its bottom border

Register 'tape_measure' in _table_formats as a box format modeled on simple_grid. Its linebelow is a callable (padded_widths, colaligns) -> str that draws └─…┴─…┘ and centers each column's inner width (padded width minus 2*padding) inside its segment, like └──12──┴─7─┘. The inner-width label always fits its padded segment, so the border stays aligned. tabulate_formats picks it up automatically because it is built from the dict keys, so the signature test is untouched. Users can debug alignment and maxcolwidths wrapping at a glance. Test 1: tabulate([[1,'x']], tablefmt='tape_measure') ends with '└─1─┴─1─┘', and every line has the same wcwidth. Test 2: a 2-column table with headers 'name' and 'qty' labels inner widths that include MIN_PADDING.

Pitch #1 · Novelty 3 · Usefulness 4 · Feasibility 5

`tabulate/__init__.py` — _build_line calls a callable linefmt as linefmt(colwidths, colaligns), and _format_table passes padded_widths (w + 2*pad). The label overflow in the critique goes away if you label the inner width, because str(w) is never wider than w + 2.

**Risk** — Ruler labels like '12' overflow narrow columns. A 1-char column has a padded width of 3, so a 2-digit label pushes the corner glyphs out of line.

### 3. New 'vanish' table format that writes the header names into the top border

Add a 'vanish' TableFormat to _table_formats. lineabove is a plain Line('┌','─','┬','┐'), so headerless tables still get a top border. headerrow is a callable (padded_headers, padded_widths, aligns) -> str that draws ┌─name──┬─qty─┐, with each header's text taking the place of the dashes. Set with_header_hide=['lineabove'] so the plain border is dropped whenever headers are present, the same way 'pipe' does it. Leave linebelowheader as None so the data starts right under the engraved rule. Users get a table one line shorter with a hand-lettered look. Test 1: tabulate([[1,2]], headers=['a','b'], tablefmt='vanish') has '┌─a─┬─b─┐' as line 0. Test 2: tabulate([[1,2]], tablefmt='vanish') has '┌───┬───┐' as line 0. Both tests assert that all lines have equal width.

Pitch #5 · Novelty 3 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — headerrow is called through _build_row only when headers exist. with_header_hide applies only when headers exist, and 'pipe' already pairs a callable lineabove with with_header_hide=['lineabove']. The format is not in multiline_formats, so the multiline path never triggers.

**Risk** — Headerless tables lose their top border. lineabove is None and headerrow never fires, so the box opens straight into data.

## Wildcard

### Liftlog: rows ride an elevator · recombination

Liftlog (lift + catalog): tablefmt='elevator' numbers rows like floors in a left gutter and skips 13, so row 12 is followed by '14 ▲ ding'. How: a datarow callable bumps a closure counter and prefixes the floor label. The lineabove callable resets the counter to 0 and pads its border by the same gutter width, so every render starts at floor 1. Multiline: 'elevator' stays out of multiline_formats, so newline cells render flat and one call is one floor. Assumptions dropped: row numbers must be contiguous, and indexing belongs in the data. Tests: pin 14 rows showing 12 then 14, and pin two back-to-back renders that both start at 1.

Round 3 · Pitch #23 · Initial novelty 4 · Initial usefulness 4

**Skipping floor 13 is a real grin, but every slot needs the gutter or the box shears apart.**

Novelty 4 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — Every TableFormat slot can be callable, and SEPARATING_LINE rows reuse linebelowheader or lineabove when linebetweenrows is None. That means every slot can add the gutter. The 'renders flat' claim for newline cells is unverified.

**Bad trip** — Only datarow adds the floor gutter. Header rows, linebelowheader and SEPARATING_LINE rows skip it, so everything below the header shifts by the gutter width.

**Cheap check** — Render 3 rows with headers plus a SEPARATING_LINE and assert all lines have the same width.

## Graveyard

### REDACTED mode · inversion

Villain move: your onboarding demo table leaks a real API key. Feature: a module global `REDACT = re.compile(...)` turns any matching cell into a █████ censor bar with the same wcwidth, so alignment survives the cover-up. Defaults to None, so output is unchanged. Twist: censorship as a rendering mode.

Round 1 · Pitch #2 · Initial novelty 3 · Initial usefulness 4

**More useful than delightful. It's fixable only if redaction runs after _format, and the slots are already taken.**

Novelty 3 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — coltypes are inferred from raw values before _format, so redacting after formatting would keep numeric alignment. The REDACT hook does not exist yet.

**Bad trip** — Redaction runs before type inference, so a censored cell in a float column turns the column into text. It flips to left alignment and silently changes the rest of the table.

**Cheap check** — Redact one cell in a 3-row float column and diff its alignment against the unredacted render.

### Sawn-Off Totals · constraint removal

tablefmt='trapdoor' has no totals row, yet the column sums show up stamped into the bottom rule, like └─Σ 42──┴─Σ 3.14─┘. How: a datarow callable tallies numbers in a closure as rows render, and the linebelow callable prints the tally.

Round 1 · Pitch #6 · Initial novelty 4 · Initial usefulness 4

**Summing already-formatted strings breaks on intfmt commas and float noise, and the Σ label overflows narrow columns.**

Novelty 4 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — datarow receives padded, formatted cell strings, not raw values, and linebelow receives only (padded_widths, colaligns).

**Bad trip** — The sum label is wider than its column. 'Σ 18' is too long for a 1-digit int column, and float drift like 0.30000000000000004 makes it worse.

**Cheap check** — Render [[9,0.1],[9,0.2]] and assert the bottom rule is the same width as the top rule.

### Ruler Row · inversion

Villain move: a 2-column table misaligns by one char and nobody can tell which side is wrong. Feature: a new RULER sentinel row, a sibling of SEPARATING_LINE, that you drop anywhere in the data. Wherever it lands, it renders each column's inner width, with padding excluded, as a span like '│◂ 4 ▸│◂ 9 ▸│'. The twist is that the ruler lives inside the data, not on the border. Test: pin a 2-column grid with RULER after row 1.

Round 2 · Pitch #9

**duplicate of #1**

Novelty 2 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — SEPARATING_LINE is special-cased in _pad_row, _remove_separating_lines and _format_table, so a new sentinel needs several new core branches.

**Bad trip** — SEPARATING_LINE is special-cased in several places: type inference, width calc and row building. RULER will miss one of them, so its repr inflates widths or turns a numeric column into text.

**Cheap check** — grep -c SEPARATING_LINE tabulate/__init__.py, then put RULER in a float column and check the alignment.

### Nail Holes · cross-domain analogy

Borrowed from deinstallation walkthroughs, where registrars find empty walls by their leftover nail holes. A new module global NAIL_HOLES=False only works with PRESERVE_WHITESPACE. When it's on, every whitespace-only cell shows one '·' per space it holds, so '   ' becomes '···'. How: a global flips how invisible padding renders, so sneaky trailing spaces finally show up. Dropped step: the operator never goes hunting for whitespace bugs. Test: pin a cell of exactly 3 spaces.

Round 2 · Pitch #12

**Too narrow, and the alignment padding gets dotted too, so the count is wrong.**

Novelty 2 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — PRESERVE_WHITESPACE is a module global. The NAIL_HOLES behavior does not exist.

**Bad trip** — Dots get applied after _align_column, so the alignment padding becomes dots too. A 3-space cell in a 5-wide column shows 5 dots, not 3.

**Cheap check** — Pin a '   ' cell next to a 5-char cell and count the dots.

### Outgoing Loan Ledger · cross-domain analogy

Borrowed from the registrar's outgoing-loan register, where every lent object gets a line naming who has it. In a new 'registrar' format you mark a cell by starting its string with '⇢', like '⇢Tate'. The datarow callable swaps that cell for a width-fitted '⟨ L1 ⟩' tag and records it in a closure. The linebelow callable then prints the register under the table: 'L1 r2·c3 → Tate'. How: a glyph inside the data marks the loan, and the border keeps the paperwork. Dropped assumptions: a cell doesn't have to hold its own value, and a table doesn't have to end at its last row. Test: pin a 3-row table with two loans and their ledger lines.

Round 3 · Pitch #19 · Initial novelty 3 · Initial usefulness 3

**duplicate of #6**

Novelty 3 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — datarow callables get (cells, colwidths, colaligns) with no row index, so the r·c coordinates would depend on a call counter.

**Bad trip** — The '⟨ L1 ⟩' tag is 6 wide but a cell like '⇢Al' only sizes its column to 3, so the tag spills and the border breaks. datarow also gets no row index, so r·c coordinates depend on a fragile call counter.

**Cheap check** — Render one row ['⇢Al','x'] and assert all lines have the same width.

### Facsimile on the Wall · cross-domain analogy

Borrowed from museums that hang a full-size photo where a lent painting used to be. A new module global LENT=None, off by default, takes a set of (row, col) coordinates. Each listed cell still shows its real value, but wrapped in ANSI dim and strikethrough codes with a '↗' suffix. Because widths are ANSI-aware, the columns stay aligned. How: you mark the loan by coordinates outside the data, and the original value stays on the wall as a ghost of itself. Dropped assumptions: lent means gone, and marking a cell means editing your data. Test: pin a 2x2 'grid' with LENT={(1,0)} and its exact escape codes.

Round 3 · Pitch #20

**Ambiguous coordinates and strikethrough many terminals ignore. The payoff is mostly invisible.**

Novelty 2 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — has_invisible is detected with _ansi_codes, so ANSI-wrapped cells align. The LENT global is unverified.

**Bad trip** — Coordinate base is ambiguous. With showindex on, or when headers count as row 0, LENT={(1,0)} ghosts the wrong cell. Many terminals also ignore strikethrough (\x1b[9m), so most of the effect never shows.

**Cheap check** — Render with LENT={(0,0)} and showindex=True and see which cell gets dimmed.

### Marked Deck · constraint removal

Nobody typed the columns, yet every row is marked: tablefmt='marked_deck' has a datarow callable that tries float() on each cell and stamps the left padding gutter with ♦ for numbers or ♠ for text, like │♦ 3.14│♠ kiwi│. How: the suit comes from the cell value itself, not colaligns, so a colalign override can't fool the read. Suits always print, headers or not, and the padding width stays the same. Ritual: a mixed column shows ♦♠♦ down the gutter and outs the dirty row on sight. Test: pin a 3-row table with colalign forced to 'left' and still-correct suits.

Round 3 · Pitch #21 · Initial novelty 2 · Initial usefulness 3

**float() marks 'nan' as a number and '1,000' as text, so the suits are wrong on exactly the dirty data they're meant to expose.**

Novelty 2 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — datarow callables receive padded cells after intfmt formatting.

**Bad trip** — float() accepts 'nan', 'inf' and 'Infinity', so text gets marked ♦. It rejects '1,000' from intfmt, so numbers get marked ♠. The marks lie on exactly the dirty data they're meant to expose.

**Cheap check** — Render rows ['nan'],['1,000'],['kiwi'] and check that the suits read ♠ ♦ ♠.

### The Prestige · constraint removal

You never named the columns, and the table notices: tablefmt='prestige' has a headerrow callable that sets a closure flag. It only fires when headers exist, so if it never fires, that silence is the 'no headers' signal. The datarow callable tallies value types as the rows render, then the linebelow callable reads both and reveals '↑ your card was: ♦ number · ♠ text', fitted to colwidths, and resets its state. With headers present it renders as a plain box. The reveal comes last, like a real trick. Test: pin the same 2-column data with and without headers.

Round 3 · Pitch #22

**duplicate of #6**

Novelty 2 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — headerrow is only appended when padded_headers is truthy, so its silence can be detected.

**Bad trip** — The fixed reveal line, '↑ your card was: ♦ number · ♠ text' at about 35 chars, can't fit under a narrow table. Fitting it to colwidths truncates the punchline into nonsense.

**Cheap check** — Render [[1,'a']] headerless and look at whether the reveal line is still readable.

### Tratteggio: Visible Restoration · cross-domain analogy

Borrowed from Italian conservators who fill paint losses with vertical hatching so repairs stay honest. A new 'tratteggio' TableFormat uses a callable DataRow slot that renders missing cells as width-fitted hatching ('‖‖‖‖') instead of blanks. Gaps become exhibits, not holes. The data is untouched and the restoration is reversible: switch formats and the hatching is gone.

Round 1 · Pitch #3

**Unverified premise.**

Novelty 4 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — Row callables get padded strings after missingval is applied, so None looks like an empty string.

### Loan Crate · cross-domain analogy

Borrowed from how registrars stencil travel crates for outgoing loans. A 'loan_crate' format makes the lineabove and linebelow slots callables that take colwidths and stencil handling marks into the borders, like '▲ THIS SIDE UP ▲ FRAGILE: CONTAINS FLOATS ▲', centered and clipped to the real table width. Your table ships to the terminal crated, ready for the next lender.

Round 1 · Pitch #4

**Unverified premise.**

Novelty 3 · Usefulness 4 · Feasibility 5

`tabulate/__init__.py` — Line callables get colwidths, so static stencils work. They never see data, so 'CONTAINS FLOATS' can't be detected.

### Tearprint: the receipt format · recombination

Tearprint (print + tear): a new named format, tablefmt="receipt", draws the table as a shop receipt. Its bottom-line slot is a callable that renders a zigzag tear edge with a stamped row count, like '/\/\ 7 ITEMS /\/\'. It uses one dict entry and no new kwargs, so every existing format stays byte-identical. Test: pin a 3-row receipt.

Round 1 · Pitch #7

**Unverified premise.**

Novelty 3 · Usefulness 4 · Feasibility 3

`tabulate/__init__.py` — linebelow callables get only (colwidths, colaligns), so the row count isn't available.

### Skimfold: tables that crease like road maps · recombination

Skimfold (skim + fold): a new module global, FOLD_AFTER=None, is off by default. When set to N, rows past the first and last N/2 collapse into one crease line, '≈≈ 41 rows folded ≈≈', drawn with wcwidth-safe padding so it fits any format. Long tables become glanceable without a new signature param. Test: pin a 50-row table with FOLD_AFTER=4.

Round 1 · Pitch #8

**Unverified premise.**

Novelty 2 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — A global plus row slicing in _format_table could work. 'Fits any format' is unverified, since HTML and LaTeX would break.

### Slack Ink · inversion

Villain move: trailing whitespace swallows the gap, so the columns look aligned until you paste them. Feature: a module global SLACK_INK=None, off by default. Set it to '·' and unused space inside each cell fills with ticks up to the inner width, with padding left blank, like '│ ab··· │ 12345 │'. The twist is that empty space becomes the ruler. Test: pin a 2-column 'simple' table with SLACK_INK='·'.

Round 2 · Pitch #10

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — PRESERVE_WHITESPACE is a module global, so a SLACK_INK global fits. Hooking fill into _align_column is unverified, and the 'simple' example wrongly shows │ borders.

### Wall Label: On Loan · cross-domain analogy

Borrowed from the 'On loan to…' cards museums hang where a lent object usually sits. A new sentinel tabulate.ON_LOAN goes in the existing missingval kwarg. The datarow callable in a new 'gallery' format spots it and pins a width-fitted card like '⟨ on loan ⟩' in the empty cell. How: the sentinel tells the slot why a value is gone, not just that it's gone. Ritual: the operator lends a value out on purpose instead of losing it. Test: pin a 3-row gallery table with two loans.

Round 2 · Pitch #11

**Unverified premise.**

Novelty 3 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — missingval only swaps out None values. A non-str sentinel gets iterated as a list, and width is measured from the sentinel, not the card.

### Card Force · constraint removal

The header row vanished, yet every column still gets named: tablefmt='card_force' with headers omitted has a lineabove callable that reads the inferred colaligns and stamps a suit per column, ♦ for numbers and ♠ for text, like ┌──♦──┬───♠───┐. The audience never named a card, but the magician already knew. With headers present it renders as a plain box. Test: pin a headerless 2-column table.

Round 2 · Pitch #13

**Unverified premise.**

Novelty 4 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — lineabove callables do get colwidths and colaligns. They never learn whether headers exist, so 'plain box with headers' is unsupported.

### Disappearing Ink · constraint removal

Nobody styled the subtitle, yet it's already fading: tablefmt='ink' maps to itself in multiline_formats, and its headerrow callable wraps every line after the first of a stacked header ('price\n(usd)') in ANSI dim codes. The extra line prints like ink still drying, and the ANSI-aware widths keep the columns aligned. The styling step moved out of your code and into the header slot. Test: pin a 2-line header and its exact escape codes.

Round 2 · Pitch #14

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — In multiline mode the headerrow callable runs once per line but never gets the line index. Tracking it needs closure state that persists between calls. Unverified.

### Perfolate: tear-along tables · recombination

Perfolate (perforate + paginate): tablefmt='perforated' adds a dotted '- - ✂ - - 5 - -' tear line after every 5th row, so long tables arrive pre-scored into chunks. How: a datarow callable counts rows in a closure and appends the perforation line to every 5th row, fitted to the colwidths, with nothing to slice by hand. Ritual: screenshot one strip and tear it off. Test: pin a 12-row table with two perforations.

Round 2 · Pitch #15

**Unverified premise.**

Novelty 3 · Usefulness 4 · Feasibility 3

`tabulate/__init__.py` — The datarow callable gets cells, colwidths and colaligns, but no row index. The counter must live in shared module state and reset somewhere. Multiline counts lines, not rows. Unverified.

### Stubmatch: tables torn from each other · recombination

Stubmatch (stub + match): tablefmt='stub' draws a ragged top and bottom edge whose zigzag is seeded by the hash of colwidths, so two tables with the same shape tear along the same edge. How: the lineabove and linebelow callables build a deterministic jag from colwidths, with no count and no random state. Ritual: print yesterday's and today's tables, and if the edges match the schema didn't drift. Test: pin two same-shape tables with identical edges.

Round 2 · Pitch #16

**Unverified premise.**

Novelty 4 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — lineabove and linebelow callables get colwidths, so a deterministic jag works. But colwidths follow content width, not schema, so 'no drift' is unsupported.

### Red Ink Ledger · inversion

Villain move: a lone minus sign gets lost in a 20-column wall and the loss reads as profit. Feature: tablefmt='ledger', whose datarow callable rewrites numeric negatives into accountant parentheses, '-12.50' becoming '(12.50)', and hangs every positive with one trailing space so the digits still stack. How: the slot reformats sign, not value, and widths are fixed from colwidths. Dropped step: no custom floatfmt or sign wrangling. Ritual: 'close the books' by printing in ledger and reading only the brackets. Test: pin a 3-row column mixing gains and losses.

Round 3 · Pitch #18

**Unverified premise.**

Novelty 2 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — A datarow callable gets cells that are already padded and aligned. It can't widen colwidths, so '(12.50)' overflows. A fix is unverified.

### Stationbreak: dividers that announce the next stop · recombination

Stationbreak (station + break): tabulate.Stop('Q3') is a str subclass of SEPARATING_LINE that you drop into the rows. It renders as a full-width divider, '├── next stop: Q3 ──────┤', clipped to the colwidths. How: the existing sentinel check catches it as a divider, and the format's linebetweenrows slot reads the label off the instance. Old code that tests for SEPARATING_LINE keeps working, and plain dividers stay byte-identical. Assumptions dropped: dividers are mute, and grouping needs its own column. Test: pin a 'grid' table with two Stops.

Round 3 · Pitch #24

**Unverified premise.**

Novelty 4 · Usefulness 4 · Feasibility 2

`tabulate/__init__.py` — _is_separating_line_value uses 'type(value) is str', so subclasses fail. Line callables never see the row, so the label can't be read.

## Integration

**Try to disprove Optional DITTO module global that replaces repeated cells with a ditto mark**

Spike DITTO behind the global, then try to break it in three ways. (1) Invariance: run the full suite with DITTO=None. Any diff in existing output kills it. (2) Geometry: render 12 fixtures with DITTO off and set to '〃'. Cover plain, grid, pipe, simple, a decimal-aligned numeric column, ANSI-colored cells, emoji and CJK cells, maxcolwidths wrapping, showindex, SEPARATING_LINE, and the cases with and without wcwidth installed. If any line's display width differs between the two renders, it fails. (3) Equality traps: raw [[1],[1.0],[True]] must not ditto, and [[nan],[nan]] must not crash. Either failure means raw == is the wrong comparator, so switch to (type, value). (4) Delight: 5 people hunt the lone 'Bern' in 300 rows of 'Berlin', once with DITTO and once without, in alternating order. If median spot time isn't at least 30% faster with dittos, the feature is a toy. Cut it.

**First step** — Add test/test_ditto.py with no library changes. Include the Berlin/Bern 4-row pin, the 1.0001/1.0002 floatfmt='.2f' pin, the 1/1.0/True no-collapse case, and a parametrized width-invariance test over the fixtures. Mark it xfail(strict=True) so the next commit has to make it pass honestly.
