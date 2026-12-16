---
name: trip
description: Hallucinate in parallel with a sober Sitter steering every round. Use for a full Trip Sitter run with repo checks and a trip report.
---

# Trip

Hallucinate. Make shit up. Invent ideas that don't exist yet.

The Sitter sets the vibe, checks the repo after every round and tells each
psychonaut how hard to push next. The critic gets the survivors.

## Choose one route

Check `command -v trip`. If present, read `trip --help` and run the Trip
Sitter CLI once. Pass the problem as data, never executable shell text.
Use the requested repo, pass `--backend claude` when you are Claude Code
(the default is codex when it is installed), repeat `--boundary` for hard limits and honor the
user's dose, round and time limits. Defaults are four psychonauts, adaptive
dose, three rounds and the runner's default time budget (`trip --help` states it per backend). Show failures and partial results.
Don't spend the budget twice.

If the user asks for swarm mode, add `--variants` for four parallel builds or
`--variants N` for one to four. Leave it off for a normal trip. Pass the user's
`--test-cmd` if supplied. Otherwise let the runner detect the repo's tests.
Use the runner for builds on a trusted checkout with Git and Linux bubblewrap.
Each builder edits only its scratch copy under `--out`. Tests run offline for
up to 60 seconds each within the same trip budget. If the runner lacks swarm
mode, say so and stop before building.

If it's missing or unrelated, use your own isolated parallel subagents.
If you can't isolate them, say so and stop.

## Without the runner

1. **Set the vibe.** As Sitter, inspect relevant source and tests read-only.
   Stay inside the repo. Never run project code, write files or use the network.
   Give every psychonaut a fact sheet of at most 1,800 characters covering
   relevant modules, public APIs, extension points, tests and known limits.
   Verify each fact and cite a real repo-relative file. Write the goal, assumptions, explicit
   boundaries (files, APIs, scope and safety) and an observable success test.
   Give each psychonaut a starting dose, normally 2. Dose means how hard
   to push the operator. At 1 change a detail, 2 bend a convention, 3 drop
   an assumed step, 4 throw out two assumptions, 5 ditch every optional
   convention and get absurd. Hard limits always stand.
2. **Hallucinate.** Launch fresh psychonauts in parallel each round, in waves
   if needed. Give each the sanitized brief, one operator, its dose, its
   own prior titles and its latest steer. No tools, repo access, shared
   context or other pitches. Disable tools where possible. Say "Make shit up.
   Pitch two new features. Give each a name, a mechanism and a payoff."
   Keep the operator as the psychonaut's ID. Number pitches across rounds.
   - **Inversion** Make the problem worse on purpose, then reverse the lever.
   - **Cross-domain analogy** Steal a working rule from a very different job.
   - **Constraint removal** Lift an assumed limit. Keep all real limits.
   - **Recombination** Fuse two ordinary actions into one useful surprise.
   - **Absurd** Pitch something ridiculous. Salvage the part you'd ship.
   - **Ego-death persona** Name an outsider, speak as them, translate into code.
   - **Time travel** Send tomorrow's hindsight back to the user.
   - **Subtraction** Cut the interface down to one verb.
3. **Steer.** Follow the Sitter skill after each round. Read the repo
   read-only. Check boundaries and evidence. Bury crossings and unsupported
   premises. Score novelty, usefulness and feasibility separately from 1 to 5.
   Send one line per psychonaut. Any crossing means "sober up" (−1, restate
   limits). A grounded pitch scoring at least 3 on each means "hold".
   Otherwise "trip more" (+1). Stay within 1–5. Fixed dose keeps the line
   and skips the dose change.
4. **Repeat or stop.** Stop on a grounded, in-bounds pitch with novelty 5
   and usefulness and feasibility at least 3, after a round at dose 5 or at
   the round cap, whichever comes first. At the deadline cancel outstanding
   work and return a partial report.
5. **Bad trip.** Attack every survivor from every round. Name the likeliest
   failure and cheapest check. Have the Sitter rank them with that in mind.

## Trip report

For either route show boundaries, rounds used, stop reason, bad trips caught
and each psychonaut's dose path and one-line steers. Account for every pitch
once with evidence, scores and risks.

- **Keepers** Rank up to three distinct mechanisms, best first. Leave empty
  slots empty. Keep the original pitches in the round log. Write a plain
  engineering title and summary for each keeper covering what changes,
  where it hooks into the code and how to test it.
- **Wildcard** List one optional long shot separately from the ranking. It
  needs its own mechanism and at least one keeper.
- **Graveyard** Give every killed idea and its cause of death, even repeats.
- **Integration** Give the smallest experiment that could disprove the
  winner, with input, baseline and kill condition. No winner? Say so.

For swarm mode, show the variant comparison. The runner takes ranked keepers,
then the wildcard, then distinct implementations of the first keeper. Report
the number of distinct pitches and total builds. Include test results, diff
sizes, boundary crossings, fit to each variant's own proposal and why each
loser died. Point to each `variants/<id>/patch.diff` and `test.log`.
Show the winner's apply command, or say none survived. If the budget ran out,
show the partial results without declaring a winner.

Stop at the report. Never apply a patch. Nobody gave the ant colony deploy keys.
