# microdose

Trimmed from a real `codex exec` run with the [AGENTS.md block](../../agents-md/AGENTS.md)
and skills installed via `./install.sh --target .claude/skills`. The project started with [todo.py](todo.py).

## Prompt

microdose: Make todo.py list print "Nothing to do." when the file is missing or empty. Preserve numbered output for existing tasks. Test the change.

## Codex

1. Check for an empty task list before numbering tasks.
2. Track whether the listing loop prints anything, then print the message if it didn’t.
3. Format the numbered lines first and use the message when the result is empty.
4. With a temporary no-buffering constraint, try reading one task ahead before printing the rest.

I’ll drop the constraint and start with the first approach. It keeps the numbered output intact if `todo.py` already loads tasks into a list.

I found the local `microdose` skill and will follow it. `todo.py` already reads tasks into a list, so the empty-list check fits.

### CLI checks after the edit

```text
missing 'Nothing to do.\n'
empty 'Nothing to do.\n'
two tasks '1. Buy milk\n2. Call Sam\n'
no final newline '1. Buy milk\n'
```

Updated `todo.py list` to print `Nothing to do.` when `todo.txt` is missing or empty. Existing tasks retain their numbered output.

All four CLI test cases passed, including files without a trailing newline.
