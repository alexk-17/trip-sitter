# Trip report

what feature would make this table library weirdly delightful?

**Partial trip** — time ran out during variants.

## Set & setting

Dream up one weirdly delightful, opt-in feature for this table library that people will want to show off but that still feels like tabulate.

Assumes delight comes from new styles, new rendering behavior or new CLI options, not a redesign. The best fit is a new TableFormat, a registry entry or a separate helper, since the tabulate() signature is frozen. Existing format output must not change by a single byte. No new required dependencies. Pure Python, 3.10 or newer.

**Success** — A short pitch for one feature, with a sample call and the plain-text output it would print. The design keeps test_api's signature check and the existing test_output expectations passing unchanged.

**Repo facts**

- `tabulate/__init__.py` — The core API is a single tabulate() function. A TableFormat namedtuple controls output: four line slots, header and data row slots, padding, and with_header_hide.
- `tabulate/__init__.py` — Line and row slots accept a Line/DataRow, None, or a function of column widths, alignments and cells. This is the main extension point for new table styles.
- `tabulate/__init__.py` — Named styles live in the private _table_formats dict, which has about 40 entries from grid and outline to html, latex and jira. 'github' is an alias for 'pipe', and the public tabulate_formats list is built from its sorted keys.
- `tabulate/__init__.py` — An unknown tablefmt string quietly falls back to 'simple'. tablefmt can also be a TableFormat instance, so custom styles work without touching the registry.
- `tabulate/__init__.py` — _format_table assembles the output line by line. SEPARATING_LINE (the \001 character) in a row draws a divider. Bodies of html formats come back as a JupyterHTMLStr for notebook display.
- `tabulate/__init__.py` — Each column's type (int, float, bool, str) is inferred to choose alignment and number formatting. Optional wcwidth support and ANSI stripping keep widths right for wide and colored text.
- `test/test_api.py` — A test locks the tabulate() signature to exactly 20 parameters with set defaults. Adding a keyword argument breaks it, and tabulate_formats must stay a list of strings.
- `tabulate/cli.py` — The CLI reads rsv, csv or jsonl and exposes header, float, int and format options. It imports tabulate and tabulate_formats from the package.

**Boundaries**

- Don't change the tabulate() or simple_separated_format() signatures
- Don't change the output of any existing tablefmt
- No new required runtime dependencies
- Repo data only: no network, no running code, no personal details
- Trip language is metaphor only: never suggest substances or real doses
- Only the runner may run tests in isolated scratch copies. Keep private data private.

## Sitter loop

Rounds used 3 · adaptive dose · stopped at time budget

**inversion** · 2 → 2 → 2

- Round 1 · hold — Strong fit. Redact the header cell too and handle wide characters.
- Round 2 · hold — Third redaction pitch. Clearance tiers are the hook, so show level=2 next to level=1.
- Round 3 · trip more — Too close to earlier clearance-level pitches. Find a reveal that isn't tiered masking.

**cross-domain analogy** · 2 → 2 → 3

- Round 1 · hold — Explain how hatching differs from missingval='¦¦¦'. Width-filling is the selling point.
- Round 2 · trip more — Sample is wrong: the float column is 4 wide, not 6. Also reads like Tratteggio redux.
- Round 3 · hold — Clear payoff. Make the footer easier to scan than a flat list of indices.

**constraint removal** · 2 → 2 → 2

- Round 1 · hold — Totals mean re-parsing formatted strings. Also cover multiline rows and reuse.
- Round 2 · hold — Best of the round. Use rounded_outline, and handle names wider than their column.
- Round 3 · hold — Fun trick. Spell out how headers and multiline rows behave.

**recombination** · 2 → 2 → 2

- Round 1 · hold — Most useful so far. Define how rows pair up, by key or position.
- Round 2 · hold — Sample drops the headers. Too close to diffulate, so find a stranger pairing payoff.
- Round 3 · trip more — Use real format names and fuzzy matching. Exact re-render matching is too brittle.

**Bad trips caught** · 0

**Original keeper pitches**

- Round 1 · Pitch #2 · inversion · Blackout Marker — Villain move: your first demo table leaks the api_key column onto a projector. Flipped: tabulate.redacted(base='simple', cols=['api_key']) returns a TableFormat whose datarow function swaps the chosen columns for █ runs at the true column width, so the layout never shifts. Sample: tabulate(rows, headers, tablefmt=redacted(cols=[1])) prints 'alice  ██████' and 'bob    ██████'. It uses the existing callable-slot hook. No registry entry, no new kwarg, no dependency.
- Round 1 · Pitch #7 · recombination · diffulate: tabulate + git diff — New verb: to diffulate is to compare two tables by rendering them as one. A separate helper, diffulate(old, new, headers=...), pairs rows and calls tabulate() with a custom TableFormat, so neither tabulate()'s signature nor any existing format changes. Changed cells print as old→new, added rows get +, dropped rows get -. Call: print(diffulate([["bob",3]],[["bob",5],["amy",1]],headers=["who","n"])) →
  who   n
  ---   ----
