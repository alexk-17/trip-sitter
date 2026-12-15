# Sober vs tripping

![One plain prompt gives one idea. A trip gives eight pitches: two keepers, one wildcard and five in the graveyard](sober-vs-tripping.png)

One question, one toy repo ([todo.py](../swarm/examples/toy-repo/todo.py)), asked two ways:

> what feature would make this todo app weirdly delightful?

## Sober: one plain prompt

One `codex exec` call from `swarm/examples/toy-repo`, with the same read-only flags
the runner gives its Sitter (see [backends.py](../swarm/trip/backends.py)). Codex read
`todo.py`, then answered. One run, no rerolls. One bullet is trimmed, marked `[…]`.

````text
**Give it a tiny terminal-dwelling snail.** 🐌

Every task you complete moves the snail a little further across the terminal.

```text
$ python todo.py done 3

done #3 — water the fern

........🐌....................
       "excellent. more humidity."
```

[…]
- `undo` makes it slowly back up.
- `python todo.py snail` reveals its name, travels, and collection.
- Leave for three weeks? It's been having a wonderful nap.

No streaks, no penalties, no guilt. Just a little creature whose life gets increasingly interesting because you're getting yours together.
````

That's a good idea. It's also the only one, and nobody tried to kill it.

## Tripping: `trip`

The full report is [swarm/examples/runs/todo/trip-report.md](../swarm/examples/runs/todo/trip-report.md):
four explorers with two pitches each, one critic, one Sitter reading `todo.py`.

| Verdict | Idea | The Sitter's one-line reason |
|---|---|---|
| Keeper | The List Has Teeth · inversion | Every checkoff gets a punchline. Keep the bite to one printed line. |
| Keeper | The Undo Goblin · inversion | A goblin excuse makes an accidental checkoff worth forgiving. |
| Wildcard | Feed the Floorboards · constraint removal | Seven chores could become a wonderfully strange reward if the verse lands. |
| Killed | On Loan to Tomorrow · cross-domain analogy | The souvenir needs an entire postponement system before it gets its first stamp. |
| Killed | The Varnish Was Hiding Teeth · cross-domain analogy | Three edits is a steep admission price for a museum of typos. |
| Killed | The Vanishing Errand · constraint removal | A shared verb is too flimsy a reason to hide two errands. |
| Killed | Done & Bass · recombination | One unfinished chore can hold the entire musical payoff hostage. |
| Killed | The Molt · recombination | A louder chorus for longer delays risks turning relief into ridicule. |

Every row also carries three scores, a likely failure, a cheap check and what `todo.py`
actually supports. The winner comes with a way to lose:

> Have five people check off five tasks with and without the one-line bite. Reject it if median time rises by 10% or more, or fewer than three people want to keep it.

## What this does and doesn't show

It shows the shape of the output: one answer you have to judge yourself, against eight
pitches that arrive already attacked, grounded and sorted. It doesn't show that the trip's
ideas are better. Two runs, not a benchmark.

To run your own:

```sh
trip "what feature would make this todo app weirdly delightful?" --repo swarm/examples/toy-repo
```

The image is [sober-vs-tripping.html](sober-vs-tripping.html) rendered in headless Chrome, and
`python3 demos/verify.py` checks every line in it against the trip report and the answer above.
