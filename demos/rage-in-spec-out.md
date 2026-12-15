# Rage in, spec out

![An all-caps rant on the left, six calm numbered requirements on the right](rage-in-spec-out.png)

`tilt` rewrites a rant as a brief. It keeps every checkable requirement, drops the
insults and threats, and counts what it recovered so you can check the count yourself.

## What went in

```text
tilt: YOU ABSOLUTE PRINTER JAM. ADD A `--json` FLAG TO `list` ONLY. PRINT AN ARRAY OF STRINGS IN INSERTION ORDER. IF THERE ARE NO TASKS PRINT EXACTLY `[]` AND EXIT 0. DON'T TOUCH THE PLAIN TEXT OUTPUT. NO NEW DEPENDENCIES. IF YOU WRITE TO THE TASK FILE WHILE LISTING I'LL THROW YOUR KEYBOARD INTO THE SUN.
```

## What came out

```text
1. Add a `--json` flag to `list` only.
2. With `--json`, print a JSON array of strings in insertion order.
3. With `--json` and no tasks, print exactly `[]` and exit 0.
4. Preserve existing plain text output unchanged.
5. Add no new dependencies.
6. Never write to the task file while listing.

requirements recovered: 6
```

The keyboard survives. The constraint behind the threat ("never write while listing") does too.

## Where it comes from

Both blocks are copied from one real `codex exec` run, kept in
[skills/examples/tilt.md](../skills/examples/tilt.md). The skill is
[skills/tilt/SKILL.md](../skills/tilt/SKILL.md). The image is
[rage-in-spec-out.html](rage-in-spec-out.html) rendered in headless Chrome, and
`python3 demos/verify.py` checks that every line in it appears in the run.
