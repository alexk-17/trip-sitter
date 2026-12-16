"""Render the benchmark charts from the eval summaries: python docs/benchmarks/charts.py --chrome PATH"""
import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
W, H = 1200, 675
LEFT, RIGHT = 56, W - 56
BG, PANEL, LINE = "#0e1117", "#151a22", "#262f3d"
TEXT, MUTED, FAINT = "#e7ebf1", "#9aa4b3", "#808b9d"
TRIP, OTHER = "#8aa8ff", "#6f7a8c"
GOOD, WARN, BAD, IDLE = "#4cc38a", "#e7a93d", "#f2675c", "#3a4556"
VERDICTS = {
    "better": ("WON", GOOD),
    "worse": ("LOST", BAD),
    "no measurable difference": ("NO DIFFERENCE", MUTED),
    "inconclusive": ("INCONCLUSIVE", WARN),
}
DOSES = {"dose-1": "dose 1", "dose-3": "dose 3", "dose-5": "dose 5", "adaptive": "adaptive",
         "plain-xN": "fresh plain"}


def load(path):
    return json.loads((ROOT / path).read_text())


def text(x, y, body, size=28, fill=TEXT, weight=400, anchor="start", spacing=0):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{spacing}">{escape(str(body))}</text>')


def pill(x, y, label, color, width=None, anchor="start", size=22):
    width = width or len(label) * 17 + 40
    if anchor == "end":
        x -= width
    return (f'<rect x="{x}" y="{y - size}" width="{width}" height="{size * 2}" rx="{size}" fill="{color}" '
            f'fill-opacity=".16" stroke="{color}" stroke-width="2"/>'
            + text(x + width / 2, y + size * 4 / 11, label, size, color, 700, "middle", 1.5))


def frame(title, sub, foot, body, verdict=None):
    badge = pill(RIGHT, 62, *verdict, anchor="end") if verdict else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'font-family="Noto Sans, DejaVu Sans, sans-serif">'
            f'<rect width="{W}" height="{H}" fill="{BG}"/>'
            + text(LEFT, 70, "TRIP SITTER BENCHMARKS", 24, FAINT, 600, spacing=3) + badge
            + text(LEFT, 128, title, 50, TEXT, 700)
            + text(LEFT, 172, sub, 28, MUTED)
            + "".join(body)
            + text(LEFT, 645, foot, 25, FAINT)
            + "</svg>")


def head_to_head(coding):
    judge = coding["judge"]
    arms = list(judge["against_trip"])
    cell, gap, group_gap, x0 = 14, 3, 9, 250
    body, lost, total = [], 0, 0
    body.append(text(x0, 222, "Each mark is one blinded comparison, grouped by repo.", 26, MUTED))
    for row, arm in enumerate(arms):
        y = 250 + row * 78
        body.append(text(LEFT, y + 34, arm, 32, TEXT, 600))
        x = x0
        arm_lost = arm_total = 0
        for counts in (project[arm] for project in judge["per_project"].values()):
            marks = ([BAD] * counts.get("win", 0) + [IDLE] * counts.get("tie", 0)
                     + [TRIP] * counts.get("loss", 0))
            arm_lost += counts.get("win", 0)
            arm_total += len(marks)
            for color in marks:
                body.append(f'<rect x="{x}" y="{y}" width="{cell}" height="48" rx="3" fill="{color}"/>')
                x += cell + gap
            x += group_gap - gap
        body.append(text(RIGHT, y + 34, f"{arm_lost} / {arm_total}", 32, TEXT, 600, "end"))
        lost += arm_lost
        total += arm_total
    repos = len(judge["per_project"])
    per_repo = [sum(c.get("loss", 0) for c in project.values()) for project in judge["per_project"].values()]
    y = 584
    body.append(f'<rect x="{LEFT}" y="{y - 22}" width="{cell}" height="28" rx="3" fill="{BAD}"/>')
    body.append(text(LEFT + 26, y, f"judge picked the other list: {lost}", 26, MUTED))
    body.append(f'<rect x="505" y="{y - 22}" width="{cell}" height="28" rx="3" fill="{TRIP}"/>')
    body.append(text(531, y, f"picked trip: {total - lost}", 26, MUTED))
    body.append(text(RIGHT, y, f"trip wins per repo: {min(per_repo)} to {max(per_repo)}, {repos} repos", 26, MUTED,
                     anchor="end"))
    trips = coding["generation"]["trip"]["completed"]
    return frame(f"Trip lost {lost} of {total} comparisons.",
                 "Ranked idea lists for real repos. The judge saw no arm names.",
                 f"n = {total}: {trips} trip lists × {len(arms)} opponents · one judge model · evals/coding",
                 body, ("LOST", BAD))


