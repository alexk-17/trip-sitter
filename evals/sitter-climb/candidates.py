import argparse
from difflib import unified_diff
from pathlib import Path

from replay import HERE, pipeline

CHANGES = {
    "distinct": (
        "The same trick with a new name, output format or use case counts once.",
        """Strip each pitch to the operation that causes the payoff. If two would
ship as settings of one feature, keep only the stronger pitch. Compare each
keeper with every earlier pick. A new trigger, wrapper, name, output format
or use case for the same operation doesn't earn another chair."""),
    "practical": (
        "Pick up to 3 keepers ranked best first.",
        """Pick up to 3 keepers ranked best first. Ask who gets relief and what
they can do after one small patch. Prefer the biggest concrete gain within
the brief that survives the critic's failure case. Favor a smaller working
change over a grander one with a shaky path to shipping. Break close calls
with the most surprising mechanism."""),
    "grounding": (
        "Never vote or reward agreement. Kill ideas that depend on unsupported facts.",
        """Never vote or reward agreement. Kill ideas that depend on unsupported facts.
Among survivors prefer a pitch you can trace from a real user entry point
to a verified extension point and an observable result. A familiar filename
alone earns nothing. Distinguish proposed behavior from existing behavior."""),
    "plain": (
        """proposal. Name the change directly. Say what it does for the user, where it
hooks into verified code and how to test it with a concrete expected result.""",
        """proposal. Name the change directly in the title. In three short sentences
show a user getting the payoff, explain the mechanism at a verified code
hook, then give one test input and the exact result to expect. Cut filler,
implementation details unrelated to the payoff and claims the repo can't support."""),
}


def candidate(base, change):
    before, after = CHANGES[change]
    if base.count(before) != 1:
        raise ValueError("expected one anchor")
    return base.replace(before, after)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("change", choices=CHANGES)
    parser.add_argument("--base", type=Path)
    args = parser.parse_args()
    base = args.base.read_text().strip() if args.base else pipeline.PROMPTS["sitter"]
    prompt = candidate(base, args.change)
    dest = HERE / "prompts"
    dest.mkdir(exist_ok=True)
    (dest / f"{args.change}.txt").write_text(prompt + "\n")
    print("".join(unified_diff((base + "\n").splitlines(True), (prompt + "\n").splitlines(True),
                               args.base.stem if args.base else "original", args.change)), end="")
