# trip

Trimmed from a real `codex exec` run with the [AGENTS.md block](../../agents-md/AGENTS.md)
and skills installed via `./install.sh --target .claude/skills`. The project contained the original [todo.py](todo.py). The runner was absent.

## Prompt

trip: ideas for a feature for a tiny todo CLI. Use parallel subagents with fresh context for the explorers. Keep it local and dependency-free.

## Codex

### Keepers

**1. Finish by fragment** · Constraint removal\
Novelty **3/5** · Usefulness **5/5**

```sh
todo done --match "return books"
```

Complete a task using words you remember. Only act on a single matching open task. Otherwise, show candidates and leave the file untouched.

This wins because it adds completion while eliminating the need to look up task numbers.

- **Feasibility:** High. Tasks are already plain text, numbered when displayed (`todo.py:7–13`). Completion tracking would be new.
- **Failure checks:** Try duplicate matches, an empty fragment and an already completed task. Verify that none changes the file.

**2. Undo the last addition** · Inversion\
Novelty **2/5** · Usefulness **4/5**

```sh
todo undo
```

Keep one local snapshot and restore it only if the task file still matches the expected post-add state.

- **Feasibility:** Medium. Adding is currently the only write operation (`todo.py:7–9`).
- **Failure checks:** Edit the file externally, invoke undo twice, and interrupt a save. Check that newer work survives each case.

### Wildcard

**3. Shift handoff** · Ego-death persona\
Novelty **5/5** · Usefulness **3/5**

Mara, a night-shift nurse — “When I clock in, tell me what changed since I left.”

```sh
todo handoff
```

Save a local checkpoint and show newly added tasks on the next invocation. Start with additions only.

- **Feasibility:** Medium. Appending supports this narrower version (`todo.py:7–9`). Stable IDs and completion history are absent (`todo.py:10–15`).
- **Failure checks:** Try a first invocation, duplicate task text and an externally reordered file. Watch for misleading changes.
- **Cheap experiment:** Compare scanning 30 tasks with reading the three added since yesterday.

### Graveyard

| Idea | Novelty | Usefulness | Cause of death | Three cheap failure checks |
|---|---:|---:|---|---|
| Library hold shelf · Cross-domain analogy | 3/5 | 3/5 | Deferring tasks requires date metadata and visibility rules beyond the current plain-text format (`todo.py:7–13`). | Invalid date, midnight rollover, hidden task renumbering. |
| Finish and follow up · Recombination | 3/5 | 4/5 | `done --then` needs completion and an atomic combined update. Neither exists yet (`todo.py:7–15`). Revisit after completion ships. | Failed second write, empty follow-up, nonexistent task. |
| One-step time machine · Absurd | 2/5 | 3/5 | Duplicates undo and assumes deletion exists. The CLI supports only adding and listing (`todo.py:7–15`). | Missing snapshot, stale snapshot, failed addition. |

### Integration

**Test the winning bet before building it.**

| | Experiment |
|---|---|
| Input | Ten tasks, including `Return books` and `Return borrowed tools`. |
| Baseline | List tasks and manually edit `todo.txt` to record completion. |
| Prototype | Complete the unique fragment `books`, then try the ambiguous fragment `Return` against the original list. |
| Kill condition | A wrong task changes, ambiguity modifies the file, or unrelated task text is lost. |

If it survives, make one reversible commit adding fragment matching, a plain-text completion marker and focused tests. Keep the existing `add` and `list` commands. Leave dates, history and dependencies out.

Six independent explorers ran in parallel waves. The repository was inspected read-only. All proposed checks remain unrun, and no files were changed.
