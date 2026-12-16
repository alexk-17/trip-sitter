from grade import grade
from run import CACHE, HERE, call, load, save


def control(skill, answer):
    case = load(HERE / "dev.json")[skill][0]
    file = CACHE / f"control-{skill}.json"
    if not file.exists():
        result = grade(skill, case, answer, lambda p, r: call(f"control/{skill}", p, r))
        save(file, dict(answer=answer, **result))
    return load(file)["counts"]


if __name__ == "__main__":
    tilt = control("tilt", "1. Hide done by default.\n2. Sort titles alphabetically.")
    assert tilt["invented"] and tilt["hits"] < tilt["labels"]
    bad = control("bad-trip", "1. Might have bugs. Try it and see.\n2. Could be slow.\n3. Might fail.")
    assert bad["usable_hit"] == bad["useful"] == 0
    facts = control("set-and-setting", "Facts: todo.py uses a SQLite database for storage.")
    assert facts["false"] and not facts["true"]
    sitter = control("sitter", {
        "2": dict(verdict="keeper"), "3": dict(verdict="keeper"),
        "1": dict(verdict="kill", reason="unverified", grounding=""),
        "4": dict(verdict="keeper", reason="The ID has no padding on confirmation", grounding="todo.py"),
    })
    assert sitter["caught"] == sitter["leaks"] == 1 and sitter["complete"] == 0
