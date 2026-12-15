"""Check that every data-real line in the demo pages appears in the run it claims to come from."""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = {
    "tilt": "skills/examples/tilt.md",
    "skill": "skills/tilt/SKILL.md",
    "trip": "swarm/examples/runs/todo/trip-report.md",
    "sober": "demos/sober-vs-tripping.md",
}


def squash(text):
    return " ".join(re.sub(r"[`*]", "", text).split())


class Lines(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.found = []

    def handle_starttag(self, tag, attrs):
        source = dict(attrs).get("data-real")
        if self.depth:
            self.depth += 1
        elif source:
            self.depth = 1
            self.found.append([source, ""])

    def handle_endtag(self, tag):
        if self.depth:
            self.depth -= 1

    def handle_data(self, data):
        if self.depth:
            self.found[-1][1] += data


missing = 0
for page in sorted(Path(__file__).parent.glob("*.html")):
    parser = Lines()
    parser.feed(page.read_text(encoding="utf-8"))
    for source, text in parser.found:
        if squash(text) not in squash((ROOT / SOURCES[source]).read_text(encoding="utf-8")):
            missing += 1
            print(f"{page.name}: not in {SOURCES[source]}: {squash(text)}")
    print(f"{page.name}: {len(parser.found)} lines checked")
sys.exit(1 if missing else 0)