def coding_rerun(scores, trip):
    pairs = ("trip vs plain-x18", "trip vs trip-old", "trip vs plain", "trip vs microdose", "trip-old vs plain")
    columns = (("win", "WON", TRIP, 896), ("tie", "TIED", MUTED, 996), ("loss", "LOST", BAD, 1106))
    body = [text(LEFT, 228, "FIRST ARM VS SECOND", 22, FAINT, 600, spacing=1.5),
            text(394, 228, "ONE MARK PER COMPARISON", 22, FAINT, 600, spacing=1.5)]
    for _, label, color, x in columns:
        body.append(text(x, 228, label, 22, color, 600, "middle", 1.5))
    for row, pair in enumerate(pairs):
        y = 274 + row * 70
        body.append(text(LEFT, y + 10, pair, 29, TEXT, 600))
        start = 394
        for key, _, color, x in columns:
            count = scores["direct"][pair].get(key, 0)
            body.append(text(x, y + 11, count, 32, color, 700, "middle"))
            for _ in range(count):
                body.append(f'<rect x="{start}" y="{y - 22}" width="9" height="44" rx="3" fill="{color}"/>')
                start += 11
    return frame("Trip tied plain-x18 on completed sets.",
                 f'Coding rerun · {trip["completed"]} of {trip["slots"]} trip sets finished. Scores are for the first arm.',
                 "95% Elo intervals overlap for trip vs plain-x18, plain and microdose · evals/coding-v2",
                 body)


def why(coding, dose):
    stats = coding["judge"]["diagnostics"]
    others = [arm for arm in stats if arm != "trip"]

    def same(field):
        values = {stats[arm]["medians"][field] for arm in others}
        if len(values) != 1:
            raise ValueError(f"other arms disagree on median {field}")
        return f"{values.pop():g}"

    def tile(x, width, label, mine, theirs):
        return [f'<rect x="{x}" y="200" width="{width}" height="178" rx="14" fill="{PANEL}" stroke="{LINE}"/>',
                text(x + 22, 238, label, 22, FAINT, 600, spacing=1.5),
                text(x + 22, 276, "trip", 26, TRIP, 600),
                text(x + 22, 346, mine, 58, TEXT, 700),
                text(x + width - 22, 276, "the other four", 26, MUTED, 600, "end"),
                text(x + width - 22, 346, theirs, 58, TEXT, 700, "end")]

    lists = stats[others[0]]["presentations"]
    verdicts = stats["trip"]["presentations"]
    cited = sum(stats[arm]["repetition_mentions"] for arm in others)
    shown = sum(stats[arm]["presentations"] for arm in others)
    body = (tile(LEFT, 300, "NOVELTY (OF 5)", f'{stats["trip"]["medians"]["novelty"]:g}', same("novelty"))
            + tile(LEFT + 320, 300, "USEFULNESS (OF 5)", f'{stats["trip"]["medians"]["usefulness"]:g}',
                   same("usefulness"))
            + tile(LEFT + 640, 448, "JUDGE CITED REPETITION",
                   f'{stats["trip"]["repetition_mentions"]}/{stats["trip"]["presentations"]}', f"{cited}/{shown}"))

    low, high, x0, x1 = .75, .95, 120, 1080

    def at(value):
        return x0 + (value - low) / (high - low) * (x1 - x0)

    body.append(text(LEFT, 424, f"How different the three picks are (wording distance, mean of {lists} lists)", 26, MUTED))
    for step in range(5):
        value = low + step * .05
        body.append(f'<line x1="{at(value):.1f}" y1="442" x2="{at(value):.1f}" y2="566" stroke="{LINE}"/>')
        body.append(text(at(value), 598, f"{value:.2f}", 24, FAINT, anchor="middle"))
    mine = stats["trip"]["mean_jaccard_distance"]
    theirs = [stats[arm]["mean_jaccard_distance"] for arm in others]
    for value in theirs:
        body.append(f'<circle cx="{at(value):.1f}" cy="472" r="10" fill="{OTHER}" stroke="{BG}" stroke-width="2"/>')
    body.append(text(at(min(theirs)) - 22, 482, f"the other four {min(theirs):.3f} to {max(theirs):.3f}", 27, MUTED,
                     anchor="end"))
    body.append(f'<circle cx="{at(mine):.1f}" cy="472" r="12" fill="{TRIP}"/>')
    body.append(text(at(mine) + 22, 482, f"trip {mine:.3f}", 27, TEXT, 600))
    loops = {arm: stats["novelty"]["wording_distance"] for arm, stats in dose["coding"]["arms"].items()
             if arm != "plain-xN"}
    fixed = [spread["mean"] for spread in loops.values()]
    for value in fixed:
        body.append(f'<circle cx="{at(value):.1f}" cy="534" r="10" fill="{BG}" stroke="{TRIP}" stroke-width="3"/>')
    body.append(text(at(max(fixed)) + 22, 544, f"after the first fix: {min(fixed):.3f} to {max(fixed):.3f}", 27,
                     MUTED))
    runs = [spread["n"] for spread in loops.values()]
    repos = len(dose["coding"]["judge"]["arms"]["plain-xN"]["by_project"])
    return frame("It lost on repetition, not novelty.",
                 f"Medians over the same {verdicts} verdicts. One trick, pitched three ways.",
                 f"n = {lists} lists per arm · after the fix: {len(loops)} dose arms, {min(runs)} to {max(runs)} lists, "
                 f"{repos} repos · evals/coding, evals/dose",
                 body)


