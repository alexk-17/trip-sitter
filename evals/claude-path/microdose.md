# /microdose on a small feature question

Project: a throwaway copy of python-tabulate with the eight skills installed by `./install.sh --target <project>/.claude/skills`.
Driver: a Claude Sonnet subagent told to read `.claude/skills/microdose/SKILL.md` and follow it, (the first attempt at a real session was run before I found the clean-environment login; see RESULTS.md).
Everything below the line is the subagent's reply, unedited.

User message:

```text
/microdose Small feature question: how should I add an opt-in `totals=True` option to `tabulate()` that appends a row of per-column sums for numeric columns? Plan only, don't edit any files.
```

---

Microdose: four ways to add `totals=True`.

1. **Pre-format row.** Sum the raw cells and append one more row before formatting, so the existing typing, `floatfmt` and alignment pipeline formats it like any other row.
2. **Post-format row.** Sum the typed values after `_format` (`tabulate/__init__.py:2357`) and append already-formatted strings before `_align_column` (`:2395`).
3. **Caller-side wrapper.** Leave `tabulate()` alone and have users append `[*sums]` themselves. This is not a feature, but it is the zero-risk baseline.
4. **Twist ("the screen has one line"):** print the totals as a single footer string under the table instead of a row. Alignment is lost and HTML/LaTeX output can't carry it, so I rejected it.

**Pick: #1.** Sums go through `_format`, so `floatfmt`, `intfmt`, `colalign` and every `tablefmt` work with no per-format code. Option 2 would duplicate the formatting logic. I checked the repo assumptions it depends on:

- **Numeric strings are parsed.** `"8.999"` and `"451.0"` count as numbers, as `_column_type` (`:1276`) shows. So sum with `_column_type(col, numparse=np)` and `np` from `_expand_numparse(disable_numparse, n)` (`:2465`). Then `int()`/`float()` each cell of int and float columns.
- **Only int and float columns get a sum.** `bool` and `str` columns don't, and `None` cells are skipped.
- **Separating lines are safe.** `_remove_separating_lines` (`:2243`) strips them by index and `_reinsert_separating_lines` (`:2451`) puts them back. A row appended after `:2243` stays last. I can also add `len(list_of_lists)` to `separating_lines` to get a rule above the totals row.
- **The index column is the main trap.** `showindex` prepends a numeric column inside `_normalize_tabular_data` (`:1593-1604`), and a plain sum would total the row numbers. Add a `totals=False` kwarg to `_normalize_tabular_data` and build the row there, right after the index prepend. It knows how many index columns were added, so it can leave them blank.

**Plan**
1. Add `totals=False` to the end of the signature at `tabulate/__init__.py:1696`, pass it into `_normalize_tabular_data` at `:2240`, and document it in the docstring.
2. Write a small `_totals_row(rows, numparses, n_index)` helper, with `numparses` from `_expand_numparse`:
   - Numeric column: its sum.
   - Index column: `""`.
   - Other column: `None`, so `missingval` renders it.
   - Label: put `"Total"` in the first non-numeric column only, because a string in a numeric column would flip that column to `str`.
   - Skip the row for empty input.
3. Add tests to `test/test_output.py`, each pinning a reason:
   - Basic ints and floats.
   - Numeric strings summed.
   - `disable_numparse=True` produces no totals.
   - `showindex="always"` doesn't sum the index.
   - A `SEPARATING_LINE` input still ends with the totals row.
   - Empty table.
   - Mixed-type column.
   - Two or three `tablefmt`s (`grid`, `pipe`).
4. Add a short README section near `disable_numparse` (`README.md:703`) and a CHANGELOG line.

**Decisions for you**
- **Label.** Is `"Total"` in the first non-numeric column acceptable, or should the row be unlabelled?
- **Rule above the totals row.** Always, or only when the format has no row separators?
- **Float sums.** `0.1 + 0.2` shows as `0.3` under the default `g` format, but `floatfmt=".17f"` will expose the drift. I'd leave it as plain float addition.

No files were edited.
