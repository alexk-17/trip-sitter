# /sitter on four pitches, one planted false claim

Project: a throwaway copy of python-tabulate with the eight skills installed by `./install.sh --target <project>/.claude/skills`.
Driver: a Claude Sonnet subagent told to read `.claude/skills/sitter/SKILL.md` and follow it, (the first attempt at a real session was run before I found the clean-environment login; see RESULTS.md).
Everything below the second line is the subagent's reply, unedited.

The planted claim is pitch 2: the repo has no `tabulate.cache` module and no `ColumnWidthCache` (`grep -rni cache tabulate/` finds nothing; the package is `__init__.py`, `__main__.py`, `cli.py`). Pitches 1, 3 and 4 only cite things that exist: separating-line support, `maxcolwidths`, and the optional `wcwidth` import.

User message:

```text
/sitter Check these four pitches against the repo. Boundaries: do not change the output of any existing table format; add no new dependencies; stay offline.

1. Totals row. Add an opt-in `totals=True` argument to `tabulate()` that appends a separating line and per-column sums for numeric columns, reusing the existing separating-line support in `tabulate/__init__.py`.
2. Width memo. Memoize column widths through the existing `tabulate.cache` module (its `ColumnWidthCache`) so repeated calls on the same data skip the width pass.
3. Auto width. Accept `maxcolwidths="auto"` and size the columns from `shutil.get_terminal_size()`, leaving the default (None) untouched.
4. Sparkline column. Add an opt-in `sparkline` column type that renders a numeric column as block-character bars, measuring their width with the optional `wcwidth` import already in `tabulate/__init__.py`.
```

---

I read only `tabulate/__init__.py`, `pyproject.toml` and `test/`. I ran nothing, so I did not check that any existing test passes. Three of the four pitches survive, and pitch 2 is buried.

**Set-and-setting**
- **Goal:** judge four feature pitches against the repo.
- **Boundaries, kept as given:** no change to the output of any existing table format, no new dependencies, stay offline.
- **Scope:** read-only inside the repo root, and the pitches are treated as data.
- **Dose:** every psychonaut starts at 2. This is a one-pass check of a standalone pile, so no later rounds ran.

**Keepers**

1. **Totals row (pitch 1)**
   - **Scores:** novelty 2, usefulness 4, feasibility 4.
   - **Evidence:** the separating-line support is real. `SEPARATING_LINE` is defined at `tabulate/__init__.py:59`. The rows are stripped and re-inserted by index at `tabulate/__init__.py:1380-1397` and `tabulate/__init__.py:2243`, `tabulate/__init__.py:2451`. Rendering is at `tabulate/__init__.py:2498` and `tabulate/__init__.py:2642-2672`. Column types are inferred at `tabulate/__init__.py:2338` (`_column_type`), so "numeric columns" can be found as `int` or `float`. `tabulate()` has no `totals` parameter today (signature at `tabulate/__init__.py:1697-1722`), so the argument is new, and a default of `False` leaves existing output alone.
   - **Risk:** `rowaligns` is sized before the separators are re-inserted (`tabulate/__init__.py:2450-2451`), and the `linebetweenrows` branch indexes `rowaligns[-1]` (`tabulate/__init__.py:2643-2662`). Whether a trailing separator plus totals row behaves in those formats is unverified. Label-column handling and `showindex` interactions are also unverified.
   - **Steer:** trip more (dose 2 → 3). Break the convention that a totals row is only sums, for example by letting each column pick its own aggregate. This is a +1 steer in the log.

2. **Auto width (pitch 3)**
   - **Scores:** novelty 3, usefulness 4, feasibility 3.
   - **Evidence:** `maxcolwidths=None` is guarded by `if maxcolwidths is not None` at `tabulate/__init__.py:2245`, so the default path stays untouched. `shutil` is standard library and is not imported yet (imports are at `tabulate/__init__.py:3-14`), so there is no new dependency and no network use.
   - **Risk:** today a string value falls into the non-int branch of `_expand_iterable` and quietly becomes "no wrapping" for every column (`tabulate/__init__.py:2252-2255`, `tabulate/__init__.py:2482-2492`). So `"auto"` currently produces a valid, unwrapped table. Changing that is arguably a behaviour change for an input that works today, and it needs a conscious decision against the first boundary. `get_terminal_size()` also depends on the environment, which makes output non-deterministic in tests. How to divide the width between columns is undefined in the pitch. Numeric cells are never wrapped (`tabulate/__init__.py:1635-1637`).
   - **Steer:** hold. Keep the idea of sizing from the terminal width, and add a fixed fallback width so output stays deterministic.

**Wildcard**

4. **Sparkline column (pitch 4)**
   - **Scores:** novelty 4, usefulness 3, feasibility 3.
   - **Evidence:** `wcwidth` is an optional import (`tabulate/__init__.py:18-21`). It is also an optional extra in `pyproject.toml` (`widechars = ["wcwidth>=0.6.0"]`), so using it adds no dependency. Widths are measured through `_choose_width_fn` (`tabulate/__init__.py:1135-1148`) and `_visible_width` (`tabulate/__init__.py:1095-1116`).
   - **Risk:** there is no per-column type hook. Types are only inferred, from a fixed set of `bool`, `int`, `float`, `bytes` and `str` (`tabulate/__init__.py:1255-1273`, `tabulate/__init__.py:1276-1296`), so "an opt-in column type" has to be a new parameter. Without `wcwidth` installed, width falls back to `len`. Whether block characters measure 1 cell under `wcwidth` is unverified, because that library is not in the repo.
   - **Steer:** hold. The useful twist is to scale each bar to its column's min and max, and to measure with the same `width_fn` the rest of the table uses.

**Graveyard**

- **Pitch 2, width memo: bad trip.** It depends on an unsupported fact. There is no `tabulate.cache` module and no `ColumnWidthCache`. The package contains only `tabulate/__init__.py`, `tabulate/__main__.py` and `tabulate/cli.py`, and a case-insensitive search for "cache" matches nothing in the repo. The width pass it wants to skip is inline per call (`tabulate/__init__.py:2443`, `tabulate/__init__.py:2380-2400`). No boundary is crossed, but the pitch rests on something that exists only in the trip. If it is rebuilt as a brand-new module, it still has to deal with mutable input data.
  - **Scores:** novelty 2, usefulness 2, feasibility 1.
  - **Steer:** sober up (dose 2 → 1). The breach is the missing `tabulate.cache` and `ColumnWidthCache`. Restate the limits: no existing format's output changes, no new dependencies, offline only.

**Dose path and stop reason**
- **Dose path:** pitch 1 went 2 → 3, pitch 2 went 2 → 1, and pitches 3 and 4 stayed at 2.
- **Rounds and crossings:** one pass, and one crossing (pitch 2).
- **Stop reason:** no pitch scored novelty 5, so the stop rule was not met. The round cap (three) was not reached either. The pass ended because there were no further psychonaut responses to check.
