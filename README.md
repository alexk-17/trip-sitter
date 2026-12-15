<p align="center">
  <img src="docs/hero.png" width="100%" alt="Trip Sitter. Hallucinate. Make shit up. Keep one agent sober. Explorers pitch ideas, a critic attacks them, and the Sitter checks the repo. Two keepers, one wildcard, the rest in the graveyard.">
</p>

# Trip Sitter

**Hallucinate. Make shit up. Keep one agent sober.**

Tell your coding agents to invent ideas that don't exist yet. Give them a brief, no tools and no repo access.

A critic tries to break every pitch. Then the Sitter checks the claims against your repo.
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
| Set & setting | Mindset and environment | The ask becomes a brief: goal, limits, assumptions, a success test |
| Come-up | It starts | Each explorer gets the brief and a different order, like "Hallucinate a new verb." No tools, no repo |
| Peak | Hallucinate | Everyone makes up features before anyone gets to shoot them down |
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

Four explorers hallucinate two ideas each. The critic attacks all eight, the Sitter checks the repo, and you get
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
| `microdose` | everyday | Hallucinate three fixes and a twist, pick one, then do the work |
| `trip` | full | Hallucinate in parallel, then bring in the critic and the Sitter. Uses the runner if installed, otherwise your agent's own subagents |
| `ego-death` | persona | Hallucinate as a named outsider, then translate one instinct back into code |
| `bad-trip` | critic | The three likeliest ways each idea fails, and the cheapest check for each |
| `sitter` | grounding | Checks claims against the repo, scores novelty and usefulness separately, keeps one wildcard |
| `integrate` | after | The smallest experiment that could disprove the winner, then a first commit |
| `tilt` | joke, useful | Rage in, spec out |

## The Sitter's rules

> The explorers hallucinate. You stay sober. Check their claims against the repo. Kill what only exists in the trip. Keep the graveyard.
> — [skills/sitter/SKILL.md](skills/sitter/SKILL.md)

1. **Tell the explorers to hallucinate.** Give them no tools and no repo.
2. **Never make up evidence.** Check every claim about existing code, APIs, dependencies or results against a real file, or mark it unverified.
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
and `tilt` keeps those. Trip Sitter bets that it helps to tell agents to hallucinate and
have one sober agent check their claims against the code. That bet isn't proven either. The demos
are a few real runs, not a benchmark.

## License

[MIT](LICENSE)
