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
- `--backend codex|claude`, `--budget-seconds 300`, `--brief FILE`, `--out DIR`.

### Swarm mode

```sh
trip "Help users diagnose a truncated slug" --repo ./python-slugify \
  --variants 4 --test-cmd 'python -m pytest -q tests' --budget-seconds 420
```

Off by default. Add `--variants` for four builders or `--variants N` for one to four.
The Sitter sends out keepers in rank order, then the wildcard. Empty slots try different
implementations of the top keeper. No keeper means no builds.

Each builder gets one plain proposal, the repo facts and the boundaries. It can edit only
its scratch copy under `--out`. Copies include local changes and skip Git metadata,
`.env` files, `.venv`, Python caches, external or absolute symlinks and the output directory.
The runner saves the patch before testing and discards the copy afterwards.

Swarm tests need Linux, Git and [bubblewrap](https://github.com/containers/bubblewrap)
(`bwrap`). Run on a trusted checkout with dependencies already available. The runner looks
for an npm test script, a Makefile test target, Go, Cargo or Python tests. Override detection
with `--test-cmd`. Each command runs in an offline sandbox with the copy writable and
system tools and the active Python environment mounted read-only. Tests get up to 60 seconds
each. The same trip budget covers proposals, builds, tests and comparison. If it runs out,
the report keeps the progress so far.

Open **Variant comparison** in the report for test results, patch sizes, boundary crossings,
proposal checks and each loser's cause of death. The Sitter sees up to 32,000 bytes per
patch. Empty or larger patches and variants without passing tests can't win. Every
`trip-out/variants/<id>/` keeps `patch.diff` and `test.log`. Inspect the winner before
running the printed `git apply` command. Trip never applies a patch.

[See four real patches for python-slugify](swarm/examples/runs/swarm-python-slugify/trip-report.md#variant-comparison).
Two passed. The other two changed the CLI defaults even with the new flag off.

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

We ran real evals. Trip lost the big one.

<p align="center">
  <img src="docs/benchmarks/scoreboard.png" width="100%" alt="Scoreboard. Coding ideas: lost, 0 of 160 blind picks went to trip. First idea builds: tie, 3/3 v 3/3. Sitter fact-check: flagged 7 of 8 false premises, 2 kept. AUT originality: won, 3.799 v 3.277. DAT: no difference. NoveltyBench: inconclusive. Dose arms: coming next.">
</p>

| Test | Verdict | What happened |
|---|---|---|
| Coding ideas, blinded judge | **Lost** | 0 of 160. Plain, plain-x2, plain-x5 and microdose each beat trip 40 times out of 40, on all eight repos. [Chart](docs/benchmarks/coding-head-to-head.png) |
| Can a fresh agent build the first idea? | Tie | 3/3 v 3/3. Three builds is too few to call the rates equal |
| Sitter fact-check | No baseline | Flagged 7 of 8 false premises. 2 still reached keepers |
| AUT originality | **Won** | 3.799 v 3.277 for plain-xN at equal calls, past the 0.211 spread between repeat plain runs. Five runs each. [Chart](docs/benchmarks/aut-originality.png) |
| DAT | No difference | 89.38 v 89.85, inside the 5.34 spread |
| NoveltyBench | Inconclusive | 5.55 v 3.70, but only 4 of the 5 required baseline runs finished |
| Dose 1, 3, 5 and adaptive | Coming next | Still running. No numbers yet |

**It lost on repetition, not novelty.** Median novelty tied at 3 out of 5. Median usefulness was 3 for trip
and 5 for every other arm. The judge cited repetition on trip's side in 160 of 160 verdicts and on the
other side in none. Trip kept pitching one trick three ways: wording distance between its three picks
averaged 0.778, against 0.908 to 0.916 for the other arms.

<p align="center">
  <img src="docs/benchmarks/why-it-lost.png" width="100%" alt="Novelty median 3 v 3. Usefulness median 3 v 5. Judge cited repetition 160/160 for trip, 0/160 for the other four arms. Wording distance 0.778 for trip, 0.908 to 0.916 for the others, 0.92 on one run after the fix.">
</p>

**The fix, so far one run.** The Sitter now groups pitches by trick, and every keeper has to work differently
([4707c7f](https://github.com/alexk-17/trip-sitter/commit/4707c7f)). On
[one real run](swarm/examples/runs/loop-schedule/trip-report.md) of the eval's schedule problem, the three
keepers came out at 0.92 on the same wording measure, against trip's 0.778 in the eval. That's one run on one
repo, not a result. The coding eval hasn't been rerun on the new runner.

**Small print.** The coding eval tested the old single-round runner with one judge model, and the blinding was
imperfect: trip's theatrical titles can give it away. The creativity tests used a five-call adaptation of trip,
not the runner. Trip needed all three to back the claim and won one. Wording distance counts shared
vocabulary, not shared ideas.

Method, limits and every number: [coding results](evals/coding/RESULTS.md) and
[creativity results](evals/creativity/RESULTS.md). Raw outputs: [coding ideas](evals/coding/results/ideas),
[judge verdicts](evals/coding/judge/verdicts) and [creativity generations](evals/creativity/results).
The charts come from [docs/benchmarks/charts.py](docs/benchmarks/charts.py), which reads the summary JSONs
and, for the 0.92, that one run's report.

## Does yelling at the model help?

Not that anyone has shown. The evidence is mixed at best: a
[Wharton report](https://gail.wharton.upenn.edu/research-and-insights/techreport-threaten-or-tip/)
found threats and tips had no meaningful effect on hard benchmarks, and a
[2026 study of coding models](https://arxiv.org/abs/2608.11513) found urgency-style pressure
went with less correct and less secure code.

So the rage is the joke here, not the mechanism. A good rant carries a lot of requirements,
and `tilt` keeps those. Trip Sitter bets that it helps to tell agents to hallucinate and
have one sober agent check their claims against the code. That bet isn't proven either. So far it
has [one loss, one win and a pile of maybes](#benchmarks).

## License

[MIT](LICENSE)
