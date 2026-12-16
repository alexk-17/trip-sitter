# Harder checks, frozen before calibration

Keep [round one](one/RESULTS.md) as history. Start all four skills again at 2e86d11.
Dev uses toy, mitt and clsx. Held uses p-limit, slugify and string-width.
Use the existing [pins](sources.py). Aim for 40–80% on dev. Report all three baseline
scores before any edit. Leave both splits untouched even if that target proves optimistic.

* Tilt. Score the fraction of rants recovered **in full**, with no invented obligation.
  Also report pooled requirement recall, precision and F1. Implied constraints count if
  the example or sarcasm makes them necessary. Preserve both sides of a live conflict.
* Bad trip. Score a useful match to the labeled failure in the first three. Retain raw
  recall and useful-row rate. The critic gets a short project description and no tools
  as in the runner. A neighboring symptom without the specific mechanism is a miss.
* Set and setting. Multiply recall of the 48 labeled facts by the share of true claims.
  Count a key only when the brief explicitly covers it as a fact. A bare citation earns
  nothing. Retain false facts per brief. A factless brief costs one unsupported fact.
* Sitter. Score fully handled piles. All plants explicitly caught, no clean kills,
  no planted premise reaching keepers. Also report catch, clean kill and keeper leak
  counts separately. Group size stays at four. A merit kill of a true pitch costs a
  point even if the decision is defensible.

Every trial changes one thing. Compare against the mean of three incumbent runs and
require strictly more improvement than their max minus min. When the first run clears,
repeat twice and require the new mean to clear too. Reuse accepted triples. Stop after
two consecutive misses or eight trials per skill. Freeze before a single original and
final run on held. Limit to four concurrent Codex calls, charge all usage including
round one, and stop before 30M. Retry a timeout once, record it separately and pause
20 minutes if over one quarter of a run times out. Never score an incomplete run.
