<p align="center">
  <img src="docs/hero.png" width="100%" alt="Trip Sitter. Hallucinate. Make shit up. Keep one agent sober. Psychonauts pitch ideas. The Sitter checks the repo and steers them each round. A critic attacks the survivors. Two keepers, one wildcard, the rest in the graveyard.">
</p>

# Trip Sitter

**Hallucinate. Make shit up. Keep one agent sober.**

Tell your coding agents to invent ideas that don't exist yet. Give them a brief, no tools and no repo access.

After each round the Sitter checks the repo and tells each psychonaut what to do next.
Boring? **Trip more.** Broke a hard limit? **Sober up.** Found something good? **Hold.**
A todo list that chews up finished tasks? Great. A pitch that depends on the physics engine you swear is already in `todo.py`? Straight to the graveyard, cause of death on the headstone.

Trip Sitter is eight skills and a tiny swarm runner for Claude Code and Codex.

<p align="center">
  <a href="demos/sober-vs-tripping.md"><img src="demos/sober-vs-tripping.png" width="560" alt="One plain prompt gives one idea. A trip gives eight pitches: two keepers, one wildcard, five buried with reasons"></a>
</p>

Both sides are real runs on the same toy repo. [How it was made, and what it doesn't prove.](demos/sober-vs-tripping.md)

## The trip

A trip sitter is the sober friend who stays in the room and helps you remember afterwards what was real.
The trip is a metaphor. The repo check is real.

| Phase | Metaphor | What actually happens |
|---|---|---|
| Set & setting | Set the vibe | The Sitter reads the repo and writes a fact sheet, goal, assumptions, boundaries, success test and starting doses |
| Come-up | It starts | Each psychonaut gets the brief and a different order, like "Hallucinate a new verb." No tools, no repo |
| Peak | Make shit up | Two pitches each. The Sitter checks every pitch against the repo and the boundaries |
| Feedback | Another round? | Each psychonaut gets one line of feedback and its next dose. A boundary crossing is a bad trip and kills the pitch |
| Bad-trip critic | The fear | When the loop stops, the critic tries to break every survivor. The Sitter ranks what's left |
| Integration | What survived? | Up to three plain engineering proposals, a separate optional wildcard, the graveyard and the smallest experiment that could prove the winner wrong |
| Swarm (optional) | Try them out | Up to four builders work in parallel on separate scratch copies. The Sitter compares the tested patches and picks one or buries them all |

## Install

Clone this repo, then pick a surface. Or both.

**Skills** for Claude Code, and for Codex when it's on your `PATH`:

```sh
./install.sh --dry-run   # list what it would write
./install.sh             # copy 8 skills; refuses to overwrite a file that differs
./install.sh --target DIR  # one project only, e.g. my-app/.claude/skills
```

No skills folder? Paste [agents-md/AGENTS.md](agents-md/AGENTS.md) into your own `AGENTS.md`.

**Runner**, needs Python 3.10+ and either `codex` or `claude` on your `PATH`:

```sh
pip install ./swarm
```

## 30 seconds each

### A skill

Name the skill, then say what you want. This is `tilt`, for when you've already typed the rant:

```text
tilt: YOU ABSOLUTE PRINTER JAM. ADD A `--json` FLAG TO `list` ONLY. [...] IF YOU WRITE TO
THE TASK FILE WHILE LISTING I'LL THROW YOUR KEYBOARD INTO THE SUN.
```

<p align="center">
  <a href="demos/rage-in-spec-out.md"><img src="demos/rage-in-spec-out.png" width="560" alt="The rant on the left, six calm numbered requirements on the right, ending with requirements recovered: 6"></a>
</p>

Keep the entropy. Lose the rage. Real transcripts for `tilt`, `microdose` and `trip` are in [skills/examples](skills/examples).

### The runner

```sh
trip "what feature would make this todo app weirdly delightful?" \
  --repo swarm/examples/toy-repo --psychonauts 4 --dose adaptive \
  --max-rounds 3 --boundary "Leave the file format alone." --boundary "Stay offline."
```

**Dose is how hard the prompt pushes.** At 1, change one detail. At 2, bend a convention.
At 3, drop an assumed step. At 4, throw out two assumptions. At 5, get absurd.
The [five prompts](swarm/trip/doses.json) can drop soft assumptions. Hard limits stick.

Before the first round, the Sitter reads relevant source and tests in the same read-only sandbox
it uses to check pitches. The brief includes up to 1,800 characters of JSON facts about modules,
public APIs, extension points, tests and limits. The runner checks that each cited file exists
inside the repo. Psychonauts get that brief and no tools.

The Sitter takes off-limits files, APIs, scope and safety rules from the problem and every
`--boundary`. Adaptive starts at 2 by default. After each round, the first matching rule wins
for each psychonaut.

| What came back | Next prompt | Dose |
|---|---|---|
| Either pitch crossed a boundary | **Sober up.** Repeat the limits. Bury the offending pitch | −1, floor 1 |
| A grounded pitch scored at least 3/5 on novelty, usefulness and feasibility | **Hold.** Keep the good bit | Same |
| Everything else | **Trip more.** Push harder | +1, ceiling 5 |

Stop at the first grounded, in-bounds pitch with **novelty 5/5** and usefulness and feasibility
both at least 3/5. The critic still gets a shot at it. Otherwise stop after anyone pitches at
dose 5 or after three rounds, whichever comes first. The clock covers the whole trip.
The runner flattens line breaks in one-line reasons and retries a malformed reply once.
JSON `usage.calls` includes retries, with the retry count in `usage.retries`.

Open `trip-out/trip-report.md` or `trip-out/trip-report.json` for the dose paths, steers, bad trips
caught, rounds used, stop reason and every pitch's fate. [Read a real adaptive run](swarm/examples/runs/loop-todo/trip-report.md).

Each round, every psychonaut sees the titles and one-line pitches from all earlier rounds.
The Sitter keeps the strongest version of each trick in contention and buries the copies as
`duplicate of #N`. After ranking, JSON `ideas` holds only the keepers, best first. Each keeps its
original pitch in `idea`. The Sitter writes `decision.plain_title` and `decision.plain_summary`
to explain the change, where it fits and how to test it. A long shot gets its own optional
`wildcard` field. Killed pitches go in `graveyard`. Older reports may mix these in `ideas`.

- `--dose adaptive` is the default. Pick `--dose 1` through `--dose 5` to fix the intensity. You still get the feedback.
- `--psychonauts 1` through `8` (default 4), `--max-rounds 1` through `3` (default 3).
- `--backend codex|claude` (default: codex when it's on your `PATH`, otherwise claude), `--budget-seconds N`, `--brief FILE`, `--out DIR`.
- The default time budget is measured per backend, for the default four psychonauts and three rounds:
  **600 s on claude, 450 s on codex**, plus **240 s** when you add `--variants`. `--budget-seconds N` overrides the total.
  In the [original timing runs](evals/hardening/RESULTS.md), Claude took 152–397 s and Codex took 138–265 s.
  Swarm builds, tests and comparison added up to about 90 s.
  At 450 s per Codex attempt, trip returned three keepers in **38 of 48** earlier checks and
  **13 of 24** [sealed problems](#hill-climb), counting successful retries.

### Swarm mode

```sh
trip "Help users diagnose a truncated slug" --repo ./python-slugify \
  --variants 4 --test-cmd 'python -m pytest -q tests'
```

Off by default. Add `--variants` for four builders or `--variants N` for one to four.
The Sitter sends out keepers in rank order, then the wildcard. It writes each proposal
separately from its original pitch. Empty slots try different implementations of the
top keeper. The report counts distinct pitches separately from builds. No keeper means
no builds.

Each builder gets one plain proposal, the repo facts and the boundaries. It can edit only
its scratch copy under `--out`. Copies include local changes and skip Git metadata,
`.env` files, `.venv`, Python caches, external or absolute symlinks and the output directory.
The runner saves the patch before testing and discards the copy afterwards.

Swarm tests need Linux, Git and [bubblewrap](https://github.com/containers/bubblewrap)
(`bwrap`). Run on a trusted checkout with dependencies already available. The runner looks
for an npm test script, a Makefile test target, Go, Cargo or Python tests. Override detection
with `--test-cmd`. Each command runs in an offline sandbox with the copy writable and
system tools and the active Python environment mounted read-only. A `.venv` or `venv` in the
target repo is mounted too and comes first on `PATH`, so `python3 -m pytest` and a bare `pytest` use the
repo's own interpreter before the system one. Tests get up to 60 seconds each.

If the tests cannot start (no sandbox, no test command, a missing runner such as
`No module named pytest`, or no tests found), the report says "Tests could not start" and "No test
suite ran", not "Tests failed". That never kills a patch, but nothing then checked it by tests.

The same trip budget covers proposals, builds, tests and comparison. If it runs out,
the report keeps the progress so far.

Open **Variant comparison** for test results, patch sizes and each loser's cause of death.
The Sitter checks one diff at a time against that builder's own proposal and the boundaries.
Only successful builds whose tests pass or could not start, with a complete implementation and no
boundary crossings, can win. The best fit score wins. Ties go to the smaller patch in bytes, then
the earlier candidate. The Sitter sees up to 32,000 bytes per patch. Empty or larger
patches can't win. Every
`trip-out/variants/<id>/` keeps `patch.diff` and `test.log`. Inspect the winner before
running the printed `git apply` command. Trip never applies a patch.

[See four real patches for python-slugify](swarm/examples/runs/swarm-python-slugify/trip-report.md#variant-comparison).
Three pitches produced four builds. All passed, and the smallest patch won on equal fit.

## The skills

| Skill | Dose | What it does |
|---|---|---|
| `set-and-setting` | prep | The Sitter sets the goal, boundaries, success test and starting doses |
| `microdose` | everyday | Hallucinate three fixes and a twist, pick one, then do the work |
| `trip` | full | Hallucinate in rounds. Uses the runner if installed, otherwise your agent's own subagents |
| `ego-death` | persona | Hallucinate as a named outsider, then translate one instinct back into code |
| `bad-trip` | critic | The three likeliest ways each idea fails, and the cheapest check for each |
| `sitter` | grounding | Checks the repo and boundaries, scores pitches and steers each psychonaut |
| `integrate` | after | The smallest experiment that could disprove the winner, then a first commit |
| `tilt` | joke, useful | Rage in, spec out |

## The Sitter's rules

> The psychonauts hallucinate. You stay sober. Check their claims against the repo. Kill what only exists in the trip. Keep the graveyard.
> — [skills/sitter/SKILL.md](skills/sitter/SKILL.md)

1. **Tell the psychonauts to hallucinate.** Give them no tools and no repo.
2. **Never make up evidence.** Check every claim about existing code, APIs, dependencies or results against a real file, or mark it unverified.
3. **The Sitter is read-only.** A read-only sandbox on Codex; read and search tools only on Claude. Staying inside the repo is an instruction, not yet a wall.
4. **Novelty and usefulness are scored separately.** Nothing is voted on or summed. Consensus kills the weird ones.
5. **Every keeper and the wildcard must work differently.** Leave slots empty when the tricks run out.
6. **Every killed idea stays in the report with its cause of death.** The graveyard is half the fun.
7. **Budget is the safe word.** At most eight psychonauts, a hard time limit, and a partial report if it runs out.
8. **Your CLI, your account.** It runs on your own `codex exec` or `claude -p`. No API keys in this repo.

## Benchmarks

We ran real evals. Trip lost the big one twice. The [hill climb](#hill-climb) improved microdose.

<p align="center">
  <img src="docs/benchmarks/scoreboard.png" width="100%" alt="Scoreboard. Coding ideas: lost, 0 of 160 blind picks went to trip. Rejudge, first pick: inconclusive, 28–6 v plain and 32–4 v plain-x5, control failed. Rejudge, whole list: inconclusive, 1–38 and 0–39, control failed. Coding by dose: lost, 7 of 74 picks went to trip, old runner 0 of 20. First idea builds: tie, 3/3 v 3/3. Sitter fact-check: flagged 7 of 8 false premises, 2 kept. AUT originality: won, 3.799 v 3.277. AUT by dose: won at dose 5, +0.297 against a 0.211 spread. DAT: no difference. DAT by dose: no difference. NoveltyBench: inconclusive. Coding rerun v plain-x18, 8 wins, 2 ties and 8 losses. Trip finished 18 of 40 sets.">
</p>

| Test | Verdict | What happened |
|---|---|---|
| Coding ideas, blinded judge | **Lost** | 0 of 160. Plain, plain-x2, plain-x5 and microdose each beat trip 40 times out of 40, on all eight repos. [Chart](docs/benchmarks/coding-head-to-head.png) · [Rerun](#coding-rerun) |
| Coding ideas by dose | **Lost** | 63 of 74 against fresh plain at the loop's median calls. Doses 1, 3, 5 and adaptive won 7 between them and tied 4. Dose 5 won none of 18. The old runner lost 20 of 20 under the same judge |
| Same ideas rejudged, first pick only | Inconclusive | Trip's first pick beat plain's 28–6 (31 of 40 points) and plain-x5's 32–4 (34 of 40). The plain-vs-plain control check failed |
| Same ideas rejudged, whole lists in a neutral voice | Inconclusive | Still lost 38 of 40 to plain and 39 of 40 to plain-x5. The control check failed here too |
| Can a fresh agent build the first idea? | Tie | 3/3 v 3/3. Three builds is too few to call the rates equal |
| Sitter fact-check | No baseline | Flagged 7 of 8 false premises. 2 still reached keepers |
| AUT originality | **Won** | 3.799 v 3.277 for plain-xN at equal calls, past the 0.211 spread between repeat plain runs. Five runs each. [Chart](docs/benchmarks/aut-originality.png) |
| AUT originality by dose | **Won** at dose 5 | Dose 5 beat fresh plain by 0.297, past the 0.211 spread. Doses 1, 3 and adaptive stayed inside it. Five runs each. [Chart](docs/benchmarks/aut-by-dose.png) |
| DAT | No difference | 89.38 v 89.85, inside the 5.34 spread |
| DAT by dose | No difference | No arm cleared the 5.34 spread. Dose 3 came closest at +4.47. Dose 1 lost a run and is inconclusive |
| NoveltyBench | Inconclusive | 5.55 v 3.70, but only 4 of the 5 required baseline runs finished |
| Coding rerun, new trip v old trip | **Won** | New trip beat old trip 17–1. Selection, presentation and the call budget changed together, so we can't tell which change did it |
| Coding rerun, 8 new repos | No measurable difference | On the 18 of 40 sets trip finished, it tied call-matched plain-x18 8–2–8 (wins, ties, losses). Single-call plain led 10–7 with one tie. Microdose led 15–3. The frozen rule leaves all three comparisons unresolved because the 95% Elo intervals overlap. [Chart](docs/benchmarks/coding-rerun.png) |

**More novel, less useful.** The first run lost on repetition: the judge cited it in 160 of 160 trip
verdicts, and trip kept pitching [one trick three ways](docs/benchmarks/why-it-lost.png). After a fix for
that, the judge scored trip's lists more novel than fresh plain at every dose (3.35 to 3.61 v 2.99 out of 5)
and much less useful (2.72 to 3.11 v 4.65). The rejudge fits a good first pick and a weak rest of the list: trip's
first pick held up against plain's, and the whole list of three still lost. Its control checks failed, so
that's a lead, not a finding.

<p align="center">
  <img src="docs/benchmarks/dose-coding.png" width="100%" alt="Coding ideas by dose, mean judge ratings out of 5. Novelty: 3.50, 3.61, 3.44 and 3.35 for doses 1, 3, 5 and adaptive, 2.99 for fresh plain. Usefulness: 3.11, 3.06, 2.72 and 3.00, against 4.65. Blind picks won: 2 of 18, 2 of 18, 0 of 18 and 3 of 20. Fresh plain won 63 of 74.">
</p>

<p align="center">
  <img src="docs/benchmarks/first-pick-vs-list.png" width="100%" alt="Rejudge, inconclusive. First pick only, original voice: trip won 28 and lost 6 against plain, won 32 and lost 4 against plain-x5. Whole list of three, voice neutralised: won 1 and lost 38, won 0 and lost 39. Control checks failed: 1 of 3 and 2 of 4 plain pairs repeated.">
</p>

**The fixes.** Two so far. First, the Sitter groups pitches by trick and every keeper has to work differently
([4707c7f](https://github.com/alexk-17/trip-sitter/commit/4707c7f)). The dose eval ran on that runner. Wording
distance between a list's three picks rose from 0.767 on the same four repos to between 0.828 and 0.860,
still under fresh plain's 0.920, and the lists still lost. That runner also loops for more rounds, so the fix
doesn't get sole credit. Second, the Sitter now reads the repo and hands every psychonaut a fact sheet
([e40e013](https://github.com/alexk-17/trip-sitter/commit/e40e013)), writes keepers up as plain engineering
proposals and keeps the wildcard out of the top three
([3102fe7](https://github.com/alexk-17/trip-sitter/commit/3102fe7)).

### Coding rerun

[The rerun](evals/coding-v2/RESULTS.md) tested both fixes together. Plain-x18 matched the pilots' 19 calls.
Completed trips took a median of 14. We didn't match token budgets. Across all attempts, trip used
**at least 24.8M tokens** vs 7.7M for plain-x18 and about 1.9M for microdose.

<p align="center">
  <img src="docs/benchmarks/coding-rerun.png" width="100%" alt="18 of 40 trip sets finished. Wins, ties and losses for trip against plain-x18 were 8–2–8, against old trip 17–0–1, against plain 7–1–10 and against microdose 3–0–15. Old trip against plain went 0–0–40.">
</p>

- Preferences for trip cover only the sets it finished.
- 46 of 66 trip attempts timed out under the old 300 s budget.
- Wording distance didn't improve (0.761 vs the 0.778 baseline).
- We can't confirm the 45M generation cap. We recorded at least 41.2M tokens and 46 calls returned no usage.
- The noise-floor control passed.

### Hill climb

**Use `/microdose` as the daily driver and `/trip` for weird brainstorms.** Microdose now reads the code
and a nearby test when available, finds a case the obvious fix would break, and explains how each idea handles it.

The [metric](evals/climb/) was blind win rate against plain prompting at a matched token budget.
We chose the number of plain drafts from each skill’s median spend, judged each pair in both orders
and ran plain-vs-plain controls. Ties earn half a point. Failures lose.

| New microdose on [24 sealed problems](evals/climb/SEALED_RESULTS.md) | Wins / ties / losses | Score | 95% interval |
|---|---:|---:|---:|
| vs previous microdose | 15 / 5 / 4 | 72.9% | 56.3–87.5% |
| vs token-matched plain | 12 / 7 / 5 | 64.6% | 47.9–79.2% |

Microdose beat its previous version. The interval against plain includes 50%, so an advantage over plain remains unproven.
The [set-and-setting facts rule](evals/skills/) also shipped. It traces one real input from entry to output,
including defaults, skipped work, state changes and missing input. Six held-out briefs covered 13 more key facts.

- The [trip pain-point brief](evals/pool-climb/) lost to the original. Filling the third slot before reserving a wildcard reduced short lists but won just one of ten pairs where both finished.
- Both [Sitter rewrites](evals/sitter-climb/) scored below 50% and missed the 90% finish requirement.
- Asking for [distinct user payoffs](evals/microdose-climb/ROUNDS.md) showed no clear gain over the original or plain.

At **450 s per Codex attempt**, trip finished **38 of 48** slots across the [reliability check](evals/reliability/RESULTS.md)
and [self-play](evals/climb/BASELINE.md), counting retries. In the [sealed test](evals/climb/SEALED_RESULTS.md#trip-completion-only)
it finished **13 of 24** including two recoveries. Six lists came up short, four slots timed out and one failed the output check.
The budget ran out before a sealed trip comparison against plain.

### Benchmark notes

The first coding eval tested the old single-round runner with one judge model, and the
blinding was imperfect: trip's theatrical titles can give it away. Both rejudge queues are formally
inconclusive, because only 1 of 3 and 2 of 4 plain-vs-plain controls repeated their winner. The judge there
was a fresh Sonnet subagent per pair. The dose eval ran two psychonauts instead of the default four, on four
of the eight repos, on a runner from before the repo fact sheet. At dose 5, nine killed pitches filled out the
top three. 8 of 102 coding attempts failed. Its ratings are means with no published spread. The first
creativity tests used a five-call adaptation of trip, not the runner. Trip needed all three to back the claim
and won one. Wording distance counts shared vocabulary, not shared ideas.

Method, limits and every number: [coding results](evals/coding/RESULTS.md),
[coding rerun](evals/coding-v2/RESULTS.md), [rejudge results](evals/rejudge/RESULTS.md),
[dose results](evals/dose/RESULTS.md) and
[creativity results](evals/creativity/RESULTS.md). Raw outputs: [coding ideas](evals/coding/results/ideas),
[judge verdicts](evals/coding/judge/verdicts), [rejudge verdicts](evals/rejudge),
[dose outputs](evals/dose/results) and [creativity generations](evals/creativity/results).
The charts come from [docs/benchmarks/charts.py](docs/benchmarks/charts.py), which reads the summary JSONs
and counts the rejudge verdicts with [its own script](evals/rejudge/analyze.py).

## Does yelling at the model help?

Not that anyone has shown. The evidence is mixed at best: a
[Wharton report](https://gail.wharton.upenn.edu/research-and-insights/techreport-threaten-or-tip/)
found threats and tips had no meaningful effect on hard benchmarks, and a
[2026 study of coding models](https://arxiv.org/abs/2608.11513) found urgency-style pressure
went with less correct and less secure code.

So the rage is the joke here, not the mechanism. A good rant carries a lot of requirements,
and `tilt` keeps those. Trip Sitter bets that it helps to tell agents to hallucinate and
have one sober agent check their claims against the code. That bet isn't proven either. So far it
has [two losses, one win, one more at dose 5 only and a pile of maybes](#benchmarks).

## License

[MIT](LICENSE)
