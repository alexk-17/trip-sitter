import argparse
import asyncio
import json
import math
from functools import partial
from pathlib import Path

from .backends import invoke
from .pipeline import run


def markdown(report):
    lines = ["# Trip report", "", report["problem"], ""]
    if "stopped_at" in report:
        lines += [f"**Partial trip** — time ran out during {report['stopped_at']}.", ""]
    if "brief" in report:
        brief = report["brief"]
        lines += ["## Set & setting", "", brief["goal"], "", brief["constraints"],
                  "", f"**Success** — {brief['success']}", ""]

    for verdict, heading in [("keeper", "Keepers"), ("wildcard", "Wildcard"),
                             ("kill", "Graveyard"), (None, "Still in orbit")]:
        cards = [c for c in report["ideas"] if c.get("decision", {}).get("verdict") == verdict]
        if not cards and verdict is None:
            continue
        lines += [f"## {heading}", ""]
        for index, card in enumerate(cards, 1):
            idea = card["idea"]
            label = f"{index}. " if verdict == "keeper" else ""
            lines += [f"### {label}{idea['title']} · {card['operator']}", "", idea["pitch"], ""]
            if "decision" in card:
                d = card["decision"]
                lines += [f"**{d['reason']}**", "",
                          f"Novelty {d['novelty']} · Usefulness {d['usefulness']} · Feasibility {d['feasibility']}",
                          "", f"`{d['file']}` — {d['grounding']}", ""]
            if "critique" in card:
                risk = card["critique"]
                lines += [f"**Bad trip** — {risk['failure']}", "",
                          f"**Cheap check** — {risk['check']}", ""]
        if not cards:
            lines += ["None yet." if "stopped_at" in report else "Everybody lived.", ""]

    lines += ["## Integration", ""]
    if "integration" in report:
        plan = report["integration"]
        lines += [f"**Try to disprove {report['ideas'][0]['idea']['title']}**", "",
                  plan["experiment"], "", f"**First step** — {plan['first_step']}", ""]
    else:
        lines += ["Time ran out before the experiment.", ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Hallucinate. Make shit up. Keep one agent sober.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("problem", nargs="?")
    source.add_argument("--brief", type=Path, help="read the problem from a UTF-8 file")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--explorers", type=int, choices=range(1, 9), default=4)
    parser.add_argument("--backend", choices=["claude", "codex"], default="codex")
    parser.add_argument("--budget-seconds", type=float, default=300)
    parser.add_argument("--out", type=Path, default=Path("trip-out"))
    args = parser.parse_args(argv)
    if not args.repo.is_dir():
        parser.error("--repo needs an existing directory")
    if not math.isfinite(args.budget_seconds) or args.budget_seconds <= 0:
        parser.error("--budget-seconds must be positive and finite")

    try:
        problem = args.brief.read_text(encoding="utf-8") if args.brief else args.problem
        if not problem.strip():
            parser.error("give the swarm a non-empty problem")
        report = asyncio.run(run(problem.strip(), args.repo, args.explorers,
                                 partial(invoke, args.backend), args.budget_seconds))
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "trip-report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (args.out / "trip-report.md").write_text(markdown(report), encoding="utf-8")
    except (ValueError, OSError) as error:
        parser.exit(1, f"trip: {error}\n")
    if report["status"] == "partial":
        parser.exit(1, f"Timed out during {report['stopped_at']}. Partial report in {args.out}\n")
    print(args.out / "trip-report.md")
