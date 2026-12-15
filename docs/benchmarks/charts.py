"""Render the benchmark charts from the eval summaries: python docs/benchmarks/charts.py --chrome PATH"""
import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import tempfile
from html import escape
from itertools import combinations
from pathlib import Path
from statistics import mean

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


def load(path):
    return json.loads((ROOT / path).read_text())


def text(x, y, body, size=28, fill=TEXT, weight=400, anchor="start", spacing=0):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{spacing}">{escape(str(body))}</text>')


def pill(x, y, label, color, width=None, dashed=False, anchor="start"):
    width = width or len(label) * 17 + 40
    if anchor == "end":
        x -= width
    dash = ' stroke-dasharray="7 6"' if dashed else ""
    opacity = 0 if dashed else .16
    return (f'<rect x="{x}" y="{y - 22}" width="{width}" height="44" rx="22" fill="{color}" '
            f'fill-opacity="{opacity}" stroke="{color}" stroke-width="2"{dash}/>'
            + text(x + width / 2, y + 8, label, 22, color, 700, "middle", 1.5))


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


def why(coding, run):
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
    words = [set(re.findall("[a-z0-9]+", (i["idea"]["title"] + " " + i["idea"]["pitch"]).lower()))
             for i in run["ideas"][:3]]
    fixed = mean(1 - len(a & b) / len(a | b) for a, b in combinations(words, 2))
    body.append(f'<circle cx="{at(fixed):.1f}" cy="534" r="11" fill="none" stroke="{TRIP}" stroke-width="3" '
                f'stroke-dasharray="5 4"/>')
    body.append(text(at(fixed) - 22, 544, f"after the fix, one run, not a result: {fixed:.2f}", 27, MUTED,
                     anchor="end"))
    return frame("It lost on repetition, not novelty.",
                 f"Medians over the same {verdicts} verdicts. One trick, pitched three ways.",
                 f"n = {lists} lists per arm, trip's judged {verdicts // lists} times each · no per-list spread published "
                 "· evals/coding",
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


def scoreboard(coding, creativity):
    judge = coding["judge"]["against_trip"]
    lost = sum(c.get("win", 0) for c in judge.values())
    total = sum(sum(c.values()) for c in judge.values())
    builds = coding["builds"]
    built = [f'{builds[arm]["passed"]}/{builds[arm]["attempts"]}' for arm in ("trip", "plain")]
    guard = coding["guardrail"]["stats"]

    def versus(test, digits):
        data = creativity[test]
        ran = data["plain-xN"]
        spread = (f'spread {data["noise_floor"]:.{digits}f} · n={ran["n"]}' if not ran["failures"]
                  else f'baseline n={ran["n"]} of {len(ran["runs"])}')
        return (*VERDICTS[data["vs_plain-xN"]["verdict"]],
                f'{data["trip"]["median"]:.{digits}f} v {ran["median"]:.{digits}f} · {spread}')

    rows = [
        ("LOST" if lost > total - lost else "WON", BAD if lost > total - lost else GOOD, "Coding ideas",
         f"{total - lost} of {total} blind picks went to trip"),
        ("TIE" if built[0] == built[1] else "SPLIT", MUTED, "First idea builds",
         f'{built[0]} v {built[1]} · n={builds["trip"]["attempts"]}, too few'),
        ("NO BASELINE", MUTED, "Sitter fact-check",
         f'flagged {guard["caught"]["total"]} of {guard["false"]["total"]} false premises · '
         f'{guard["leaked"]["total"]} kept'),
        (*versus("aut", 3)[:2], "AUT originality", versus("aut", 3)[2]),
        (*versus("dat", 2)[:2], "DAT", versus("dat", 2)[2]),
        (*versus("noveltybench", 2)[:2], "NoveltyBench", versus("noveltybench", 2)[2]),
        ("COMING NEXT", FAINT, "Dose 1 / 3 / 5 / adaptive", "still running · no numbers yet"),
    ]
    body = []
    for index, (label, color, name, detail) in enumerate(rows):
        y = 232 + index * 58
        pending = label == "COMING NEXT"
        if index:
            body.append(f'<line x1="{LEFT}" y1="{y - 29}" x2="{RIGHT}" y2="{y - 29}" stroke="{LINE}"/>')
        body.append(pill(LEFT, y, label, color, 262, dashed=pending))
        body.append(text(LEFT + 286, y + 10, name, 29, FAINT if pending else TEXT, 600))
        body.append(text(RIGHT, y + 10, detail, 26, FAINT if pending else MUTED, anchor="end"))
    return frame("Real evals. Trip lost the big one.",
                 "Trip first, baseline second. Spread = gap between repeat plain runs.",
                 "Raw outputs and method: evals/coding and evals/creativity",
                 body)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", default=os.environ.get("CHROME") or shutil.which("chrome-headless-shell")
                        or shutil.which("chromium") or shutil.which("google-chrome"))
    chrome = parser.parse_args().chrome
    if not chrome:
        parser.error("pass --chrome or set CHROME to a headless-capable Chrome")
    coding = load("evals/coding/results/summary.json")
    creativity = load("evals/creativity/results/summary.json")
    run = load("swarm/examples/runs/loop-schedule/trip-report.json")
    charts = {
        "scoreboard": scoreboard(coding, creativity),
        "coding-head-to-head": head_to_head(coding),
        "why-it-lost": why(coding, run),
        "aut-originality": originality(creativity),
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