~ bob   3→5
+ amy   1
- Round 2 · Pitch #14 · constraint removal · The Header in the Lid — The header row vanishes and the names turn up engraved in the top border: lidded(['item','qty'], base='rounded') returns a fresh TableFormat whose lineabove function writes each name into its own width-measured gap. Headers are fixed config, not running state, so one lidded() can be reused, and multiline rows pass through the base datarow unchanged. Sample: print(tabulate([['tea',2.5],['cake',4]], tablefmt=lidded(['item','qty']))) prints '╭─item─┬─qty─╮' / '│ tea  │ 2.5 │' / '│ cake │ 4.0 │' / '╰──────┴─────╯'. It reuses the callable-slot hook, needs no registry entry or new kwarg, and gives you a table one line shorter.

## Keepers

### 1. Header in the Lid: a lidded() style helper that carves column names into the top border

Add a standalone helper, lidded(headers, base='rounded_outline'), to tabulate/__init__.py. It returns a new TableFormat copied from the base style with two changes. First, lineabove becomes a function that writes each header name into its own width-measured gap in the top border. Second, the header row is dropped. It plugs into the existing callable-slot hook and is passed straight in as tablefmt. Because it adds no registry entry and no new keyword argument, tabulate() keeps its frozen 20-parameter signature, tabulate_formats stays unchanged, and every existing format prints byte-for-byte the same. The headers are fixed when lidded() is called, so one lid can be reused across tables. Multiline and data rows pass through the base style's datarow untouched. Edge rule: if a name is longer than its column, it is cut to fit with an ellipsis, so the border width never moves. The real base name is 'rounded_outline', because there is no 'rounded' key and an unknown name would silently fall back to 'simple'. Example: print(tabulate([['tea',2.5],['cake',4]], tablefmt=lidded(['item','qty']))) prints four lines: '╭─item─┬─qty─╮' / '│ tea  │ 2.5 │' / '│ cake │ 4   │' / '╰──────┴─────╯'. The 4 stays '4' rather than '4.0', because the default 'g' float format and decimal alignment apply. The result is one line shorter than a normal table and very easy to show off. Tests to add: the exact output above; a header longer than its column gets clipped; output with a lid is unchanged when reused; and a guard confirming tabulate_formats and the signature test are untouched.

Pitch #14 · Novelty 4 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — _build_line calls a callable linefmt with padded colwidths and colaligns, and _format_table calls lineabove before any rows. 'rounded_outline' exists, but 'rounded' does not. Truncating names wider than their column is new code and unverified.

**Risk** — Without headers, widths come from the data alone. 'quantity' over a 1-char column either overflows the lid or truncates silently. base='rounded' doesn't exist and may slip quietly through the fallback.

### 2. Add diffulate(): show two tables' differences as one tabulate table

Add a new standalone helper, diffulate(old, new, headers=...), in the tabulate package next to tabulate(). It pairs rows from two tables by their first column, marks each row with a prefix column (~ changed, + added, - removed, blank unchanged), and writes changed cells as old→new. It then renders the result by calling tabulate() with a TableFormat it builds itself, so the frozen 20-parameter tabulate() signature, the _table_formats registry, tabulate_formats and every existing format's output stay byte-for-byte the same. It needs no new dependencies and works on Python 3.10+. Example: print(diffulate([["bob",3]], [["bob",5],["amy",1]], headers=["who","n"])) should print a header row 'who  n', a dashed rule, then '~ bob  3→5' and '+ amy  1'. The tests should cover added, removed, changed and unchanged rows, check that number columns holding → strings still line up, and confirm that test_api's signature check and the current test_output expectations pass without edits.

Pitch #7 · Novelty 3 · Usefulness 5 · Feasibility 4

`tabulate/__init__.py` — tabulate() accepts a TableFormat instance as tablefmt and maps strings through _table_formats.get with a 'simple' fallback. The pairing logic and the marker column are new and unverified.

**Risk** — A '3→5' cell turns the numeric column into str. Unchanged numbers flip to left-aligned and lose floatfmt, so the diff disagrees with both source tables. Duplicate keys pair rows arbitrarily.

### 3. redacted(): a table format that blacks out chosen columns

Add redacted(cols, base='simple'). It returns a copy of the base TableFormat whose datarow function replaces each selected column's padded cell with '█' for the cell's full width (keeping the padding spaces), then joins the cells the same way the base DataRow does. Header labels stay visible. The user can show the shape of real data on screen without exposing the secret values. It hooks only into the callable datarow slot, so there's no new keyword argument and no registry key, and every existing format keeps its exact output. Test: tabulate([['a','ab'],['b','abcdefghij']], tablefmt=redacted(cols=[1])) should print both data rows with exactly 10 '█' each, no 'ab' substring anywhere in the body, and all data lines the same length as the unredacted output.

