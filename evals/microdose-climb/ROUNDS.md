# Microdose dev rounds

Both diffs start from the original skill at `2e86d11`. The first two rounds were exploratory. A separate replication selected [round 1](../../skills/microdose/SKILL.md) on dev. Each score file lists the candidate first for dimension scores. W, T and L count pairs after combining both orders.

## Start · [scores](base.json)

No edit. Microdose finished 16/16 and scored **56.25%** against plain (7 W, 4 T, 5 L). Novelty led 3.38 to 3.19, but usefulness trailed 4.03 to 4.16 and feasibility trailed 4.09 to 4.19.

On mitt, plain covered wildcard listeners and repeat cleanup. On cachetools it described how to delete keys safely during a scan. On log.c, tracking log sites caught noisy loops even when messages interleaved. The judge often saw the same core ideas and preferred the one that handled a tricky case.

## 1 · Read before riffing · [scores](r1.json)

Test whether grounding the three ideas in a concrete failure case closes the usefulness gap.

```diff
--- a/skills/microdose/SKILL.md
+++ b/skills/microdose/SKILL.md
@@ -9,0 +10,3 @@
+Before you riff, read the code and a nearby test if you can. Find a case
+the obvious fix would break. Show how each idea handles it.
+
```

Finished 16/16. **53.125%** against plain (7 W, 3 T, 6 L), **75%** against the original (10 W, 4 T, 2 L). Against plain, novelty led 3.50 to 3.31. Usefulness trailed 4.06 to 4.19 and feasibility trailed 3.81 to 4.09.

On json.lua, adding a schema to carry unknown fields duplicated much of what patching already preserved. Plain spent that slot on exact large numbers. On tabwriter, footnotes needed numbering and buffering. Plain kept long fields out of width calculations and printed them intact. On mitt, the judge preferred a leak check to another way of removing a listener.

## 2 · Give each idea its own payoff · [scores](r2.json)

Test whether discarding expensive duplicates makes all three slots useful.

```diff
--- a/skills/microdose/SKILL.md
+++ b/skills/microdose/SKILL.md
@@ -10,3 +10,5 @@
 1. Give each idea one line. Change the mechanism or where the
    work happens. Three spellings of "add a cache" count as one.
+   Ask what each buys the user that the other two miss. If it takes
+   extra plumbing for the same payoff, scrap it and try again.
 2. Pick a temporary constraint at random and bend one idea around it.
```

Finished 16/16. **53.125%** against plain (5 W, 7 T, 4 L), **59.375%** against the original (8 W, 3 T, 5 L). Against plain, usefulness tied at 4.09, novelty was 3.31 to 3.28 and feasibility was 4.16 to 4.03.

Both log.c blocks went to plain. The judge liked explicit buffer bounds and keeping file logs complete. For ruby-progressbar, estimating time left from throughput including retries beat adding display fields. Seven tied pairs left little separation. This was the second round without a gain against plain.

## Replication · [scores](replication.json) · [votes](replication.tsv)

The exact round 1 diff above faced the original again. It finished 48/48 and scored **73.96%** head-to-head (28 W, 15 T, 5 L). Against the same plain triples, round 1 scored **55.21%** (19 W, 15 T, 14 L) and the original scored **28.13%** (5 W, 17 T, 26 L). [The replication rule](RESULTS.md#decision-rule) accepted round 1 on dev. Round 2 remains rejected.
