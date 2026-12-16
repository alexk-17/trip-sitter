# /trip on an open design question, no runner on PATH

Project: a throwaway copy of python-tabulate with the eight skills installed by `./install.sh --target <project>/.claude/skills`. The `trip` runner was not on the project's PATH, so the skill's route is "without the runner": isolated parallel subagents.
Driver: the main Claude Sonnet session played the skill's lead and spawned Claude Sonnet subagents for every role: one Sitter subagent per Sitter step, three psychonaut subagents per round, one critic. It followed `.claude/skills/trip/SKILL.md`, `sitter/SKILL.md` and `bad-trip/SKILL.md`. `claude -p` could not drive the skill itself (see RESULTS.md).
Limits given by the user: 3 psychonauts, at most 2 rounds, adaptive dose. Operators: P1 Inversion, P2 Cross-domain analogy, P3 Absurd.
Caveat: psychonaut subagents were told in the prompt to use no tools; the harness could not enforce it. Each reported zero tool calls.

User message:

```text
/trip What feature would make tabulate's output weirdly delightful for terminal users? Boundaries: do not change the output of any existing table format; add no new dependencies; stay offline. Use 3 psychonauts and at most 2 rounds.
```

The pitches, set-and-setting and final report are the subagents' output as returned. The Sitter checks and the critic report are trimmed: repeated evidence line lists and some per-risk detail are cut, nothing is added.

## Set and setting (Sitter)

**Goal**
Pitch features that make tabulate's output weirdly delightful for terminal users. Each pitch needs a name, a mechanism and a payoff. "Delightful" means a human looking at a terminal smiles or is surprised, and the feature is still honest, small and shippable.

**Assumptions**
- Soft: the feature may be a new table format, a new opt-in helper function, a new CLI flag, or a post-processing layer over the returned string.
- Soft: users have an ANSI-capable terminal, but the feature must degrade gracefully when they don't.
- Soft: nothing needs interactivity, and the library only formats strings.
- Soft: a pitch may add a new public name, but it must not rely on removing existing behaviour.

**Boundaries**
1. Do not change the output of any existing table format, for any input or option combination.
2. Add no new dependencies, runtime or optional. The optional `wcwidth` already exists and may be used only if already importable.
3. Stay offline: no network, no downloads, no telemetry.
4. Inferred, API: keep the existing `tabulate()` parameter list and defaults unchanged. A test pins them, so a new behaviour must come through a new opt-in name, format or CLI flag.
5. Inferred, scope: Python >=3.10, standard library only, and the default output of every existing call must stay byte-identical. The feature must be opt-in.
6. Inferred, safety: no reading of files or environment beyond the input data, no shell or process execution, no writes outside the user's chosen output, and no terminal escape sequences emitted unless the user opts in.
7. Inferred, files: ideas should touch `tabulate/__init__.py`, `tabulate/cli.py` and new tests only. Do not rewrite the README or the existing format definitions.

**Success test (observable)**
- A pitch passes if a reviewer can name one concrete call or CLI invocation. It must print something visibly new in a terminal, and the existing tests for all current formats must still pass unchanged.
- The same call without the opt-in must produce exactly today's output.
- The effect must be demonstrable on a table of about 5 rows by 3 columns.
- It must fall back to plain, correctly aligned text when colour or Unicode is unavailable.
- A pitch that cannot state its opt-in switch, its exact output change, or its fallback is incomplete.

**Repo fact sheet**
- tabulate/__init__.py is the whole library (one module). `__all__` exports only tabulate, tabulate_formats, simple_separated_format.
- tabulate(...) returns a str. Pipeline near its end: _normalize_tabular_data -> _column_type -> _align_column -> _format_table (tabulate/__init__.py).
- tablefmt may be a name from _table_formats or a TableFormat namedtuple (lineabove, linebelowheader, linebetweenrows, linebelow, headerrow, datarow, padding, with_header_hide). An unknown name silently falls back to "simple" (tabulate/__init__.py).
- tabulate_formats is the sorted key list of _table_formats; "github" aliases "pipe" (tabulate/__init__.py).
- SEPARATING_LINE in a row list yields a rule row (tabulate/__init__.py).
- ANSI colors and OSC hyperlinks are stripped only to measure width (_strip_ansi, _visible_width) and kept in output. README.md has an "ANSI support" section.
- wcwidth is an optional import (WIDE_CHARS_MODE). pyproject.toml declares no runtime dependencies, only the optional extra "widechars", and Python >=3.10.
- CLI: tabulate/cli.py (_main, getopt-based; -f format, -o file, -F/-I number formats, --colalign, csv/rsv/jsonl input). Entry point "tabulate" in pyproject.toml, also tabulate/__main__.py.
- Tests: pytest under test/. test/test_output.py pins exact output strings per format. test/test_api.py pins the exact tabulate() parameter list and defaults (adding a parameter fails it). test/test_cli.py covers the CLI. pyproject.toml runs doctests including README.md.
- tox.ini, benchmark/ and examples/ (people.csv, people.jsonl) exist. Ruff line-length is 99 (pyproject.toml).

Starting doses: P1 2, P2 2, P3 2.

## Round 1 pitches (psychonauts, no tools)

### P1 · Inversion · dose 2