Pitch #2 · Novelty 3 · Usefulness 4 · Feasibility 5

`tabulate/__init__.py` — _build_row passes padded_cells, colwidths and colaligns to a callable datarow. Padded cells in one column all share the column width. Multiline rows call datarow once per sub-line through _append_multiline_row.

**Risk** — Bars are drawn at the secret's true width, so a 6-char key and a 40-char key look different on the projector. The length leaks. The header cell goes through headerrow, not datarow, so it never gets blacked out.

## Wildcard

### Raking Light · cross-domain analogy

Registrars sweep a lamp low across a canvas and the hidden underdrawing appears. New ritual: after you print a table, you pass the light over it. You never ask what precision your formatting threw away, so raking(rows, headers, floatfmt='.1f') does the asking. It calls tabulate() untouched, compares each raw value with its rendered cell, and adds one underdrawing line for every cell where formatting dropped digits. print(raking([['pi',3.14159],['e',2.71828]],['k','v'],floatfmt='.1f')) → 'k      v' / '---  ---' / 'pi   3.1' / 'e    2.7' / '~ underdrawing: v·0 3.14159 · v·1 2.71828 ~'. The extra lines go below the table and the table itself stays byte-identical. It's a separate helper, so the signature stays frozen.

Round 3 · Pitch #19

**A long shot that pays off: it shows which digits your floatfmt dropped and leaves the table bytes unchanged.**

Novelty 3 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — _format takes floatfmt and intfmt, so a wrapper can re-render each raw value and compare. Number parsing ('007', '1e3') and multiline mapping are unverified.

**Bad trip** — Comparing str(raw) to the cell misses losses the parser causes, like '007' becoming 7 or '1e3' becoming 1000. It also can't map cells back once multiline, ANSI or a missingval shifts the layout.

**Cheap check** — raking([['a','007'],['b',2.71828]],['k','v'],floatfmt='.1f'). If 007 isn't flagged, the lamp is half blind.

## Graveyard

### Peephole Clearance · inversion

Villain move: you redact everything and the table becomes useless, so a teammate pastes the raw version instead. Flipped: headers carry a clearance tag like 'card@2'. A helper, tabulate.clearance(rows, headers, level=1), shreds each over-clearance column to a peephole: the header keeps only its first glyph, cells keep only their last two display cells, and the rest becomes '░'. Widths are measured with the existing wcwidth/ANSI path, so a wide final glyph counts as two cells and colors never skew the grid. Sample: print(clearance([['ada','4111222233334444']],['who','card@2'])) prints 'who  c░░░░░░░░░░░░░░░' / 'ada  ░░░░░░░░░░░░░░44'. Raising level=2 reveals the column in full. The tags are stripped before tabulate() is called, so its signature stays untouched.

Round 2 · Pitch #10

**duplicate of #2**

Novelty 3 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — _visible_width exists. Header tag parsing is unverified, and it would eat headers like 'user@host'.

**Bad trip** — A peephole that keeps the last 2 cells shows a short value (CVV '42', PIN suffix) in full. The '@n' tag parser also eats legit headers like 'user@host'.

**Cheap check** — clearance([['x','42']],['who','pin@2'],level=1) plus a header named 'a@b'. If either shows unredacted or mangled, it fails.

### Rank Without Name · inversion

Villain move: you black out the salary column and the table turns into a wall of bars nobody can use. Flipped: degrade precision, don't mask. tabulate.ranked(rows, headers, tiers={'salary':3}, level=1) rewrites cells before tabulate() sees them, using the existing int/float inference. Level 1 shows only each value's rank in its column, level 2 a rounded magnitude, level 3 the raw number. Sample at level=1: 'who salary' / '--- ------' / 'ada #1' / 'bo #2'. At level=2: 'ada ~90k' / 'bo ~50k'. The ordering survives every tier, so the table still answers who earns more without saying how much. It's preprocessing only, with no kwarg and no registry entry, and every existing format stays byte-identical.

Round 3 · Pitch #17

**duplicate of #2**

Novelty 2 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — The tier and rank semantics are new. Ties get ranks that imply a false order. Unverified.

