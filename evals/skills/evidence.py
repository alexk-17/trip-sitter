import json
import re
from collections import Counter

from grade import source_line
from sources import HERE, stage

CITATION = re.compile(r"([\w./-]+\.\w+):L?(\d+)(?:[–-]L?(\d+))?")
ANCHORS = {
    "p-limit": {
        "index.js": ["queueMicrotask", "queue.clear()", "queue.dequeue().reject(abortError)"],
    },
    "slugify": {
        "index.js": ["removeCounterSuffix", "returned.clear()", "string.toLocaleLowerCase"],
    },
    "string-width": {
        "index.js": ["input.length === 0", "ambiguousAsWide: !ambiguousIsNarrow", "segmenter.segment"],
    },
    "toy": {
        "todo.py": ['Path("todos.json")', 'include_done or not task["done"]', 'task["title"]',
                    'listing.add_argument("--all"', 'show(tasks, args.all)\n        return',
                    'max((task["id"] for task in tasks), default=0) + 1', 'tasks.remove(task)'],
    },
    "mitt": {
        "src/index.ts": ["string | symbol", "handlers.push(handler)", "all!.set(type, [])",
                         "handlers.indexOf(handler) >>> 0", "handler(evt!)", "all!.get('*')",
                         "handler(type, evt!)"],
    },
    "clsx": {
        "src/index.js": ["typeof mix === 'number'", "toVal(mix[k])", "for (y in mix)",
                         "if (mix[y])", "str += y", "if (tmp = arguments[i])"],
        "src/lite.js": ["typeof tmp === 'string'"],
        "clsx.d.ts": ["bigint"],
    },
}


def check(repo, answer):
    observed = Counter()
    for file, first, last in CITATION.findall(answer):
        observed["citations"] += 1
        if not (source_line(repo, file, int(first)) and source_line(repo, file, int(last or first))
                and int(last or first) >= int(first)):
            observed["invalid"] += 1
    return observed


def labels():
    cases = {split: json.loads((HERE / f"{split}.json").read_text()) for split in ("dev", "held")}
    for name, files in ANCHORS.items():
        repo = stage(name)
        for file, snippets in files.items():
            text = (repo / file).read_text()
            for snippet in snippets:
                if snippet not in text:
                    raise ValueError((name, file, snippet))
    for data in cases.values():
        for skill in ("sitter", "bad-trip", "set-and-setting"):
            for case in data[skill]:
                refs = [i["source"] for i in case["ideas"]] if skill == "sitter" else case["sources"]
                for ref in refs:
                    file, lines = ref.split(":")
                    if not all(source_line(stage(case["repo"]), file, int(n)) for n in lines.split("-")):
                        raise ValueError(ref)
    return cases


def audit():
    cases = labels()
    counts = Counter()
    for line in (HERE / "results/set-and-setting.jsonl").read_text().splitlines():
        row = json.loads(line)
        case = cases[row["split"]]["set-and-setting"][row["index"]]
        counts.update(check(stage(case["repo"]), row["answer"]))
    return counts


if __name__ == "__main__":
    print(audit())