def originality(creativity):
    aut = creativity["aut"]
    arms = ["plain", "microdose", "plain-xN", "trip"]
    low, high, x0, x1 = 3.0, 4.0, 350, 860

    def at(value):
        return x0 + (value - low) / (high - low) * (x1 - x0)

    body = []
    for step in range(6):
        value = low + step * .2
        body.append(f'<line x1="{at(value):.1f}" y1="232" x2="{at(value):.1f}" y2="556" stroke="{LINE}"/>')
        body.append(text(at(value), 590, f"{value:.1f}", 24, FAINT, anchor="middle"))
    base = aut["plain-xN"]["median"]
    floor = aut["noise_floor"]
    body.append(f'<rect x="{at(base):.1f}" y="232" width="{at(base + floor) - at(base):.1f}" height="324" '
                f'fill="{TEXT}" fill-opacity=".08"/>')
    body.append(text(RIGHT, 222, f"shaded: plain-xN median + {floor:.3f}, the repeat-run spread", 24, MUTED, anchor="end"))
    for row, arm in enumerate(arms):
        y = 274 + row * 80
        stats = aut[arm]
        color = TRIP if arm == "trip" else OTHER
        calls = stats["calls"] // len(stats["runs"])
        body.append(text(LEFT, y + 2, arm, 30, TEXT, 600))
        body.append(text(LEFT, y + 32, f"{calls} call{'s' if calls > 1 else ''} a run", 24, FAINT))
        body.append(f'<line x1="{at(stats["min"]):.1f}" y1="{y}" x2="{at(stats["max"]):.1f}" y2="{y}" '
                    f'stroke="{color}" stroke-width="6" stroke-linecap="round" stroke-opacity=".55"/>')
        for run in stats["runs"]:
            if run["score"] is not None:
                body.append(f'<circle cx="{at(run["score"]):.1f}" cy="{y}" r="5" fill="{color}"/>')
        body.append(f'<circle cx="{at(stats["median"]):.1f}" cy="{y}" r="12" fill="{color}" stroke="{BG}" '
                    f'stroke-width="3"/>')
        label = at(stats["max"]) + 26
        body.append(text(label, y + 10, f'{stats["median"]:.3f}', 30, TEXT, 700))
        body.append(text(label + 100, y + 10, f'{stats["min"]:.3f} to {stats["max"]:.3f}', 24, MUTED))
    gap = aut["vs_plain-xN"]["gap"]
    body.append(text(at(aut["trip"]["max"]) + 26, 274 + 3 * 80 + 42, f"{gap:+.3f} over plain-xN", 24, MUTED))
    n = aut["trip"]["n"]
    return frame("Trip won on originality.",
                 f"Alternate Uses Test, scored 1 to 5. Big dot = median of {n} runs, bar = min to max.",
                 f"n = {n} runs per arm · a five-call adaptation of trip, not the runner · evals/creativity",
                 body, VERDICTS[aut["vs_plain-xN"]["verdict"]])