**Bad trip** — Ties get distinct ranks (#1/#2), which invents a false order. String ranks sort '#10' before '#2' and left-align. '~90k' mangles small or negative values.

**Cheap check** — ranked rows with two equal salaries at level=1. If they aren't both #1, it fabricates info.

### Tratteggio Mode · cross-domain analogy

Conservators fill lost paint with fine vertical hatching so viewers can tell repair from original. tablefmt='tratteggio' does the same for data: a new TableFormat whose datarow function fills every empty or missing cell with width-matched '¦¦¦' strokes instead of blank space, so the gaps are visible as restored areas. Example: tabulate([[1,None],[2,3.5]], tablefmt='tratteggio') prints '1  ¦¦¦¦' / '2   3.5'. It's a registry entry only: the signature is untouched and no existing format changes.

Round 1 · Pitch #3

**Datarow can't tell None from '', so the 'restored' claim is false.**

Novelty 4 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — The datarow callable only receives padded strings, and missingval substitution happens earlier in _format.

**Bad trip** — The datarow only sees padded strings, so a None cell and a real '' look the same. Every legit blank gets hatched as 'restored'. The sample's 4 strokes also don't match the 3-wide column.

**Cheap check** — tabulate([[1,None],[2,'']], tablefmt='tratteggio'). If both rows hatch, the provenance claim is broken.

### Passe-partout · cross-domain analogy

Registrars float a work inside a mat so you see its true size against the frame. tablefmt=passepartout() is a TableFormat whose datarow function reads the final column widths and repaints each cell's alignment slack with '·', so every value sits visibly inside its full column. Why it isn't missingval='¦¦¦': missingval swaps a fixed literal into None cells only, and a 3-char string can widen a narrow column or fall short of a wide one. The mat fills whatever width the layout settled on, in every cell, and never shifts a byte of geometry. tabulate([['tea',2.5],['cake',14]],tablefmt=passepartout()) → 'tea·  ···2.5' / 'cake  ··14.0'. It uses the callable slot hook, adds no registry key, and leaves the signature frozen.

Round 2 · Pitch #11 · Initial novelty 2 · Initial usefulness 3

**duplicate of #3**

Novelty 2 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — Padded cells mix alignment slack with real spaces in the data. Same datarow whitespace-repaint trick.

**Bad trip** — Padded cells don't separate alignment slack from real data spaces. Leading or trailing spaces in values get dotted over, which changes the data, and decimal-aligned floats get dots inside the number gutter.

**Cheap check** — tabulate([[' x '],['yy']], tablefmt=passepartout()). If the data's own spaces become '·', it's lying.

### Sawn-in-Half Totals · constraint removal

No sum() call anywhere: tablefmt=sawn_in_half() returns a fresh TableFormat whose DataRow function tallies numeric cells in a closure as each row passes, and whose linebelow function prints the totals as the bottom border. tabulate([[1,2],[3,4]], tablefmt=sawn_in_half()) closes with '== 4 == 6 =='. The arithmetic was smuggled into the border, and the registry and every existing format stay byte-identical.

Round 1 · Pitch #6 · Initial novelty 4 · Initial usefulness 4

**State in the closure leaks across renders, and re-parsing formatted strings is fragile.**

Novelty 4 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — A callable linebelow gets only widths and aligns, so totals need state carried over from datarow calls.

**Bad trip** — Closure state survives between calls, so reusing one sawn_in_half() double-counts. Multiline rows call datarow once per sub-line, and re-parsing '1,000' or 'g'-formatted floats either drops cells or crashes.

**Cheap check** — Render the same fmt object twice. If the second footer reads '== 8 == 12 ==', the state leaked.

### tablefmt='receipt': tabulate + tear-off slip · recombination

New verb: to receipt is to print a table like a till slip and tear it off. A new 'receipt' entry in _table_formats uses line-slot functions of column widths to draw zigzag torn edges for lineabove and linebelow, and dotted leaders for the header rule. It's opt-in and appends one string to tabulate_formats, so nothing else moves a byte. Call: print(tabulate([["tea",2.5],["cake",4]],["item","$"],tablefmt="receipt")) →
/\/\/\/\/\/\/\
 item     $
 .............
 tea    2.5
 cake   4.0
\/\/\/\/\/\/\/

Round 1 · Pitch #8 · Initial novelty 3 · Initial usefulness 3

**duplicate of #14**

Novelty 3 · Usefulness 2 · Feasibility 4

`test/test_api.py` — The test only requires tabulate_formats to be a list of strings. The sample output is fabricated, since 'g' renders 4 as '4'.

**Bad trip** — The '/\' zigzag only tiles even widths, so odd total widths leave ragged corners. The sample is fake too: default 'g' renders 4 as '4', not '4.0'. Docs or README tests that list every format may break on the new key.

**Cheap check** — Render receipt with 1-, 2- and 3-char columns and assert every line has the same visible width. Grep the tests for hardcoded format lists.

### Levitating Headers · constraint removal

The step where you shorten long column names vanishes: column widths ignore the headers, and any name wider than its column floats above the table on its own line, with a leader dropping into that column's center. levitate(rows, headers, tablefmt='rounded_outline') calls tabulate() with no headers, finds each column's center from where the ┬ dividers fall in the top border, and stacks the headers top to bottom so their wcwidth-measured spans never overlap. Each drop line lands on a ┴ in the top border. Sample: print(levitate([['ada',1200],['bo',85]], ['customer_name','quarterly_revenue_usd'])) → '   customer_name' / '   │      quarterly_revenue_usd' / '   │      │' / '╭──┴──┬───┴──╮' / '│ ada │ 1200 │' / '│ bo  │   85 │' / '╰─────┴──────╯'. The table stays as narrow as its data. It's a separate helper, so tabulate()'s signature is untouched and no existing format changes.

Round 3 · Pitch #22 · Initial novelty 5 · Initial usefulness 4

**It relies on border glyphs that simple and pipe don't have, and tall header stacks make it worse than lidded.**

Novelty 5 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — The simple format has no ┬ top border to parse. Centering the outer columns is unspecified.

**Bad trip** — Centers come from ┬, but outer columns have no ┬, and simple or pipe formats have no top border at all. N long headers also stack N lines high, so wide tables tower.

**Cheap check** — levitate(rows, hdrs, tablefmt='simple') and a 6-column table. If it crashes or the drops miss their columns, it fails.

### proofulate: proofread + window-shop · recombination

New verb: to proofulate is to try on every outfit before going out. How it works: proofsheet(rows, headers, fmts=['simple','pipe','rounded']) calls tabulate() once per format and splices the blocks side by side, like a photo contact sheet, each one captioned with its tablefmt name. Call: print(proofsheet([['tea',2.5]],['item','qty'],fmts=['simple','pipe'])) → '[simple]      [pipe]' / 'item    qty   | item   |   qty |' / '------  -----  |:-------|------:|' / 'tea     2.5   | tea    |   2.5 |'. You pick a look by eye, not by reading the docs. The CLI gains --proof. Each block is plain tabulate() output, so every existing format stays byte-identical.

Round 3 · Pitch #24

**Handy but familiar. Blocks of unequal height and html output break the splice.**

Novelty 2 · Usefulness 4 · Feasibility 4

`tabulate/cli.py` — The CLI checks the format value against tabulate_formats. --proof is unverified.

**Bad trip** — Blocks have unequal heights (grid vs simple) and need padding to splice. html and latex blocks are wide and multi-line, so the sheet blows past the terminal. The sample's header already mis-splices.

**Cheap check** — proofsheet(rows, hdrs, fmts=['simple','grid','html']). Assert every line has the same visible width and no block bleeds into its neighbor.

### Salon Hang · cross-domain analogy

Nineteenth-century salons hung paintings frame to frame from floor to ceiling. salon([t1, t2, t3], wall=60) takes tables tabulate() has already rendered, measures each block's display width with the existing wcwidth/ANSI path, and packs them side by side into rows no wider than the wall. Blocks are top-aligned with a two-space gap. It drops the assumption that one print shows one table. print(salon([tabulate([[1]],['a']), tabulate([[2]],['b'])], wall=20)) → '  a    b' / '---  ---' / '  1    2'. The ritual is the hang: you curate the whole wall. The CLI could add --salon to hang several files at once. It works on strings only, needs no TableFormat or registry entry, and leaves every existing format unchanged.

Round 3 · Pitch #20 · Initial novelty 3 · Initial usefulness 4

**duplicate of #24**

Novelty 3 · Usefulness 3 · Feasibility 4

`tabulate/__init__.py` — _visible_width exists. The packing logic and --salon are unverified.

**Bad trip** — A block wider than the wall either loops, overflows or gets dropped. Unequal block heights need right-padding, and ANSI or wide glyphs at line ends skew the gap math.

**Cheap check** — salon([tabulate([['x'*30]])], wall=10). If it doesn't print one overflowing block and terminate, it fails.

### The Vanishing Knife · constraint removal

You never place a divider: cut(rows, by=0) slips SEPARATING_LINE between rows wherever the raw key value changes, then hands off to tabulate() untouched. The work happens on raw rows before formatting, so nothing is re-parsed, a multiline cell is still one row and never gets split, and the helper keeps no state between calls. Sample: print(tabulate(cut([['red','ada'],['red','bo'],['blue','cy']]),['team','who'])) prints 'team  who' / '----  ---' / 'red   ada' / 'red   bo' / '----  ---' / 'blue  cy'. Grouping is driven by the data, and every existing format stays byte-identical.

Round 2 · Pitch #13

**Too tame to show off. It's just SEPARATING_LINE insertion, which users can already do.**

Novelty 2 · Usefulness 4 · Feasibility 4

`tabulate/__init__.py` — _format_table draws SEPARATING_LINE rows using linebetweenrows, linebelowheader, linebelow or lineabove, falling back to an empty Line.

**Bad trip** — SEPARATING_LINE only renders in formats with a usable rule. html, tsv and plain can leak raw \001 or silently drop the cut. Dict, DataFrame and iterator inputs can't take spliced rows.

**Cheap check** — print(repr(tabulate(cut(rows,by=0), tablefmt=f))) for f in tabulate_formats, then grep for '\x01'.

### zipperlate: zip + collate · recombination

New verb: to zipperlate is to merge two tables by interleaving their paired rows. The helper zipperlate(a, b, headers, key='who') sits outside tabulate() and pairs rows by key value, or by position when key=None. Each pair renders as two adjacent rows joined by a ┐┘ gutter, and SEPARATING_LINE goes between pairs. A row without a partner gets a lone ╴. Call: zipperlate([['bob',3]],[['bob',5],['amy',1]],['who','n'],key='who') → '┐ bob 3' / '┘ bob 5' / '────' / '╴ amy 1'. The signature stays frozen and no existing format changes.

Round 2 · Pitch #15

**duplicate of #7**

Novelty 3 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — Pairing by key is new and unverified. The sample drops the headers.

**Bad trip** — Duplicate keys pair rows in arbitrary order, and key='who' needs a header lookup that dies when headers is 'keys' or 'firstrow'. The sample already loses the header row.

**Cheap check** — Two 'bob' rows in each input. If the output order changes when the inputs reorder, pairing is unstable.

### handshake: join + shake hands · recombination

New verb: to handshake is to set two tables facing each other with a gutter between them. handshake(a, b, headers, key=0) pairs rows on column 0 by default, or zips by position when key=None. It builds a custom TableFormat whose datarow function puts a gutter glyph in the middle: ⇄ for a matched pair, ← or → for an orphan pointing at the side it belongs to. Call: handshake([['bob',3],['cy',2]],[['bob',5],['amy',1]],['who','n']) → 'bob 3 ⇄ bob 5' / 'cy 2 ←' / '→ amy 1'. It's opt-in with no registry change, so every existing format stays byte-identical.

Round 2 · Pitch #16

**duplicate of #7**

Novelty 2 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — A gutter injected in datarow isn't counted in the colwidths that _build_line uses, so the borders come out short.

**Bad trip** — A gutter injected in datarow isn't counted in colwidths, so lineabove and linebelow come out shorter than the body. Orphan rows need '' placeholders, and those skew type inference and alignment.

**Cheap check** — Run handshake with a grid base and compare the length of every output line.

### The Sleeve · constraint removal

The wrapping step vanishes: long names are clipped to fit, and the clipped-off ending reappears outside the right edge of the box, like a card pulled from a sleeve. sleeve(width=6, base='rounded_outline') returns a TableFormat. Every slot in it is a function that caps each column at min(colwidth, width). The datarow function cuts overflowing cells at a display-cell boundary measured with wcwidth, ends them with '…', and prints the cut-off ending after the right border with a ↳. No text is lost; it just leaves the box. Sample: print(tabulate([['alexandria',3],['bo',5]], tablefmt=sleeve(width=6))) → '╭────────┬───╮' / '│ alexa… │ 3 │ ↳ndria' / '│ bo     │ 5 │' / '╰────────┴───╯'. It uses the callable-slot hook only: no registry entry, no new keyword argument, and every existing format stays byte-identical.

Round 3 · Pitch #21 · Initial novelty 4 · Initial usefulness 3

**Clipped numbers look real, the header escapes the cap, and the tail breaks terminal width.**

Novelty 4 · Usefulness 2 · Feasibility 2

`tabulate/__init__.py` — _append_multiline_row passes colwidths without padding to rows. The headerrow path is separate from datarow.

**Bad trip** — Headers go through headerrow, so the header stays uncapped and wider than the box. Clipped numbers like '12345…' sit in the box looking like real values. The ↳ tail breaks pipes and terminal width.

**Cheap check** — sleeve(width=4) with header 'longname' and cell 1234567. Check that the header is capped and every border line matches.

### Wax Seal · inversion

Villain move: someone quietly edits a number in the table you pasted into the incident doc and nobody notices. Flipped: a separate helper, tabulate.sealed(rows, headers, tablefmt='grid'), renders normally and stamps a final line with a short hash of every cell. tabulate.unseal(text) re-parses the table and shouts if any cell changed. Sample: print(sealed([['spam',42]],['item','qty'])) prints the usual grid, then a closing line: '~ sealed 3f9a·1r·2c ~'. The signature stays frozen and existing formats stay byte-identical. It sits beside tabulate() and is never inside it.

Round 1 · Pitch #1

**Unverified premise.**

Novelty 4 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — Renders through tabulate() and the TableFormat slots. No table parser exists here, so unseal() is unverified new work.

### Wall Label · cross-domain analogy

Every museum piece gets a tombstone label beside it. A separate helper, exhibit(table, accession='2026.14'), renders the table with any format, then adds a gallery card built from tabulate's own column-type inference: 'Untitled (Quarterly), 2026.14 · 3×4 · int, float, str on grid · Gift of csv'. The table now describes itself in museum voice. The CLI gains --exhibit, and tabulate() stays frozen.

Round 1 · Pitch #4

**Unverified premise.**

Novelty 4 · Usefulness 2 · Feasibility 4

`tabulate/cli.py` — The CLI knows its input format and could add a flag. Type inference is private, and exhibit() reusing it is unverified.

### The Vanishing Header · constraint removal

Forget headers and a separate helper, conjure(rows), pulls them out of the hat by naming each column from its inferred type and value shape, then hands off to tabulate() untouched. conjure([[3,'ada@x.io',True]]) prints 'count  email  flag' over '3  ada@x.io  True'. The labeling step is gone; it was hiding in type inference all along.

Round 1 · Pitch #5

**Unverified premise.**

Novelty 3 · Usefulness 2 · Feasibility 3

`tabulate/__init__.py` — Type inference covers int, float, bool and str only. Naming 'email' from the shape of a value is unverified new heuristics.

### Silhouette Ink · inversion

Villain move: you black out the api_key values but forget the header, and a projector shows 'api_key' in bold above the bars. Flipped: a helper, tabulate.silhouette(rows, headers, cols=['api_key']), rewrites the data before tabulate() sees it. Header and cells are inked glyph by glyph: '█' for narrow characters and the full-width '█' for wide ones, so CJK text keeps its true display width and spaces between words stay open. Each column becomes a blackout of its own shape instead of a uniform bar. Sample: print(silhouette([['alice','sk 9f'],['bob','鍵 42']],['who','api_key'],cols=[1])) prints 'who    ███████' / '-----  -------' / 'alice  ██ ██' / 'bob    █ ██'. It runs as preprocessing only, adds no TableFormat, no registry entry and no kwarg, and every existing format stays byte-identical.

Round 2 · Pitch #9

**Unverified premise.**

Novelty 2 · Usefulness 3 · Feasibility 3

`tabulate/__init__.py` — Optional wcwidth width measurement exists. A full-width block glyph is unverified, and the sample's wide cell loses a column.

### Lux Log · cross-domain analogy

Conservators log how much light each object takes and rotate the fragile ones off display. tablefmt=luxlog() fills numeric cells' slack with ░▒▓ shading in proportion to each value against its column max, so padding becomes a built-in bar. Big numbers glow, small ones sit in shadow. Unlike missingval, it never touches the cell text. It only spends the leftover width tabulate already reserved, so alignment holds. tabulate([['a',3],['b',30]],tablefmt=luxlog()) → 'a  ░░   3' / 'b  ▓▓▓▓30'. A factory returns a TableFormat with a closure over the column maxima, and every existing format stays byte-identical.

Round 2 · Pitch #12

**Unverified premise.**

Novelty 4 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — Datarow gets padded strings one row at a time. Column maxima can't be known before row one renders.

### Folded Memo · inversion

Villain move: your demo table includes the one customer row legal said never to show. Flipped: whole rows get clearance, not columns. Wrap a row as above(row, tier=2). folded(base='simple', level=1) returns a TableFormat whose datarow function spots the sentinel and draws a width-measured fold line in place of each run of over-clearance rows, with a count. Sample at level=1: 'who n' / '--- --' / 'ada 3' / '── 1 row above L1 ──' / 'cy 7'. At level=2 the fold opens: 'ada 3' / 'bo 5' / 'cy 7'. Readers see that something is hidden and how much, but never what. It uses the callable-slot hook, needs no registry entry, and leaves the signature frozen.

Round 3 · Pitch #18

**Unverified premise.**

Novelty 3 · Usefulness 3 · Feasibility 2

`tabulate/__init__.py` — The datarow callable gets only padded strings and must return one line per row, so it can't merge runs. Sentinel survival is unverified.

### sniffulate: sniff + translate · recombination

New verb: to sniffulate is to smell which tablefmt made a pasted table, then re-pour it into another. How it works: a helper sniff(text) parses the cells, re-renders them through every name in tabulate_formats, and returns the one that matches byte for byte. retab(text, to=...) then renders those same cells into the new format. Call: print(sniff('| item | qty |\n|:-----|----:|\n| tea  | 2.5 |')) → 'pipe (aka github)'. print(retab(same_text, to='rounded')) → '╭──────┬─────╮' / '│ item │ qty │' / '├──────┼─────┤' / '│ tea  │ 2.5 │' / '╰──────┴─────╯'. The CLI gains --from-table. It's pure helpers: the signature stays frozen and the registry is untouched.

Round 3 · Pitch #23

**Unverified premise.**

Novelty 3 · Usefulness 4 · Feasibility 2

`tabulate/__init__.py` — No 'rounded' format exists, so it falls back to simple. Real pipe output pads wider, so the sample input wouldn't match byte for byte.

## Integration

**Try to disprove Header in the Lid: a lidded() style helper that carves column names into the top border**

One scratch test file, three asserts, run by the runner on an isolated copy. Write lidded(headers, base='rounded_outline') as a ~20-line closure: copy the base TableFormat via _replace, set headerrow=None and linebelowheader=None, and make lineabove(colwidths, colaligns) build '╭' + '┬'.join(center_or_clip(name, w, '─')) + '╮'. Assert 1, golden: tabulate([['tea',2.5],['cake',4]], tablefmt=lidded(['item','qty'])) equals exactly '╭─item─┬─qty─╮\n│ tea  │ 2.5 │\n│ cake │ 4   │\n╰──────┴─────╯'. Assert 2, overflow: tabulate([['x',1]], tablefmt=lidded(['quantity','n'])) gives lines that all share one display width, and the clipped name ends in '…'. Assert 3, reuse plus no leakage: render the same lid twice and get byte-identical output, then confirm lidded('x', base='rounded') raises ValueError instead of silently falling back to 'simple'. Before and after, run the untouched test_api.py and test_output.py. Kill thresholds: the idea is dead if any one of these happens. (a) The golden output differs by even one byte. (b) The overflow case has more than 0 lines whose width differs from the bottom border. (c) A reused lid gives a different result. (d) Any existing test changes state, or tabulate_formats gains an entry. (e) The callable lineabove gets unpadded widths, which would mean the geometry claim was a hallucination.

**First step** — Commit test/test_lidded.py with only the golden-output and overflow asserts, importing lidded from tabulate. Expect them to fail on ImportError. That red commit pins the exact bytes before any implementation exists.

## Variant comparison

**Comparison incomplete.**

2 variants from 2 distinct pitches

Tests · `python3 -m pytest`

### 1. Header in the Lid: a lidded() style helper that carves column names into the top border · Pitch #14

Add a standalone helper, lidded(headers, base='rounded_outline'), to tabulate/__init__.py. It returns a new TableFormat copied from the base style with two changes. First, lineabove becomes a function that writes each header name into its own width-measured gap in the top border. Second, the header row is dropped. It plugs into the existing callable-slot hook and is passed straight in as tablefmt. Because it adds no registry entry and no new keyword argument, tabulate() keeps its frozen 20-parameter signature, tabulate_formats stays unchanged, and every existing format prints byte-for-byte the same. The headers are fixed when lidded() is called, so one lid can be reused across tables. Multiline and data rows pass through the base style's datarow untouched. Edge rule: if a name is longer than its column, it is cut to fit with an ellipsis, so the border width never moves. The real base name is 'rounded_outline', because there is no 'rounded' key and an unknown name would silently fall back to 'simple'. Example: print(tabulate([['tea',2.5],['cake',4]], tablefmt=lidded(['item','qty']))) prints four lines: '╭─item─┬─qty─╮' / '│ tea  │ 2.5 │' / '│ cake │ 4   │' / '╰──────┴─────╯'. The 4 stays '4' rather than '4.0', because the default 'g' float format and decimal alignment apply. The result is one line shorter than a normal table and very easy to show off. Tests to add: the exact output above; a header longer than its column gets clipped; output with a lid is unchanged when reused; and a guard confirming tabulate_formats and the signature test are untouched.

Minimal inline change.

[Tests not run](variants/1/test.log) · [Patch](variants/1/patch.diff) · 0 bytes

### 2. Add diffulate(): show two tables' differences as one tabulate table · Pitch #7

Add a new standalone helper, diffulate(old, new, headers=...), in the tabulate package next to tabulate(). It pairs rows from two tables by their first column, marks each row with a prefix column (~ changed, + added, - removed, blank unchanged), and writes changed cells as old→new. It then renders the result by calling tabulate() with a TableFormat it builds itself, so the frozen 20-parameter tabulate() signature, the _table_formats registry, tabulate_formats and every existing format's output stay byte-for-byte the same. It needs no new dependencies and works on Python 3.10+. Example: print(diffulate([["bob",3]], [["bob",5],["amy",1]], headers=["who","n"])) should print a header row 'who  n', a dashed rule, then '~ bob  3→5' and '+ amy  1'. The tests should cover added, removed, changed and unchanged rows, check that number columns holding → strings still line up, and confirm that test_api's signature check and the current test_output expectations pass without edits.

Minimal inline change.

[Tests not run](variants/2/test.log) · [Patch](variants/2/patch.diff) · 0 bytes
