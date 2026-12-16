import hashlib
import json

from compare import HERE, charge, inputs, key, read, run
from judge import validate
from replay import experiment, pipeline, restore


def verify(split, candidate, champion="original"):
    out = HERE / "rounds" / candidate / split
    blocks, rows = inputs(split, candidate, champion)
    original = pipeline.PROMPTS["sitter"]
    if split == "held_out":
        assert original == (HERE / "prompts/final.txt").read_text().strip()
    for row in rows.values():
        source = candidate if row["arm"] == "candidate" else champion
        prompt = original if source == "original" else (HERE / "prompts" / f"{source}.txt").read_text().strip()
        assert row["prompt"] == hashlib.sha256(prompt.encode()).hexdigest()
        report = read(HERE.parent / row["path"])["report"]
        context, cards = restore(report)
        assert context["problem"] == experiment.problem(row["project"])
        if "ids" in row:
            assert sorted(c["id"] for c in row["decisions"]) == [c["id"] for c in cards]
            keepers = [d for d in row["decisions"] if d["verdict"] == "keeper"]
            assert row["ids"] == [d["id"] for d in keepers]
            if "ideas" in row:
                assert row["ideas"] == [dict(title=d["plain_title"], pitch=d["plain_summary"]) for d in keepers]
                assert len(row["ideas"]) == 3
    sizing = run.size(row for row in rows.values() if row["arm"] == "candidate")
    arm = sizing["arm"]
    for project in blocks:
        for block in blocks[project]:
            ident = key(project, block, arm)
            rows[ident] = read(out / "runs" / f"{ident}.json")
    pairs, queue = run.stage(blocks, rows, [arm, "champion"], blocks)
    assert pairs == read(out / "pairs.json")
    votes = read(out / "verdicts.json")
    assert votes.keys() == queue.keys()
    for code, vote in votes.items():
        validate(code, vote)
    recorded = read(out / "scores.json")
    assert sizing == recorded["sizing"]
    result = run.score(rows, pairs, votes, recorded.get("hurdle"))
    assert all(recorded[k] == v for k, v in json.loads(json.dumps(result)).items())
    print(candidate, split, result["champion"]["win_rate"], result["arms"]["candidate"]["finish_rate"])


if __name__ == "__main__":
    for trial in ("distinct", "practical"):
        verify("dev", trial)
    verify("held_out", "final")
    print("Cumulative Codex charge", charge())