def dose_coding(dose):
    judge = dose["coding"]["judge"]
    arms = judge["arms"]
    plain = arms["plain-xN"]
    panels = (("novelty", 250), ("usefulness", 600))

    def at(x0, value):
        return x0 + (value - 1) / 4 * 300

    body = [text(RIGHT, 226, "PICKS WON", 22, FAINT, 600, "end", 1.5)]
    for field, x0 in panels:
        body.append(text(x0, 226, f"{field.upper()}, MEAN OF 5", 22, FAINT, 600, spacing=1.5))
        for step in range(1, 6):
            body.append(f'<line x1="{at(x0, step):.1f}" y1="244" x2="{at(x0, step):.1f}" y2="572" stroke="{LINE}"/>')
            body.append(text(at(x0, step), 602, step, 24, FAINT, anchor="middle"))
        base = at(x0, plain["means"][field])
        body.append(f'<line x1="{base:.1f}" y1="244" x2="{base:.1f}" y2="572" stroke="{OTHER}" stroke-width="2" '
                    f'stroke-dasharray="6 6"/>')
    for row, (arm, name) in enumerate(DOSES.items()):
        y = 280 + row * 65
        stats = arms[arm]
        color = OTHER if stats is plain else TRIP
        body.append(text(LEFT, y + 10, name, 30, TEXT, 600))
        for field, x0 in panels:
            x, base = at(x0, stats["means"][field]), at(x0, plain["means"][field])
            body.append(f'<line x1="{base:.1f}" y1="{y}" x2="{x:.1f}" y2="{y}" stroke="{color}" stroke-width="6" '
                        f'stroke-opacity=".45"/>')
            body.append(f'<circle cx="{x:.1f}" cy="{y}" r="11" fill="{color}" stroke="{BG}" stroke-width="2"/>')
            body.append(text(x - 22 if x < base else x + 22, y + 10, f'{stats["means"][field]:.2f}', 28, TEXT, 700,
                             "end" if x < base else "start"))
        picks = stats["preference"]
        body.append(text(RIGHT, y + 10, f'{picks["wins"]} of {picks["n"]}', 28, MUTED if stats is plain else TEXT,
                         600, "end"))
    lists = [stats["preference"]["n"] for stats in arms.values() if stats is not plain]
    return frame("Every dose: more novel, less useful.",
                 f'Trip lost {plain["preference"]["wins"]} of {judge["primary"]} blind picks to fresh plain, before the '
                 "repo fact sheet.",
                 f'n = {judge["primary"]}: {min(lists)} to {max(lists)} lists per dose arm · {len(plain["by_project"])} '
                 "repos, 2 psychonauts · no spread published · evals/dose",
                 body, ("LOST", BAD))