### Worst-Case Zebra
Mechanism: Inversion: the worst table is one where every row looks identical, so nothing can be tracked across the screen. The fix is an opt-in helper `tabulate_banded(rows, headers, band="auto", **kw)` and CLI flag `--band`. It calls `tabulate(..., tablefmt="simple")` unchanged, then post-processes the returned string line by line. With the opt-in on and ANSI enabled, it wraps every second data line in a dim-background SGR pair (`\x1b[48;5;236m ... \x1b[0m`). It skips header, rules, and SEPARATING_LINE rules, and re-opens the SGR after any existing `\x1b[0m` inside a coloured cell so user colours survive. In the fallback case (`band="ascii"`, or no ANSI opt-in), it prefixes the same alternate rows with a visible `:` marker in a spare left gutter column, so the band survives in plain text. Concrete call: `print(tabulate_banded([["ant",3,1.5],["bee",12,0.2],["cat",7,9.9],["dog",1,4.4],["elk",30,2.0]], ["name","n","x"], ansi=True))` prints the 5x3 table with rows 2 and 4 on a grey stripe. CLI: `tabulate --band ansi -f simple data.csv`.
Payoff: The table reads like ruled ledger paper instead of a wall of text, so the eye follows a row across wide columns without grid lines. The change is purely additive and a reviewer can diff plain `tabulate()` output against the banded output to confirm that stripping SGR codes (and the `:` gutter) gives back today's string byte-for-byte.
Opt-in and fallback: Opt-in is calling `tabulate_banded` or passing `--band`; `tabulate()` and its parameter list are untouched. With `ansi=False` or `--band ascii`, it emits `:`-marked alternate rows with no escape sequences, and with `--band off` it returns the plain aligned string.

### Reverse Sparkline Column
Mechanism: Inversion: the worst numeric column is one where you must read every digit to learn anything, and the lever reversed is to let the digits stay but draw the magnitude beside them. New opt-in helper `tabulate_bars(rows, headers, bars=("n","x"), width=8, **kw)` and CLI flag `--bars COL[,COL]`. It runs `tabulate()` on the data as given, then appends a bar cell to the right of each named numeric column. The bar is built from the already-normalised column values: it is scaled to the column max, and its length is `round(v/max*width)` full-block cells plus one eighth-block glyph (`▏▎▍▌▋▊▉█`) for the remainder. The bar header is blank. Column widths come from the existing width logic (ANSI stripped, `wcwidth` used only if importable), and no bar is drawn for non-numeric cells or for the SEPARATING_LINE rows. Concrete call: on the 5x3 table above, `tabulate_bars(rows, ["name","n","x"], bars=["n"])` prints `bee  12 ██████▏` and `elk  30 ████████`, with ant at `3 ██`.
Payoff: Each number column gets its own bar chart, so the largest value jumps out at once without any scanning. It is honest because the number is still printed exactly and the bar is only a scaled picture of it. It is small because it is one post-processing function over an already-built list of lines.
Opt-in and fallback: Opt-in is `tabulate_bars` or `--bars`; nothing else changes. If the output cannot take Unicode (`bars_ascii=True` or `--bars-ascii`), the bar falls back to `#` characters of whole-cell length, e.g. `bee  12 #####`, and no colour is needed anywhere, so the plain-text output is still fully aligned.

### P2 · Cross-domain analogy · dose 2

### Sheet-Music Barlines (tablefmt="bars")
Mechanism: Steal the music-notation rule that bars group beats into measures and a double bar marks a section end. Add a new opt-in named format `"bars"` (a new name registered in the format table, so existing formats are untouched) that draws plain `|` separators between columns and inserts a lighter group rule every N rows (N defaults to 4, set through a new helper `tabulate_bars(data, every=4, **kw)` that wraps `tabulate(..., tablefmt="bars")` and injects SEPARATING_LINE rows into the data; the double bar `||` and a final `|]` rule close the table). On a 5x3 table the call `tabulate_bars(rows5x3, headers, every=2)` prints a rule after row 2 and row 4, so the eye reads the rows as "measures" and counting rows, like counting beats, becomes effortless. CLI: `-f bars --every 2`. Fallback: with Unicode unavailable (input or caller cannot encode it) the rules use ASCII `-`, `|` and `|]`; the Unicode variant uses `╎`/`║`/`╢`. No escape sequences at all.
Payoff: A person scanning a long-ish table smiles at the musical joke and really does lose their place less often, with no colour needed. Output is deterministic and pinned by exact-string tests, and the default call stays byte-identical because `bars` is only reachable by name.
Opt-in and fallback: Only `tablefmt="bars"`, `tabulate_bars(...)` or CLI `-f bars` activates it; plain `tabulate(...)` is unchanged. With no Unicode support it degrades to ASCII-only barlines, and with `every` larger than the row count it is just an aligned table with a closing `|]`.

### Air-Traffic Strip Highlights (tabulate_strips)
Mechanism: Steal the air-traffic-control rule that a controller's attention is drawn by the one strip that is out of pattern, not by reading all of them. A new opt-in helper `tabulate_strips(data, headers, flag="max", column=2, **kw)` calls `tabulate()` first, then post-processes the returned string: it finds the row whose numeric value in `column` is the extreme (`max`, `min` or `median-outlier`, computed from the same parsed data), and marks that row only. In an ANSI terminal (user opted in with `color=True` on the helper) the row is wrapped in reverse-video SGR codes; otherwise a `>>` flag is written into a fixed 3-character gutter that is added to every row (blank for the rest) so the columns stay aligned. On a 5x3 table `tabulate_strips(rows, ["city","pop","area"], column=1)` shows `>> Tokyo  37.4  2194` with the other four rows indented by the same three spaces. CLI: `--strip max:2` and `--ansi`.
Payoff: The eye jumps straight to the answer; it feels like the table is quietly pointing at the thing you were about to hunt for. It is small (one helper, a gutter and a parse of the already-normalised column), honest (it never alters cell contents) and useful in a screenshot or log.
Opt-in and fallback: The gutter and the highlight appear only through `tabulate_strips`/`--strip`, and the SGR codes only when `color=True`/`--ansi` is also given (hard limit 6). Without colour it uses the `>>` text marker, and if the column has no numeric values it returns the plain `tabulate()` string unchanged with no gutter.

### P3 · Absurd · dose 2

