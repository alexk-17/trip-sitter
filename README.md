<p align="center">
  <img src="docs/hero.png" width="100%" alt="Trip Sitter: a brief fans out to explorer agents, their ideas go through a bad trip, and the Sitter sends two keepers and a wildcard to the trip report and the rest to the graveyard">
</p>

# Trip Sitter

**Let the swarm hallucinate. Keep one agent sober.**

Your coding agents hallucinate anyway. Trip Sitter gives it a schedule and a chaperone.

It's eight agent skills and a tiny swarm runner for Claude Code and Codex.
Explorer agents invent ideas on purpose, with no tools and no repo access, and a critic attacks every one.
Then the Sitter, the one sober agent in the room, reads your real repo, keeps what holds up and buries the rest in a graveyard with a cause of death on every headstone.

<p align="center">
  <a href="demos/sober-vs-tripping.md"><img src="demos/sober-vs-tripping.png" width="560" alt="One plain prompt gives one idea. A trip gives eight pitches: two keepers, one wildcard, five buried with reasons"></a>
</p>

Both sides are real runs on the same toy repo. [How it was made, and what it doesn't prove.](demos/sober-vs-tripping.md)

## The trip

A trip sitter is the sober friend who stays in the room and helps you remember afterwards what was real.
The phases borrow the vocabulary, not the practice. It's a metaphor all the way down.

| Phase | Metaphor | What actually happens |
|---|---|---|
| Set & setting | Mindset and environment | The ask becomes a brief: goal, limits, assumptions, a success test |
| Come-up | It starts | N explorers get the brief and one creative operator each. No tools, no repo |
| Peak | Full divergence | A raw pool of pitches, wild on purpose |
| Bad trip | The fear | A critic names each idea's likeliest failure and the cheapest check for it |
| The Sitter | The sober friend | Reads the repo read-only, checks every claim, scores each idea, kills the unsupported, keeps one wildcard |
| Integration | Making sense of it after | A trip report: keepers, one wildcard, the graveyard, and the smallest experiment that could prove the winner wrong |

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
trip "what feature would make this todo app weirdly delightful?" --repo swarm/examples/toy-repo
```

Four explorers pitch two ideas each, the critic and the Sitter do their jobs, and you get
`trip-out/trip-report.md` plus the same thing as JSON. From a [real report](swarm/examples/runs/todo/trip-report.md):

```text
## Keepers
### 1. The List Has Teeth · inversion
Novelty 5 · Usefulness 5 · Feasibility 5
`todo.py` — The done command prints the task title. ASCII chewing and tooth growth are unverified.

## Graveyard
### Done & Bass · recombination
**One unfinished chore can hold the entire musical payoff hostage.**
```

Flags: `--explorers 1-8`, `--backend codex|claude`, `--budget-seconds 300`, `--brief FILE`, `--out DIR`.

## The skills

| Skill | Dose | What it does |
|---|---|---|
| `set-and-setting` | prep | Turns a fuzzy ask into a brief with checked repo facts and a success test |
| `microdose` | everyday | Three different approaches and one twist, picks one, then does the work |
| `trip` | full | The whole pipeline, with the runner if it's installed, else your agent's own subagents |
| `ego-death` | persona | Answers as a named outsider, then translates one instinct back into code |
| `bad-trip` | critic | The three likeliest ways each idea fails, and the cheapest check for each |
| `sitter` | grounding | Checks claims against the repo, scores novelty and usefulness separately, keeps one wildcard |
| `integrate` | after | The smallest experiment that could disprove the winner, then a first commit |
| `tilt` | joke, useful | Rage in, spec out |

## The Sitter's rules

> You're sober. Everyone else has just discovered distributed cron.
> — [skills/sitter/SKILL.md](skills/sitter/SKILL.md)

1. **Explorers get no tools and no repo.** They may invent anything.
2. **Creative permission is not factual permission.** A claim about existing code, APIs, dependencies or results gets checked against a real file, or it's marked unverified.
3. **The Sitter is read-only.** A read-only sandbox on Codex; read and search tools only on Claude. Staying inside the repo is an instruction, not yet a wall.
4. **Novelty and usefulness are scored separately.** Nothing is voted on or summed. Consensus kills the weird ones.
5. **Exactly one wildcard survives every trip.**
6. **Every killed idea stays in the report with its cause of death.** The graveyard is half the fun.
7. **Budget is the safe word.** At most eight explorers, a hard time limit, and a partial report if it runs out.
8. **Your CLI, your account.** It runs on your own `codex exec` or `claude -p`. No API keys in this repo.

## Does yelling at the model help?

Not that anyone has shown. The evidence is mixed at best: a
[Wharton report](https://gail.wharton.upenn.edu/research-and-insights/techreport-threaten-or-tip/)
found threats and tips had no meaningful effect on hard benchmarks, and a
[2026 study of coding models](https://arxiv.org/abs/2608.11513) found urgency-style pressure
went with less correct and less secure code.

So the rage is the joke here, not the mechanism. A good rant carries a lot of requirements,
and `tilt` keeps those. Trip Sitter's actual bet is duller: get many different ideas, then
have something separate check them against the code. That bet isn't proven either. The demos
are a few real runs, not a benchmark.

## License

[MIT](LICENSE)
