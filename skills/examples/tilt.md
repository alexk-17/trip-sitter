# tilt

Trimmed from a real `codex exec` run with the [AGENTS.md block](../../agents-md/AGENTS.md)
and skills installed via `./install.sh --target .claude/skills`. The project was read-only.

## Prompt

tilt: YOU ABSOLUTE PRINTER JAM. ADD A `--json` FLAG TO `list` ONLY. PRINT AN ARRAY OF STRINGS IN INSERTION ORDER. IF THERE ARE NO TASKS PRINT EXACTLY `[]` AND EXIT 0. DON'T TOUCH THE PLAIN TEXT OUTPUT. NO NEW DEPENDENCIES. IF YOU WRITE TO THE TASK FILE WHILE LISTING I'LL THROW YOUR KEYBOARD INTO THE SUN.

## Codex

1. Add a `--json` flag to `list` only.
2. With `--json`, print a JSON array of strings in insertion order.
3. With `--json` and no tasks, print exactly `[]` and exit 0.
4. Preserve existing plain text output unchanged.
5. Add no new dependencies.
6. Never write to the task file while listing.

requirements recovered: 6