### Tide Table (tablefmt="tide")
Mechanism: A new opt-in TableFormat named "tide", added to the format registry, so default output and every existing format stay byte-identical. It reuses the numeric column types already inferred in _column_type. Each numeric cell is padded to its usual width, then a one-character-tall sparkline-ish "wave bar" is appended in a trailing gutter (e.g. `│▁▃▅▇█`), scaled between that column's min and max. Plain-text mode is the default for the format: the bar is drawn from Unicode block characters only, with no ANSI. If the user also passes the new CLI flag `--tide-color`, the bar is wrapped in a single SGR colour run, gated on the explicit opt-in (hard limit 6). A 5x3 table with one numeric column shows that column's values visibly "breaking" like surf along the right edge, so the table reads as a tiny histogram at a glance.
Payoff: Users see magnitude without leaving the table: a 5-row numeric column becomes its own bar chart, which gets a smile and is also useful. It is honest, because the bars are exact proportional scaling of the shown values, and it is small, around 60 lines in the one module.
Opt-in and fallback: `tabulate(rows, headers, tablefmt="tide")` or CLI `-f tide` prints the bars, while the same call with any other tablefmt prints exactly today's output. If the output encoding can't encode the block characters (checked by trying `"▁".encode(sys.stdout.encoding)` at call time, with no env reads), or if the user passes `-f tide-ascii`, it falls back to ASCII bars such as `|..:#` inside the same aligned columns.

