# Trip report

what feature would make this todo app weirdly delightful?

## Set & setting

Dream up one weirdly delightful feature for the todo app.

Only todo.py is known. Assume a Python app. UI and storage are unknown. Keep trip language metaphorical.

**Success** — Describe a repeatable action that triggers a surprising, playful response while keeping task management simple.

## Keepers

### 1. The List Has Teeth · inversion

I'd make you feed the app before you could use it. Better yet, let every completed task become a meal. A tiny ASCII mouth chews the words, spits out the punctuation, and occasionally grows another tooth.

**Every checkoff gets a punchline. Keep the bite to one printed line.**

Novelty 5 · Usefulness 5 · Feasibility 5

`todo.py` — The done command prints the task title. ASCII chewing and tooth growth are unverified.

**Bad trip** — The chewing animation makes rapid checkoffs feel sluggish.

**Cheap check** — Mock the mouth and time five checkoffs with and without it.

### 2. The Undo Goblin · inversion

I'd spend your first minute stealing every task you finish. The twist? Type undo and a goblin coughs it back up with a ridiculous excuse. Your task returns intact.

**A goblin excuse makes an accidental checkoff worth forgiving.**

Novelty 4 · Usefulness 3 · Feasibility 5

`todo.py` — Undo restores a task by ID with its title intact. Goblin dialogue and undo frequency are unverified.

**Bad trip** — The best joke requires reopening a task you just finished.

**Cheap check** — Finish five tasks. Count how often you want to type undo.

## Wildcard

### Feed the Floorboards · constraint removal

Mark a task done and hear an imaginary crunch. Every seventh completion, the floorboards burp up a tiny poem made from finished tasks. Skip the weekly recap. The house has been keeping notes.

**Seven chores could become a wonderfully strange reward if the verse lands.**

Novelty 5 · Usefulness 4 · Feasibility 3

`todo.py` — Completed titles persist in JSON until dropped. Completion order, milestone tracking and poem quality are unverified.

**Bad trip** — Seven terse task titles yield a dull checklist disguised as a poem.

**Cheap check** — Handcraft a poem from seven two-word chores using only their words.

## Graveyard

### On Loan to Tomorrow · cross-domain analogy

Postpone a task and get a tiny museum loan receipt. Each delay adds a stamp. Finish it and the receipt goes on display beside the task, complete with its ridiculous touring history.

**The souvenir needs an entire postponement system before it gets its first stamp.**

Novelty 4 · Usefulness 3 · Feasibility 2

`todo.py` — List --all displays completed tasks. No postpone command exists. Loan history is unverified.

**Bad trip** — The touring history disappears if completed tasks leave the list.

**Cheap check** — Postpone a task twice, finish it, then try to find its receipt.

### The Varnish Was Hiding Teeth · cross-domain analogy

Rename a task and a conservator takes an X-ray. The old wording shows through beneath the new one. After three edits, exhibit the layered text as a disputed masterpiece. Keep the latest wording on your list.

**Three edits is a steep admission price for a museum of typos.**

Novelty 5 · Usefulness 2 · Feasibility 2

`todo.py` — Tasks store one title and the CLI has no rename command. Revision history is unverified.

**Bad trip** — Three typo fixes produce a masterpiece of nearly identical text.

**Cheap check** — Mock three one-letter corrections and see if the layers are distinguishable.

### The Vanishing Errand · constraint removal

Type three errands starting with ‘buy’ and watch two disappear. A single shopping list takes a bow. The repeated verb did the sorting. Check off each item as usual.

**A shared verb is too flimsy a reason to hide two errands.**

Novelty 3 · Usefulness 2 · Feasibility 3

`todo.py` — Each task has an independent ID and completion flag. Grouping and nested checkoffs are unverified.

**Bad trip** — A shared verb buries unrelated purchases in one shopping list.

**Cheap check** — Enter buy milk, buy train tickets and buy insurance. Try to find the tickets.

### Done & Bass · recombination

Mix checking off tasks with tapping out a beat. Each completion adds a sound to today's loop. Finish the last task and hear the whole track drop.

**One unfinished chore can hold the entire musical payoff hostage.**

Novelty 4 · Usefulness 2 · Feasibility 1

`todo.py` — The CLI prints completion feedback and stores no timestamps. Audio playback and daily loops are unverified.

**Bad trip** — One lingering task keeps the whole track from ever dropping.

**Cheap check** — Leave one task open overnight and see if yesterday's loop gets a finale.

### The Molt · recombination

Cross postponing a task with peeling a sticker. Every delay sheds a tiny ghost of the task. Finally finish it and all its ghosts sing your name slightly out of tune.

**A louder chorus for longer delays risks turning relief into ridicule.**

Novelty 5 · Usefulness 1 · Feasibility 1

`todo.py` — The CLI has no postponement command or delay counter. Personalized singing is unverified.

**Bad trip** — A chorus that grows with every delay feels like punishment for finishing late.

**Cheap check** — Mock the finale after ten delays and ask whether it feels celebratory or mocking.

## Integration

**Try to disprove The List Has Teeth**

Have five people check off five tasks with and without the one-line bite. Reject it if median time rises by 10% or more, or fewer than three people want to keep it.

**First step** — Add a pure Python formatter in todo.py that wraps a completed title in ASCII teeth and spits out trailing punctuation. Test it on five sample titles.
