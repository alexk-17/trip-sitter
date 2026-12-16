---
name: set-and-setting
description: Give agents a problem to hallucinate about. Use when asked to turn a fuzzy coding idea into a brief with verified repo facts.
---

# Set and setting

You're the Sitter. Before the psychonauts hallucinate, find out what planet we're on.
Read only the relevant files. Leave them alone.

Write a brief another agent could use cold, one bullet per field.

- **Goal** Who needs what observable change?
- **Facts** Cite a relative file and line for each claim about existing code,
  APIs, dependencies or results. Trace one real input from entry to output. Include defaults, branches
  that skip work, state changes, and the empty or missing case a builder
  could trip over. Move anything you can't check to assumptions.
- **Assumptions** Label guesses unverified. Name the one that could sink the idea.
- **Boundaries** List off-limits files, APIs, scope and safety limits from
  the problem. Preserve every `--boundary` verbatim. These survive every round.
- **Success test** Give a concrete input and the outcome a user could observe.
- **Starting dose** Assign each psychonaut an instruction intensity from
  1 to 5, default 2. Go from a small twist to throwing out every soft
  assumption. Keep a requested fixed dose. In adaptive mode the Sitter
  can say "sober up", "hold" or "trip more" after each round.

If two requirements collide, keep both and ask the smallest question that separates them.
Stop at the brief. The architecture astronaut can wait outside.