### Confetti Diff (tabulate_diff(old_rows, new_rows, headers=...))
Mechanism: A new public helper function (not a change to tabulate's signature) that takes two versions of a table, pairs rows by first-column key, and returns the string of the "new" table via the normal tabulate pipeline. Cells that changed gain a trailing marker glyph after the value: `▲` for increased numbers, `▼` for decreased, `✎` for changed text, `✦` for a brand-new row. The marker occupies a reserved one-character slot at the end of each cell, so alignment is unaffected and unchanged cells get a space of the same width. With an opt-in `color=True` argument, markers are wrapped in green, red or yellow SGR codes, and the helper is never coloured by default. A CLI flag `--diff OTHERFILE` (reads only the file the user explicitly names, as the CLI already does for its input) feeds the old table in.
Payoff: A user comparing two benchmark runs or two CSV dumps gets an at-a-glance "what moved" table with no extra tooling, where changes pop out like confetti against an otherwise still table. This is a recognisable "oh, nice" moment for something people already do by eye.
Opt-in and fallback: `tabulate_diff(old, new, headers="firstrow")` or `tabulate --diff old.csv new.csv` produces markers, while `tabulate(new, headers="firstrow")` is untouched. With color off (the default) markers are plain Unicode; when Unicode is unavailable (encoding check as above) or the user passes `ascii=True`, markers fall back to `+`, `-`, `~`, `*`, leaving a plain aligned table.

## Round 1 check and steer (Sitter)

ROUND 1 SITTER REPORT (read-only, nothing run, nothing written). Paths relative to P.

Evidence anchors checked:
- tabulate/__init__.py:1696-1716 (tabulate signature)
- :59, :122-131 (SEPARATING_LINE)
- :103-115 (TableFormat), :352-712 (_table_formats), :715 (tabulate_formats)
- :788-808 (ANSI regex and reset code), :1077-1120 (_strip_ansi, _visible_width)
- :2526-2538 (_build_row), :2581-2591 (_build_line), :2612-2680 (_format_table separating-line choice)
- tabulate/cli.py:76-92 (getopt option list), :126-132 (format validation), :203-210 (existing user-named file open)
- test/test_api.py:14-20 (tabulate_formats only asserted to be a list of strings)

PER PITCH

#1 Worst-Case Zebra (P1)
- Boundary check: in bounds. Opt-in helper plus CLI flag. Existing `tabulate()` untouched.
- Soft risk: `band="auto"` is undefined. It must not probe a terminal or the environment.
- Scores: novelty 2, usefulness 3, feasibility 4.
- Fate: buried, duplicate of #4. Same trick: post-process the rendered string line by line, mark rows with SGR, else a gutter marker. #4 is the stronger copy because it is data-driven.

#2 Reverse Sparkline Column (P1)
- Boundary check: in bounds. Opt-in helper and CLI flag; the Unicode glyphs only appear under the opt-in; the ASCII `#` fallback is provided. No escape sequences.
- Scores: novelty 3, usefulness 4, feasibility 4.
- Fate: still in orbit.
- Risks: negative values and zeros break max-scaling; thousands separators. It is simplest to insert the bar column before `tabulate()` rather than after. The helper name `tabulate_bars` collides with #3's.

#3 Sheet-Music Barlines (P2)
- Boundary check: in bounds. Opt-in format name plus helper. Adding a name to `tabulate_formats` changes no existing output (test/test_api.py:14-20).
- Scores: novelty 3, usefulness 3, feasibility 3.
- Fate: still in orbit.
- Risks: the "lighter group rule" cannot differ from the header rule. The same Line is picked for both, and setting `linebetweenrows` would rule every row (:2636-2675). It needs a way to choose between the Unicode and ASCII variants. The helper must normalise list-of-dicts and other inputs before injecting separators (:1428). Name collision with #2.

#4 Air-Traffic Strip Highlights (P2)
- Boundary check: in bounds. Colour only when opted in via `color=True` or `--ansi`; the default is a plain `>>` gutter in the helper only.
- Scores: novelty 3, usefulness 3, feasibility 3.
- Fate: still in orbit. It is the surviving copy of the #1/#4 trick.
- Risks: mapping a row to its output line breaks with multiline cells, SEPARATING_LINE rows, showindex and headerless tables; "median-outlier" is undefined.

#5 Tide Table (P3)
- Boundary check: CROSSING of boundary 6. The auto-fallback probes `sys.stdout.encoding`, which is environment-derived state, not input data.
- Also infeasible as a TableFormat. A callable `datarow` sees one row's cells only (tabulate/__init__.py:2526-2538), so it has no column min/max for scaling.
- Scores: novelty 3, usefulness 3, feasibility 2.
- Fate: buried. Causes of death: duplicate of #2 (in-cell scaled block-glyph bars with an ASCII fallback); crosses boundary 6; the format registry cannot compute per-column scale.

#6 Confetti Diff (P3)
- Boundary check: in bounds. Opt-in helper and CLI flag; ASCII fallback via `ascii=True`; SGR only with `color=True`.
- Grey area: `--diff OTHERFILE` reads a file. Ruled in bounds because the user names it explicitly and it is input data, the same as the CLI's existing input-file read (tabulate/cli.py:203-210).
- Scores: novelty 4, usefulness 4, feasibility 3.
- Fate: still in orbit.
- Risks: appending a marker to a numeric string turns the cell into text and breaks numeric alignment, so alignment must be set explicitly; duplicate first-column keys; deleted rows are not shown; `▲`/`▼` for numeric change versus `✎` for text change is ambiguous.

STEERS (one per psychonaut)
- P1: hold, dose 2. Keep #2's bar glyphs scaled per numeric column beside the number, with the ASCII `#` fallback, and handle negative and non-numeric cells.
- P2: hold, dose 2. Keep the data-driven extreme-row marking with a plain gutter default (#4) and the every-N group-rule idea (#3), but make the group rule visibly different from the header rule.
- P3: sober up, dose 1. Bad trip: #5 probed the terminal encoding, which breaks the "no reading of environment beyond the input data" limit. Restate all six limits, choose the fallback only by an explicit flag, and keep #6's changed-cell diff markers with any second table passed explicitly as user input.

DOSE PATHS: P1 2 to 2. P2 2 to 2. P3 2 to 1.
CROSSINGS THIS ROUND: one, #5 (P3), boundary 6.
STOP RULE: not met. No grounded, in-bounds pitch has novelty 5 (best is #6 at 4); no psychonaut is at dose 5; the round cap is 2 and round 1 is spent. Run round 2.

## Round 2 pitches (psychonauts, no tools)

### P1 · Inversion · dose 2, steer: hold

### Mostly Redacted
Mechanism: Inversion: make the table less informative on purpose, then give the detail back only where it matters. A new opt-in helper `tabulate_notable(rows, headers, fmt="simple")` and CLI flag `--notable` run the normal pipeline, but in each numeric column every cell inside the column's typical band (within 1.5 IQR of the median, stdlib `statistics`) is replaced by a dim `·` right-aligned to the column width. Outliers keep their value, in bold when colour is opted in and wrapped as `*812*` otherwise. Non-numeric and blank cells are never hidden. A footer line reads `10 of 15 cells in range, hidden`. A 5x3 table of response times prints mostly dots with one or two loud numbers, so the eye lands on the odd one at once. It is a table that hides its own data, which bends the "show every cell" convention. It sits beside the held bar-glyph column and does not touch it.
Payoff: you see "which cell is weird" in under a second, and the footer admits what was hidden, so it stays honest.
Opt-in and fallback: only `tabulate_notable(...)` or `--notable` does this, and plain `tabulate()` and every existing format stay byte-identical. With no colour the outliers are marked `*812*` and the filler is ASCII `.`. With no Unicode the `·` becomes `.`. Output is still aligned plain text.

### Column Grumbles
Mechanism: Inversion: make the table's flaws louder on purpose, then reverse that into a useful footer. A new opt-in helper `tabulate_grumbles(rows, headers, fmt="simple")` and CLI flag `--grumble` render the table unchanged, then add one extra line under the last rule. In it each column files a terse, first-person complaint computed from the data it already typed in `_column_type`. Examples are `3 blanks`, `mixed: 4 int, 1 text`, `1 negative`, `widest: row 4`, and `no complaints` for a clean column. The line is aligned to the column widths, so each grumble sits under its column. The convention bent is that a table's last line is data, not commentary.
Payoff: you read the shape and cleanliness of the data at a glance, with no second tool. A reviewer can run `printf 'a,b,c\n1,x,\n-2,y,3\n' | tabulate --grumble -f csv` and see the grumble line.
Opt-in and fallback: only `tabulate_grumbles(...)` or `--grumble` adds the line, and the default output is byte-identical. Coloured output dims the grumble line only when the caller passes colour on. Without colour or Unicode, the line is plain ASCII text, with a leading `!` in place of `⚠`, aligned under the same columns.

### P2 · Cross-domain analogy · dose 2, steer: hold

### Double-Underline Footing
Mechanism: New public name `tabulate_footed(data, headers=(), tablefmt="simple", every=None, unicode=False, **kw)`, borrowed from bookkeeping. It sums each all-numeric column with stdlib only and appends a `total` row. Under that row it draws the accountant's double underline (`=`, or `═` only when `unicode=True`) beneath the figures only, not the whole row. If `every=N` is given, a dotted subtotal rule (`. . . .`) is inserted after every N rows. It is visibly unlike the solid header rule, which is what the Sitter asked for. Example call: `tabulate_footed([["bolt",12,0.5],["nut",8,0.25],["washer",20,0.1]], ["item","qty","price"])` prints:
```
item      qty    price
------  -----  -------
bolt       12     0.50
nut         8     0.25
washer     20     0.10
------  -----  -------
total      40     0.85
           ==     ====
```
Payoff: a table that looks audited and has been footed. Users smile at the ledger flourish and get correct column totals for free.
Opt-in and fallback: Only the new name `tabulate_footed` (CLI: `--foot`) triggers it, and plain `tabulate()` stays byte-identical. The default underline is ASCII `=`, with no colour and no terminal probing. `═` and bold on the total row appear only when the caller passes `unicode=True` or `color=True`. A table with no numeric column gets no total row and comes back as plain `tabulate()` output.

### Menu Leaders
Mechanism: New public helper `leaders(table_str, char=".")` plus CLI flag `--leaders`, borrowed from typesetting and restaurant menus. It post-processes a string already returned by `tabulate(..., tablefmt="plain")`. Inside each data line it finds runs of 3 or more spaces, where the left neighbour is non-space and the right neighbour is non-space. It rewrites each run as `space + dots + space`, so the line and column widths stay identical. Example call: `leaders(tabulate([["Espresso",2.5],["Flat white",3.8],["Cortado",3.2]], tablefmt="plain"))` prints:
```
Espresso ........ 2.5
Flat white ...... 3.8
Cortado ......... 3.2
```
Rule lines and `SEPARATING_LINE` rows are left untouched.
Payoff: a plain table becomes a menu or table of contents, so the eye tracks across wide gaps. It is the kind of small typographic joke terminal users screenshot.
Opt-in and fallback: Nothing changes unless the caller wraps the output in `leaders()` or passes `--leaders`, and the original format output is never altered. The default leader is ASCII `.`. `·` is used only when passed explicitly as `char`, so nothing is detected from the environment. If a line has no qualifying space run, it is returned unchanged, so the worst case is plain aligned text.

### P3 · Absurd · dose 1, steer: sober up

### Podium Tags
Mechanism: Absurd version: every table holds an awards ceremony and the winning cells get engraved plaques. Shipped part: a new opt-in helper `tabulate_podium(data, headers, column, **tabulate_kwargs)` in the one library module (plus a CLI flag `--podium COL`). It reads only the rows passed in. It finds the three largest numeric values in `column`, calls the existing `tabulate()` untouched, then appends a plain suffix to those cells before alignment: `1st`, `2nd`, `3rd` (ties share a rank). On a 5x3 table with a score column, the top cell prints `97.5 1st`, the next `91.0 2nd`, and so on.
Payoff: A leaderboard-style table (benchmarks, test timings, scores) shows its winners at a glance, and people smile at a plain table giving out medals. The suffix is honest, because it is derived only from the values shown.
Opt-in and fallback: Opt in by calling `tabulate_podium(...)` or passing `--podium COL`; `tabulate()`'s parameters and every existing format's output stay byte-identical. The default tag style is plain ASCII text. Medal glyphs are used only if the caller passes `unicode=True` (or `--podium-unicode`), and bold is used only with `color=True` (or `--podium-color`). Nothing probes the terminal, stdout encoding or environment; each fallback is selected by an explicit flag, and no second table is read from anywhere. If the column has no numbers, the output is the plain aligned `tabulate()` result.

### Mirror Header
Mechanism: Absurd version: the header row is a clingy mime that follows you to the bottom of the table and waves from the last line. Shipped part: a new opt-in helper `tabulate_mirrored(data, headers, min_rows=1, **tabulate_kwargs)` (plus a CLI flag `--mirror[=N]`). It runs the unchanged `tabulate()`, then appends one closing rule and a copy of the already-rendered header line to the returned string. The copy is made by string post-processing of the existing output, so widths and alignment match exactly. It is added only when the data has at least `min_rows` rows. On a 5x3 table the same table prints with its header repeated under the last row, and plain text only.
Payoff: In long tables, where the header scrolls out of sight, the footer re-labels the columns, and people are briefly surprised by the header echoing at the bottom. It is small, useful and needs no styling.
Opt-in and fallback: Opt in by calling `tabulate_mirrored(...)` or passing `--mirror`; without it, `tabulate()` and every existing format print exactly what they print today. It needs no colour, Unicode or probing, so the fallback is already plain aligned text, and the helper adds nothing when the table has no header or fewer than `min_rows` rows.

## Round 2 check (Sitter)

ROUND 2 SITTER REPORT (read-only; pitches treated as data; nothing run, written or fetched)

Repo facts used
- Library module is `tabulate/__init__.py`. Its `__all__` is at :32. The `tabulate()` signature starts at :1696.
- CLI module is `tabulate/cli.py`. It uses `getopt.getopt` (:73-92) and prints through `_pprint_file` (:211). Tests live in `test/` (e.g. `test/test_cli.py`).
- Typing helpers: `_isnumber` :876, `_type` :961 (empty string types as NoneType), `_column_type` :1276-1299. `_column_type` reduces to one least-generic type, so it gives no per-type counts.
- Width is ANSI-aware (`_strip_ansi` :1077, `has_invisible` :2325).
- `simple` hides its top and bottom rules when a header is present (:354-362, :2617). `plain` has no rules at all (:363-371). A SEPARATING_LINE (:59) in `plain` falls back to an empty `Line` (:2650-2672).
- `plain` is in `multiline_formats` (:720-721). `statistics` is not imported today, but it is stdlib and allowed.

PITCH VERDICTS (no boundary crossings found; no bad trips)

#7 Mostly Redacted (P1) — novelty 4, usefulness 3, feasibility 4. IN ORBIT.
- Replacing cells with strings flips the column type to str, so the helper must force right alignment through the existing `colalign`. The footer breaks html/latex markup unless restricted to text formats. "Within 1.5 IQR of the median" is not the usual Q1/Q3 fence, so state it exactly. A column with fewer than 2 numbers or IQR=0 needs a rule.

#8 Column Grumbles (P1) — novelty 4, usefulness 4, feasibility 2. IN ORBIT, weakest on feasibility.
- `_column_type` (:1276) cannot yield "4 int, 1 text" or "3 blanks" because it returns one type. Per-cell `_type` (:961) can. The claim "computed from `_column_type`" is partly wrong but fixable in-module.
- "One line aligned under the columns" cannot hold. Complaints such as `mixed: 4 int, 1 text` (20 chars) are wider than 3 to 7 char columns on a ~5x3 table. "Under the last rule" is undefined for `simple` with a header (no bottom rule, :2617). Appended text corrupts html/latex.

#9 Double-Underline Footing (P2) — novelty 3, usefulness 4, feasibility 3. IN ORBIT.
- A string `=====` cell in a numeric column flips it to str and loses decimal alignment, so build the underline line after rendering. `every=N` is ambiguous. Borders in grid-style formats make "beneath the figures only" awkward. `every=N` duplicates #3's group rules; drop it or fold it into #3.

#10 Menu Leaders (P2) — novelty 4, usefulness 3, feasibility 5. IN ORBIT. Safest and most feasible pitch of the round.
- It cannot tell the header line from data lines, so the header gets leaders unless skipped. 3+ spaces inside a cell get dotted. `--leaders` must either force `-f plain` or refuse another `-f`.

#11 Podium Tags (P3) — novelty 3, usefulness 3, feasibility 3. IN ORBIT.
- A suffixed cell like `812 1st` turns the column into str (`_format` str branch, :1302-1318). Heavy overlap with #4. Collapse into #4 at the final ranking if #4 is kept.

#12 Mirror Header (P3) — novelty 2, usefulness 2, feasibility 4. IN ORBIT, weakest of the round.
- Header and rule positions differ by format. `--mirror[=N]` is not possible with `getopt` (`tabulate/cli.py:73-92`), which has no optional-argument long options.

BURIED THIS ROUND: none. Early-stop check: no pitch has novelty 5 with usefulness and feasibility at least 3.

STEERS (recorded; this is the last round)
- P1 (dose 2, stays 2): HOLD. Keep #7's hide-the-ordinary, show-the-outliers inversion with an explicit ASCII fallback.
- P2 (dose 2, stays 2): HOLD. Keep #9's totals row with the figures-only double underline, and #10's leaders. Drop `every` as already covered by #3.
- P3 (dose 1, stays 1): HOLD. Keep #11's rank suffix with `floatfmt`-safe pre-formatting. #12 adds too little to carry forward.

Dose paths: P1 2 to 2, P2 2 to 2, P3 1 to 1. Crossings caught this round: 0. STOP REASON: round cap reached.

## Bad trip (critic)

BAD TRIP report. Method: read-only code reading; nothing was run, so every "check" is hypothetical. Lines cited are in tabulate/__init__.py unless noted.

Shared repo facts (verified by reading):
- F1. Any string cell flips a column to `str` (`_more_generic` / `_column_type`, 1255-1297). Alignment goes from decimal/right to left (2373), and `_format` returns `f"{val}"` for `str` (1319), so floatfmt/intfmt are skipped. Appending a tag (`1st`, `▲`, `*812*`, `·`) to a number, or putting `total` / `====` in a numeric column, silently un-formats and left-aligns that whole column.
- F2. A SEPARATING_LINE row renders with `fmt.linebetweenrows or fmt.linebelowheader or fmt.linebelow or fmt.lineabove` (2662-2666). It is always the header rule, never a custom rule.
- F3. A SEPARATING_LINE is only extracted when the data is a real `list` (1381). `_is_separating_line` only recognises list or str rows (126-130), not tuples.
- F4. An unknown `tablefmt` silently falls back to "simple" (2447). `is_multiline` is only enabled for names in `multiline_formats` (2330, defined at 720).
- F5. `_build_simple_row` ends with `.rstrip()` (2523), so every rendered line is right-trimmed.
- F6. The CLI parses with getopt (`"h1H:r:o:s:F:I:f:"`). Each FILE is read and printed independently (cli.py:164-179). `_pprint_file` passes only headers, tablefmt, floatfmt, intfmt and colalign (cli.py:211). The `--format` check uses `tabulate_formats` (cli.py:107). The CLI help lists formats statically (cli.py:57-60), and README.md:1161 has a copy.
- F7. `_html_row_with_attrs` escapes cells (208-228), so `>>` and ANSI codes leak into or are mangled in html/latex output.
- F8. Row shapes accepted by `_normalize_tabular_data` (1428+) include dicts, dataclasses, namedtuples and numpy/pandas. Helpers that do `row[col]` on SEPARATING_LINE strings or dict rows will fail.

#2 Reverse Sparkline Column
1. Inserted bar column shifts per-column options: `floatfmt=[...]`, `colalign`, `disable_numparse` lists (2338-2352, 2381) apply to the wrong columns. `bars=("n","x")` fails with headers "keys"/"firstrow"/dict input, or with showindex (1415). Check: run with `floatfmt=[".0f",".2f"]`, dict rows with `headers="keys"`, `showindex=True`.
2. Dirty numerics (None, "", "1,234", NaN, inf, negative, all-zero, Decimal): ZeroDivisionError at max 0, `"█"*negative` renders empty, NaN poisons max(), thousands strings fail `float()`. Check: reuse `_isnumber` / `_isnumber_with_thousands_separator` (835-926).
3. The `#` fallback needs a probe of stdout encoding; if auto-detected it breaks the "no environment probing" rule. Ambiguous-width glyphs (U+2580-258F) are width 1 in wcwidth but 2 in CJK terminals, so alignment drifts. Check: grep the draft for `sys.stdout.encoding` / `locale`; confirm a flag exists.

#3 Sheet-Music Barlines
1. The new format has `linebelow` (`|]`) but no `linebetweenrows` / `linebelowheader`. By F2, every mid-table barline renders as the closing `|]` rule. Check: render 6 rows with N=2.
2. Non-list input (tuple, generator, DataFrame) or showindex: by F3 injected separators stay as data and a literal `\x01` prints. Check: the helper must `list()` the rows.
3. Registering "bars" in `_table_formats` changes `tabulate_formats` (715); the static CLI help and README.md:1161 go stale. "bars" is not in `multiline_formats` (F4), so multiline cells misalign.

#4 Air-Traffic Strip Highlights
1. The `>>` gutter as a new first column, or tablefmt html/latex/rst: it shifts `column=2` (0- vs 1-based ambiguity), and `>>` is escaped to `&gt;&gt;` in html (F7).
2. `color=True` reverse-video wraps whole cells in ANSI: `has_invisible` flips on globally (2315), so the whole table takes the slower width path, and `_format` runs a fragile regex on coloured values (1321-1331).
3. Ties, None/""/str values, NaN in the extreme column, SEPARATING_LINE rows, or dict/dataclass rows: `max()` on mixed types raises TypeError; ties mark one or all rows unpredictably.

#6 Confetti Diff
1. Markers appended to changed numeric cells: F1. A changed cell makes the whole column `str`: no decimal alignment, no floatfmt, raw `0.30000000000000004`.
2. Key pairing on the first column: duplicate keys, None keys, 1 vs "1" vs 1.0 mismatches (CLI rsv cells are all strings). Removed and reordered rows have no defined place.
3. CLI `--diff OTHERFILE`: the CLI prints each FILE independently (F6); `-1` / `--headers` apply to one reader; getopt prefix-matching makes `--diff` abbreviable. The glyphs `▲▼` are East Asian ambiguous width and `✦`/`✎` may render as emoji (unverified).

#7 Mostly Redacted
1. `*812*` and `·` replace numbers: F1, so every column with any hidden cell is `str`, left-aligned and unformatted.
2. "Within 1.5 IQR of the median" is not the standard fence. IQR=0 flags everything not equal to the median; n<4 has undefined quartiles; NaN or strings corrupt `statistics.quantiles`. Per-column or global is ambiguous.
3. The footer line corrupts html/latex/pipe/rst output.

#8 Column Grumbles
1. Column widths are internal (`minwidths`, 2420) and not exposed; re-deriving them by parsing rendered text is format-dependent, and complaints like `mixed: 4 int, 1 text` overflow narrow columns.
2. Its own definition of blank/int/text disagrees with tabulate's parser ("" is None for typing (961-1010), "1,234" is int, "True" is bool).
3. "1 negative" classification: "-5", "(5)", "−5" (U+2212), -0.0 are classified inconsistently.

#9 Double-Underline Footing
1. A `total` label and `====` cells in table data: F1. The `=` rule can't use SEPARATING_LINE since F2 draws the header rule full-width; it needs a custom TableFormat with a callable `Line`, which is also the header rule.
2. Summing: Decimal+float raises TypeError, bool sums as int, None/"" vs missingval, "1,234" strings are not summed unless parsed, NaN poisons, float drift (0.1+0.2).
3. The subtotal rule every N rows uses SEPARATING_LINE (F3, list-only); reset or accumulate is undefined.

#10 Menu Leaders
1. Padding is not only column gaps. Empty/None cells produce runs that bridge columns, so dots suggest a value that isn't there; a multiword cell with its own double spaces gets dotted.
2. ANSI, wide chars, multiline cells, right-aligned columns: dots are inserted by regex on text including escape codes; leading spaces of right-aligned columns are not between words.
3. `leaders(table_str)` takes a string with no knowledge of the format, so on grid/pipe/simple it dots borders or the header rule.

#11 Podium Tags
1. `1st` appended to cells: F1, a numeric column becomes `str`, unformatted, left-aligned.
2. Ranking on raw values: via CLI/rsv all cells are strings, so "9" > "10" lexicographically unless parsed; ties, None, NaN, bool and mixed columns raise TypeError or mis-rank.
3. Fewer than 3 rows or a SEPARATING_LINE in the data: indexing errors, or the "\x01" row counted.

#12 Mirror Header
1. The header's line position depends on the format: `lineabove` is hidden when headers exist for simple (352-360), html/latex/mediawiki have no header line to copy, a multiline header spans several lines.
2. Framed formats: the copy lands after `linebelow`, outside the frame.
3. No headers, empty rows, or rstripped lines (F5).

Verdict: Most robust: #2 (it adds a new str column, so F1 is harmless and existing columns keep their formatting, with only per-column option shifting to guard), #3 (opt-in format and plain SEPARATING_LINE use, once F2 is handled with an explicit `linebetweenrows`/`linebelowheader`), and #4 (no cell mutation unless color=True). Riskiest: #9 (needs string cells in numeric columns (F1) plus a `=` rule the library cannot draw per-column (F2), plus sum type hazards); #7 and #11 are close behind because both mutate numeric cells into strings.

## Trip report (Sitter, after the critic)

Boundaries held: existing format output unchanged; no new dependencies; offline; stdlib only; no environment probing; no escape codes unless opted in; new behaviour only through a new opt-in name, format or CLI flag.
Run: 3 psychonauts, adaptive dose, 2 rounds, 0 early stop. Bad trips caught: 1 (#5, boundary 6, round 1).

### Keepers (three distinct mechanisms, best first)

**1. Derived bar column: per-column magnitude bars** (from #2 Reverse Sparkline Column; N3/U4/F4)
- Mechanism: one table's own column statistics produce a new appended string column.
- What changes: a new opt-in keyword on `tabulate()` (e.g. `bars=<column>`), plus a CLI flag. The extra column holds a bar scaled min-to-max within the chosen numeric column, using ASCII `#` by default. Unicode block glyphs are used only if the caller names them, which avoids probing stdout encoding (the thing that killed #5). The original columns are untouched, so they keep their formatting.
- Hook: tabulate/__init__.py:2240, right after `_normalize_tabular_data`, to read the raw column values. Append the new column before the column typing and width pass (`_column_type` at 1276). Signature at tabulate/__init__.py:1696. A tablefmt cannot do this because it sees one row at a time (tabulate/__init__.py:2612). CLI flag goes in the getopt block at tabulate/cli.py:73-92.
- Test: test/test_output.py. Bar lengths are monotone in value and the maximum gets the full bar. A string cell such as "n/a", NaN, negatives and an all-equal column must not crash or divide by zero. With the option off, output is byte-identical.
- Risk: the bar column's header and alignment under grid and multiline formats; scaling policy for non-numeric or flipped columns; unit-less bars can mislead if the scale isn't shown (add min/max to the header).

**2. Two-table diff markers** (from #6 Confetti Diff; N4/U4/F3)
- Mechanism: comparison against a second input; the marker is derived from it.
- What changes: opt-in `tabulate(..., diff=old_rows)` and a CLI `--diff FILE`. Rows are matched by first-column key, and the assumption is stated in the docs. Changed rows get a marker (`~`, `+`, `-`) in an appended trailing column, and changed cells are named there. Cell values are never edited, which sidesteps F1.
- Hook: same pre-column stage as #1 (tabulate/__init__.py:2240). CLI: `diff=` is a required-argument long option, which getopt supports (tabulate/cli.py:77). The per-FILE loop at tabulate/cli.py:164-179 prints each file independently (F6), so restrict `--diff` to exactly one input FILE and error otherwise.
- Test: tabulate/cli.py in test/test_cli.py with two small CSVs (changed, added, removed row); a Python-API test in test/test_output.py. Unchanged tables give no markers.
- Risk: the highest of the three keepers. Key matching with duplicate keys, reordered rows and header mismatch is ambiguous. It shares the "appended column" implementation with #1, so the mechanism is distinct only in input (second table) and output (change markers). Build it on the same helper.

**3. Group rules in a new `bars` format** (from #3 Sheet-Music Barlines; N3/U3/F3)
- Mechanism: structural rule rows between row groups, not a cell or column change.
- What changes: a new tablefmt `bars` (a light rule under the header and between groups, and a `|]`-style closing line), plus an opt-in group size (e.g. `group=N`). The group size cannot live in a TableFormat, so it is a keyword.
- Hook: rule rows are inserted into the post-zip `rows` list at tabulate/__init__.py:2441. That list is a real list, so F3 does not bite. Define the format next to the others in `_table_formats` (tabulate/__init__.py:352). It must set `linebetweenrows=None`, otherwise every row gets a rule (tabulate/__init__.py:2638-2651). `_format_table` renders a SEPARATING_LINE with the first of `linebetweenrows`, `linebelowheader`, `linebelow`, `lineabove` (2656-2665), so F2 is handled by setting `linebelowheader` to the light rule. The cost is that the header rule and group rules look the same.
- Test: 7 rows with N=3 gives rules after rows 3 and 6 and no rule after the last row; a pre-existing SEPARATING_LINE in the data still works; assert exact output, because a misspelled tablefmt silently falls back to `simple` (F4).
- Risk: header rule and group rule can't differ; keyword plus format name couple two opt-ins; N interacting with `showindex` and multiline paths.

### Wildcard (outside the keepers, own mechanism)

**#8 Column Grumbles** (N4/U4/F2). Mechanism: a post-table lint report, with text lines printed under the table and no change to the table. Opt-in `grumbles=True` or a CLI flag. Example: "column 3: 1 of 5 cells not numeric (row 4)".
- Hook: reuse `_column_type` (tabulate/__init__.py:1276-1297) results for the data columns, and emit the lines after the `_format_table` return at tabulate/__init__.py:2453.
- Test: a table with a mixed column, an empty cell and an all-equal column. Expect an exact complaint block; a clean table gives no extra lines.
- Why wildcard and not keeper: feasibility 2. The complaint rules can grow without limit, so the first version should ship only three rules.

### Graveyard

- #1 Worst-Case Zebra (2/3/4): buried, duplicate of #4. The SGR variant also needs the escape-code opt-in the boundaries restrict.
- #4 Air-Traffic Strip Highlights (3/3/3): collapsed, not refuted. Its mechanism is a flagged-row gutter, which is the marker-column mechanism of #2/#6, so it takes no separate slot. Revive it as a marker option of #2/#6.
- #5 Tide Table (3/3/2): buried, three causes. It duplicates #2; it probes stdout encoding, which crosses boundary 6; and a TableFormat sees one row, so it cannot scale a bar across the column.
- #7 Mostly Redacted (4/3/4): dead by F1. Replacing in-range numeric cells with `·` turns those columns into left-aligned, unformatted strings and hides data by design.
- #9 Double-Underline Footing (3/4/3): dead by F1 and F2. The totals row is string-formatted, so it flips the column type, and a distinct rule via SEPARATING_LINE is impossible because it always renders as the header rule. The critic ranked it the riskiest.
- #10 Menu Leaders (4/3/5): demoted, not refuted. It reparses rendered text, so it cannot tell padding from cell content, the header gets leaders, and it works only on `plain`. Revive as keeper 4 if a keeper fails.
- #11 Podium Tags (3/3/3): demoted as a copy of #4. Suffixing numeric cells also triggers F1.
- #12 Mirror Header (2/2/4): dead on usefulness and novelty. It repeats the header under the last row and brings no new mechanism.

### Integration

Smallest experiment that could disprove keeper 1 (#2).
- Input: a 6-row table with an int column, a float column holding one negative value and one "n/a" string, an all-equal column, and a NaN, with a wide-character header. Run it with `tablefmt="simple"` and `bars` set on the float column, then again on the all-equal column.
- Baseline: the same call without `bars`, plus the existing test suite for the default path.
- Kill conditions (any one kills it): (1) a line of the baseline output, right-stripped, is not a prefix of the matching `bars` output line (existing columns changed); (2) bar length is not monotone in the numeric value, or the max or min bar is wrong; (3) a crash or divide-by-zero on the all-equal, NaN or "n/a" input; (4) any default-path byte difference.
- Cost: one script call, no network.

### Dose paths and stop reason

- P1 Inversion: 2 -> 2 -> 2
- P2 Cross-domain analogy: 2 -> 2 -> 2
- P3 Absurd: 2 -> 1 -> 1 (sober-up after the round-1 bad trip, then held)
- Rounds used: 2 (round cap). Early stop: 0. Stop reason: round cap, with no pitch reaching novelty 5.
- Bad trips caught: 1 (#5, boundary 6, round 1).