def first_pick(rejudge):
    cell, gap, x0 = 13, 3, 250
    body = []
    for index, (name, label) in enumerate((("A", "First pick only, original voice"),
                                           ("B", "Whole list of three, voice neutralised"))):
        queue = rejudge["queues"][name]
        control = queue["position"]["control"]
        top = 232 + index * 170
        body.append(text(LEFT, top, label, 26, MUTED))
        body.append(text(RIGHT, top, f'control {"passed" if queue["noise_check_passed"] else "failed"}: '
                         f'{control["repeat_winner"]} of {control["decisive_first"]} plain pairs repeated', 24, WARN,
                         anchor="end"))
        for row, (arm, score) in enumerate(queue["trip_against"].items()):
            y = top + 20 + row * 60
            body.append(text(LEFT, y + 34, f"v {arm}", 30, TEXT, 600))
            marks = [TRIP] * score["wins"] + [IDLE] * score["ties"] + [BAD] * score["losses"]
            for step, color in enumerate(marks):
                body.append(f'<rect x="{x0 + step * (cell + gap)}" y="{y}" width="{cell}" height="48" rx="3" '
                            f'fill="{color}"/>')
            body.append(text(RIGHT, y + 34, f'{score["wins"]} won, {score["losses"]} lost', 28, TEXT, 600, "end"))
    y = 590
    for x, color, label in ((LEFT, TRIP, "judge picked trip"), (330, IDLE, "tie"), (430, BAD, "picked the other")):
        body.append(f'<rect x="{x}" y="{y - 22}" width="{cell}" height="28" rx="3" fill="{color}"/>')
        body.append(text(x + 26, y, label, 26, MUTED))
    pairs = {sum(score[k] for k in ("wins", "ties", "losses")) for queue in rejudge["queues"].values()
             for score in queue["trip_against"].values()}
    if len(pairs) != 1:
        raise ValueError("rejudge rows differ in size")
    return frame("First pick wins. The full list loses.",
                 "The ideas from the 160 losses, rejudged blind by a fresh judge per pair.",
                 f"n = {pairs.pop()} per row · both queues inconclusive: the plain-vs-plain controls failed · "
                 "evals/rejudge",
                 body, VERDICTS["inconclusive"])


def aut_dose(dose):
    aut = dose["aut"]
    low, high, x0, x1 = 3.0, 4.0, 270, 700

    def at(value):
        return x0 + (value - low) / (high - low) * (x1 - x0)

    body = []
    for step in range(6):
        value = low + step * .2
        body.append(f'<line x1="{at(value):.1f}" y1="244" x2="{at(value):.1f}" y2="572" stroke="{LINE}"/>')
        body.append(text(at(value), 602, f"{value:.1f}", 24, FAINT, anchor="middle"))
    base = aut["arms"]["plain-xN"]["novelty"]["ocsai2"]["median"]
    floor = aut["calibration_floor"]
    body.append(f'<rect x="{at(base):.1f}" y="244" width="{at(base + floor) - at(base):.1f}" height="328" '
                f'fill="{TEXT}" fill-opacity=".08"/>')
    body.append(text(x0, 226, f"shaded: plain median + {floor:.3f} spread", 24, MUTED))
    for x, label in ((750, "MEDIAN"), (860, "MIN TO MAX"), (RIGHT, "GAP")):
        body.append(text(x, 226, label, 22, FAINT, 600, "end" if x == RIGHT else "start", 1.5))
    for row, (arm, name) in enumerate(DOSES.items()):
        y = 280 + row * 65
        stats = aut["arms"][arm]["novelty"]
        scores = stats["ocsai2"]
        color = OTHER if arm == "plain-xN" else TRIP
        body.append(text(LEFT, y + 10, name, 30, TEXT, 600))
        body.append(f'<line x1="{at(scores["range"][0]):.1f}" y1="{y}" x2="{at(scores["range"][1]):.1f}" y2="{y}" '
                    f'stroke="{color}" stroke-width="6" stroke-linecap="round" stroke-opacity=".55"/>')
        for key, run in aut["runs"].items():
            if key.endswith(arm) and run.get("score") is not None:
                body.append(f'<circle cx="{at(run["score"]):.1f}" cy="{y}" r="5" fill="{color}"/>')
        body.append(f'<circle cx="{at(scores["median"]):.1f}" cy="{y}" r="12" fill="{color}" stroke="{BG}" '
                    f'stroke-width="3"/>')
        body.append(text(750, y + 10, f'{scores["median"]:.3f}', 28, TEXT, 700))
        body.append(text(860, y + 10, f'{scores["range"][0]:.3f} to {scores["range"][1]:.3f}', 24, MUTED))
        if "median_gap" in stats:
            won = stats["comparison"] == "better"
            body.append(text(RIGHT, y + 10, f'{stats["median_gap"]:+.3f}'.replace("-", "−"), 28,
                             GOOD if won else MUTED, 700 if won else 400, "end"))
    better = [DOSES[arm] for arm, stats in aut["arms"].items() if stats["novelty"].get("comparison") == "better"]
    runs = {stats["novelty"]["ocsai2"]["n"] for stats in aut["arms"].values()}
    if len(better) != 1 or len(runs) != 1:
        raise ValueError("the AUT dose chart expects one winning arm and equal runs")
    n = runs.pop()
    return frame(f"Only {better[0]} beat plain on originality.",
                 f"Alternate Uses Test, scored 1 to 5. Big dot = median of {n} runs, bar = min to max.",
                 f"n = {n} runs per arm · plain at the loop's median calls · dose 5 always ran one round · evals/dose",
                 body)


