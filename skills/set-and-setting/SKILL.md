---
name: set-and-setting
description: Give agents a problem to hallucinate about. Use when asked to turn a fuzzy coding idea into a brief with verified repo facts.
---

# Set and setting

Before anyone hallucinates, find out what planet we're on.
Read only the relevant files. Leave them alone.

Write a brief another agent could use cold, one bullet per field.

- **Goal** Who needs what observable change?
- **Facts** Cite a relative file and line for each claim about existing code,
  APIs, dependencies or results. Move anything you can't check to assumptions.
- **Assumptions** Label guesses unverified. Name the one that could sink the idea.
- **Boundaries** Preserve hard constraints, forbidden changes and non-goals verbatim where precise.
- **Success test** Give a concrete input and the outcome a user could observe.

If two requirements collide, keep both and ask the smallest question that separates them.
Stop at the brief. The architecture astronaut can wait outside.
