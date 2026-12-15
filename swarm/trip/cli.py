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

        if "fact_sheet" in brief:
            lines += ["**Repo facts**", ""]
            lines += [f"- `{row['file']}` — {row['fact']}" for row in brief["fact_sheet"]] + [""]

    all_cards = report["ideas"] + report.get("graveyard", [])
    if "wildcard" in report:
        all_cards.append(report["wildcard"])
    if "dose_paths" in report:
        if "brief" in report:
            lines += ["**Boundaries**", ""] + [f"- {b}" for b in brief["boundaries"]] + [""]
        lines += ["## Sitter loop", "",
                  f"Rounds used {report['rounds_used']} · {report['dose_mode']} dose · "
                  f"stopped at {report['stop_reason'].replace('_', ' ')}", ""]
        for name, steps in report["dose_paths"].items():
            path = " → ".join(str(step["dose"]) for step in steps)
            lines += [f"**{name}** · {path or 'waiting'}", ""]
            for step in steps:
                lines.append(f"- Round {step['round']} · {step.get('steer', 'awaiting check')}")
            lines.append("")
        lines += [f"**Bad trips caught** · {len(report['bad_trips'])}", ""]
        for card in all_cards:
            if card["id"] in report["bad_trips"]:
                lines += [f"- Round {card['round']} · {card['idea']['title']} — {card['check']['crossing']}"]
        if report["bad_trips"]:
            lines.append("")

        originals = [c for c in all_cards if "plain_title" in c.get("decision", {})]
        if originals:
            lines += ["**Original keeper pitches**", ""]
            for card in sorted(originals, key=lambda c: c["id"]):
                idea = card["idea"]
                lines += [f"- Round {card['round']} · Pitch #{card['id']} · {card['operator']} · "
                          f"{idea['title']} — {idea['pitch']}"]
            lines.append("")

    for verdict, heading in [("keeper", "Keepers"), ("wildcard", "Wildcard"),
                             ("kill", "Graveyard"), (None, "Still in orbit")]:
        cards = [c for c in all_cards if c.get("decision", {}).get("verdict") == verdict]
        if not cards and verdict is None:
            continue
        lines += [f"## {heading}", ""]
        for index, card in enumerate(cards, 1):
            idea = card["idea"]
            decision = card.get("decision", {})
            if verdict == "keeper" and "plain_title" in decision:
                lines += [f"### {index}. {decision['plain_title']}", "", decision["plain_summary"], "",
                          f"Pitch #{card['id']} · Novelty {decision['novelty']} · "
                          f"Usefulness {decision['usefulness']} · Feasibility {decision['feasibility']}",
                          "", f"`{decision['file']}` — {decision['grounding']}", "",
                          f"**Risk** — {card['critique']['failure']}", ""]
                continue
            label = f"{index}. " if verdict == "keeper" else ""
            lines += [f"### {label}{idea['title']} · {card['operator']}", "", idea["pitch"], ""]
            if "round" in card:
                label = f"Round {card['round']}"
                if "graveyard" in report:
                    label += f" · Pitch #{card['id']}"
                if "check" in card:
                    check = card["check"]
                    if "decision" not in card or any(
                        check[k] != card["decision"][k] for k in ("novelty", "usefulness")
                    ):
                        label += f" · Initial novelty {check['novelty']} · Initial usefulness {check['usefulness']}"
                lines += [label, ""]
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
            empty = "Everybody lived." if verdict == "kill" else "None survived."
            lines += ["None yet." if "stopped_at" in report else empty, ""]

    lines += ["## Integration", ""]
    if "integration" in report:
        plan = report["integration"]
        winner = report["ideas"][0]
        title = winner["decision"].get("plain_title", winner["idea"]["title"])
        lines += [f"**Try to disprove {title}**", "",
                  plan["experiment"], "", f"**First step** — {plan['first_step']}", ""]
    elif report["status"] == "complete":
        lines += ["No keeper survived.", ""]
    else:
        lines += ["Time ran out before the experiment.", ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Hallucinate. Make shit up. Keep one agent sober.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("problem", nargs="?")
    source.add_argument("--brief", type=Path, help="read the problem from a UTF-8 file")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    count = parser.add_mutually_exclusive_group()
    count.add_argument("--psychonauts", type=int, choices=range(1, 9), default=4)
    count.add_argument("--explorers", dest="psychonauts", type=int, choices=range(1, 9),
                       help=argparse.SUPPRESS)
    parser.add_argument("--dose", choices=["adaptive", "1", "2", "3", "4", "5"],
                        default="adaptive", help="adapt from 2 or hold a fixed instruction intensity")
    parser.add_argument("--max-rounds", type=int, choices=range(1, 4), default=3)
    parser.add_argument("--boundary", action="append", default=[], help="hard limit (repeatable)")
    parser.add_argument("--backend", choices=["claude", "codex"], default="codex")
    parser.add_argument("--budget-seconds", type=float, default=300)
    parser.add_argument("--out", type=Path, default=Path("trip-out"))
    args = parser.parse_args(argv)
    if any(not b.strip() or b.splitlines() != [b] for b in args.boundary):
        parser.error("--boundary needs one non-empty line")
    if not args.repo.is_dir():
        parser.error("--repo needs an existing directory")
    if not math.isfinite(args.budget_seconds) or args.budget_seconds <= 0:
        parser.error("--budget-seconds must be positive and finite")

    try:
        problem = args.brief.read_text(encoding="utf-8") if args.brief else args.problem
        if not problem.strip():
            parser.error("give the swarm a non-empty problem")
        report = asyncio.run(run(problem.strip(), args.repo, args.psychonauts,
                                 partial(invoke, args.backend), args.budget_seconds,
                                 dose=args.dose, max_rounds=args.max_rounds,
                                 boundaries=args.boundary))
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "trip-report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (args.out / "trip-report.md").write_text(markdown(report), encoding="utf-8")
    except (ValueError, OSError) as error:
        parser.exit(1, f"trip: {error}\n")
    if report["status"] == "partial":
        parser.exit(1, f"Timed out during {report['stopped_at']}. Partial report in {args.out}\n")
    print(args.out / "trip-report.md")