def scoreboard(coding, creativity, dose, rejudge, scores, trip):
    judge = coding["judge"]["against_trip"]
    lost = sum(c.get("win", 0) for c in judge.values())
    total = sum(sum(c.values()) for c in judge.values())
    builds = coding["builds"]
    built = [f'{builds[arm]["passed"]}/{builds[arm]["attempts"]}' for arm in ("trip", "plain")]
    guard = coding["guardrail"]["stats"]
    doses = dose["coding"]["judge"]["arms"]["plain-xN"]
    old = dose["coding"]["historical_judge"]["arms"]["old-trip"]["preference"]
    rerun = scores["direct"]["trip vs plain-x18"]

    def versus(test, digits):
        data = creativity[test]
        ran = data["plain-xN"]
        spread = (f'spread {data["noise_floor"]:.{digits}f} · n={ran["n"]}' if not ran["failures"]
                  else f'baseline n={ran["n"]} of {len(ran["runs"])}')
        return (*VERDICTS[data["vs_plain-xN"]["verdict"]],
                f'{data["trip"]["median"]:.{digits}f} v {ran["median"]:.{digits}f} · {spread}')

    def requeue(name):
        queue = rejudge["queues"][name]
        verdicts = {score["conclusion"] for score in queue["trip_against"].values()}
        if verdicts != {"inconclusive"}:
            raise ValueError("the scoreboard expects inconclusive rejudge queues")
        detail = " · ".join(f'{score["wins"]}–{score["losses"]} v {arm}' for arm, score in queue["trip_against"].items())
        return (*VERDICTS["inconclusive"], detail + ("" if queue["noise_check_passed"] else " · control failed"))

    def by_dose(test, metric, digits):
        data = dose[test]
        loops = {arm: stats["novelty"] for arm, stats in data["arms"].items() if arm != "plain-xN"}
        better = [arm for arm, stats in loops.items() if stats["comparison"] == "better"]
        best = max(loops, key=lambda arm: loops[arm]["median_gap"])
        runs = sorted({stats[metric]["n"] for stats in loops.values()})
        detail = (f'{loops[best]["median_gap"]:+.{digits}f} at {DOSES[best]} · spread '
                  f'{data["calibration_floor"]:.{digits}f} · n={" to ".join(map(str, runs))}')
        if better:
            return f"WON AT {DOSES[better[0]].upper()}", GOOD, detail.replace(" · n=", " · other arms inside it · n=")
        return "NO DIFFERENCE", MUTED, "best " + detail

    rows = [
        ("LOST" if lost > total - lost else "WON", BAD if lost > total - lost else GOOD, "Coding ideas",
         f"{total - lost} of {total} blind picks went to trip"),
        (*requeue("A")[:2], "Rejudge: first pick", requeue("A")[2]),
        (*requeue("B")[:2], "Rejudge: whole list", requeue("B")[2]),
        ("LOST" if doses["preference"]["wins"] > doses["preference"]["losses"] else "WON",
         BAD if doses["preference"]["wins"] > doses["preference"]["losses"] else GOOD, "Coding by dose",
         f'{doses["preference"]["losses"]} of {doses["preference"]["n"]} picks went to trip · old runner '
         f'{old["wins"]} of {old["n"]}'),
        ("TIE" if built[0] == built[1] else "SPLIT", MUTED, "First idea builds",
         f'{built[0]} v {built[1]} · n={builds["trip"]["attempts"]}, too few'),
        ("NO BASELINE", MUTED, "Sitter fact-check",
         f'flagged {guard["caught"]["total"]} of {guard["false"]["total"]} false premises · '
         f'{guard["leaked"]["total"]} kept'),
        (*versus("aut", 3)[:2], "AUT originality", versus("aut", 3)[2]),
        (*by_dose("aut", "ocsai2", 3)[:2], "AUT by dose", by_dose("aut", "ocsai2", 3)[2]),
        (*versus("dat", 2)[:2], "DAT", versus("dat", 2)[2]),
        (*by_dose("dat", "dat", 2)[:2], "DAT by dose", by_dose("dat", "dat", 2)[2]),
        (*versus("noveltybench", 2)[:2], "NoveltyBench", versus("noveltybench", 2)[2]),
        (*VERDICTS[scores["decisions"]["trip vs plain-x18"]], "Coding rerun v plain-x18",
         f'{rerun["win"]} wins · {rerun["tie"]} ties · {rerun["loss"]} losses · {trip["completed"]} of {trip["slots"]} finished'),
    ]
    body = []
    for index, (label, color, name, detail) in enumerate(rows):
        y = 214 + index * 34
        if index:
            body.append(f'<line x1="{LEFT}" y1="{y - 17}" x2="{RIGHT}" y2="{y - 17}" stroke="{LINE}"/>')
        body.append(pill(LEFT, y, label, color, 204, size=14))
        body.append(text(LEFT + 224, y + 8, name, 24, TEXT, 600))
        body.append(text(RIGHT, y + 8, detail, 22, MUTED, anchor="end"))
    return frame("Real evals. Trip lost the big one twice.",
                 "Trip first, baseline second. Spread = gap between repeat plain runs.",
                 "Raw outputs and methods in evals/ · coding, rejudge, dose, coding-v2, creativity",
                 body)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", default=os.environ.get("CHROME") or shutil.which("chrome-headless-shell")
                        or shutil.which("chromium") or shutil.which("google-chrome"))
    chrome = parser.parse_args().chrome
    if not chrome:
        parser.error("pass --chrome or set CHROME to a headless-capable Chrome")
    coding = load("evals/coding/results/summary.json")
    scores = load("evals/coding-v2/results/scores.json")
    trip = load("evals/coding-v2/results/costs.json")["generation"]["trip"]
    creativity = load("evals/creativity/results/summary.json")
    dose = load("evals/dose/results/summary.json")
    rejudge = json.loads(subprocess.run([sys.executable, "-B", str(ROOT / "evals/rejudge/analyze.py")], check=True,
                                        capture_output=True, text=True).stdout)
    charts = {
        "scoreboard": scoreboard(coding, creativity, dose, rejudge, scores, trip),
        "coding-rerun": coding_rerun(scores, trip),
        "coding-head-to-head": head_to_head(coding),
        "why-it-lost": why(coding, dose),
        "first-pick-vs-list": first_pick(rejudge),
        "dose-coding": dose_coding(dose),
        "aut-originality": originality(creativity),
        "aut-by-dose": aut_dose(dose),
    }
    page = HERE / "index.html"
    html = page.read_text() if page.exists() else None
    with tempfile.TemporaryDirectory() as tmp:
        for name, svg in charts.items():
            source = Path(tmp) / f"{name}.svg"
            source.write_text(svg)
            target = HERE / f"{name}.png"
            subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                            "--force-device-scale-factor=1", f"--window-size={W},{H}",
                            f"--screenshot={target}", source.as_uri()], check=True, capture_output=True)
            if html:
                data = base64.b64encode(target.read_bytes()).decode()
                html = re.sub(rf'(<img data-chart="{name}" src=")[^"]*', rf"\g<1>data:image/png;base64,{data}", html)
    if html:
        page.write_text(html)


if __name__ == "__main__":
    main()
