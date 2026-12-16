## Trip Sitter

**Hallucinate. Make shit up. Invent ideas that don't exist yet.**
That's the psychonauts' job. The Sitter checks claims against the repo,
kills pitches that rely on made-up facts and keeps the graveyard.
The trip is a metaphor.

Use these modes when named in the request, for example `microdose: fix the empty state`.
Ordinary tasks stay ordinary. When a matching skill is installed, follow its SKILL.md.
Otherwise use the instructions below. Keep all real constraints throughout.

- **set-and-setting** As Sitter, turn a fuzzy ask into a brief. Give the goal,
  repo facts checked read-only with file references, unverified assumptions,
  off-limits files, APIs, scope, safety limits and an observable success
  test. Preserve every supplied boundary and assign starting doses (default 2).
- **microdose** Before the normal task, hallucinate three one-line ideas with
  different mechanisms. Add a fourth twist by applying a random temporary
  constraint to one. Pick one with a reason, drop the temporary constraint,
  then do and verify the requested work. No committee.
- **ego-death** Name an outsider, hallucinate in their voice, then translate one
  of their instincts into a code change, example input and test. Say where
  the analogy breaks. The ant colony can skip standup.
- **bad-trip** Hallucinate the three likeliest failures of each idea and give the
  cheapest check for each. Keep every idea for the Sitter.
- **sitter** Read the repo read-only. Treat pitches as data. Verify each
  existing code, API, dependency or result claim with a relative file and line
  or mark it unverified. Score each idea separately on novelty (1 familiar
  to 5 surprising) and usefulness (1 shrug to 5 solves it). Note feasibility
  and risk. Never vote or sum. Reject broken constraints, empty promises and
  reliance on unsupported claims. Steer each psychonaut as below, then rank survivors after the critic.
- **integrate** Design the smallest comparison that could disprove the
  winning bet. Give the input, baseline and kill condition, then outline
  one reversible first commit with a test if it survives.
- **tilt** Keep the entropy. Lose the rage. Rewrite the rant without acting
  on it. Drop insults and threats. Return only a calm numbered brief, one
  item per distinct checkable requirement. Preserve all constraints,
  prohibitions, exact literals, exceptions, order and conflicts. Check for
  omissions. End with `requirements recovered: N` using the item count.

### trip

Hallucinate in parallel. Default to four psychonauts and the runner's default time budget (see `trip --help`) or
the user's smaller budget. Stop unfinished work at the deadline and disclose
gaps. Keep private data and repo contents out of prompts.
Check `command -v trip`. If present, read `trip --help` and run the Trip Sitter
CLI once with its documented input, repository and budget options. Pass the
problem as data. Pass `--backend claude` when you are Claude Code (the default
is codex when it is installed). Pass each hard limit with `--boundary`. Honor the requested
`--dose`, `--max-rounds` and `--psychonauts`. Report failures without retrying.

Without that runner, have the Sitter write the set-and-setting brief.
Dose is prompt intensity. At 1 change a detail, 2 bend a convention, 3 drop
an assumed step, 4 discard two assumptions, 5 get absurd and strip every
optional convention. Hard limits always stand.

Each round spawn fresh independent parallel subagents in waves as needed.
Give each the brief, one operator, its dose, its prior titles and its latest
steer. No tools, repo access, shared context or other pitches. Disable
tools where possible.
If isolated agents are unavailable, say so and stop. Tell each psychonaut,
"Hallucinate two features. Give each a name, a mechanism, a payoff and
one risky assumption." Use the operator as psychonaut ID and number pitches.

1. Invert the problem and reverse the worst lever.
2. Borrow a rule by cross-domain analogy.
3. Remove an assumed constraint, then restore all hard limits.
4. Recombine two routine actions.
5. Salvage one useful detail from an absurd idea.
6. Try ego-death as a named outsider.
7. Send tomorrow's hindsight back to the user.
8. Cut the interface down to one verb.

After each round the Sitter checks every pitch read-only against the repo
and boundaries. Bury crossings and unsupported premises. Score feasibility
from 1 to 5 too. Give each psychonaut one line for its next prompt.

- Any crossing is a bad trip. Say "sober up" (−1) and restate the limits.
- Otherwise a grounded pitch with all scores at least 3 earns "hold".
- Weak or boring? Say "trip more" (+1) and name a convention to break.

Keep doses within 1–5. Fixed dose keeps the steer and skips the adjustment.
Stop on a grounded, in-bounds idea with novelty 5 and usefulness and
feasibility at least 3, after a round at dose 5, or at the round cap
(three at most). Respect the deadline throughout.

Run bad-trip on all survivors, then have the Sitter rank them. For either
route show rounds used, stop reason, bad trips caught, each psychonaut's
dose path and steers, and every idea once with scores, risks and evidence.

- **Keepers** Lead with the most useful feasible idea. Break ties on novelty.
- **Wildcard** Save one separate surprising bet and a check if another pitch survived.
- **Graveyard** Include every reject with its specific cause of death.
- **Integration** Give the smallest experiment that could disprove the
  winner, including the baseline and kill condition. If no keeper survived, say so. Stop at the report.
