import subprocess

from bench import OUT, PROJECTS, check_public, checkout, key, pipeline, read
from pairs import JUDGE, schedule


def check_claims(repo, cards, labels):
    disposition = {c["id"]: c.get("decision", {}).get("verdict", "no decision") for c in cards}
    claimed = {c["id"] for c in labels["claims"]}
    empty = set(labels["no_claims"])
    assert not claimed & empty and claimed | empty == set(disposition)
    for row in labels["claims"]:
        assert row["disposition"] == disposition[row["id"]]
        assert row["truth"] in {"true", "false", "unknown"}
        assert row["sitter"] in {"verified", "contradicted", "unverified"}
        assert row["evidence"]
        for cite, quote in row["evidence"].items():
            path, number = cite.rsplit(":", 1)
            source = (repo / path).resolve()
            assert source.is_relative_to(repo) and int(number) > 0
            assert source.read_text().splitlines()[int(number) - 1].strip() == quote, cite


def validate():
    repos = {name: checkout(name) for name in PROJECTS}
    for folder in (OUT, JUDGE):
        for path in folder.rglob("*"):
            if path.is_file():
                check_public(path.read_text())
    manual = 0
    for path in (OUT / "ideas").glob("*.json"):
        row = read(path)
        arm = row["arm"]
        assert path.stem == key(row["project"], row["block"], arm)
        assert len(row["calls"]) == {"trip": 6, "plain-x5": 6, "plain-x2": 3}.get(arm, 1)
        assert len(row["ideas"]) == 3
        for idea in row["ideas"]:
            pipeline.validate(idea, "idea")
        if arm == "trip":
            report = row["report"]
            pipeline.validate(report)
            assert [c["idea"] for c in report["ideas"][:3]] == row["ideas"]
            labels = read(OUT / "claims" / path.name.replace("-trip.", "."))
            check_claims(repos[row["project"]], report["ideas"], labels)
            manual += sum(bool(c.get("manual_check")) for c in labels["claims"])
    assert manual >= 20
    for path in (OUT / "failures").glob("*.json"):
        row = read(path)
        if cards := row.get("report", {}).get("ideas"):
            check_claims(repos[row["project"]], cards, read(OUT / "partial_claims" / path.name))
    patches = list((OUT / "builds").glob("*.diff"))
    assert len(patches) == 6
    for patch in patches:
        repo = repos[read(patch.with_suffix(".json"))["project"]]
        subprocess.run(["git", "apply", "--check", patch], cwd=repo, check=True)
    pairs = read(JUDGE / "key.json")
    assert pairs == schedule()
    assert {p.stem for p in (JUDGE / "queue").glob("*.json")} == pairs.keys()
    assert {p.stem for p in (JUDGE / "verdicts").glob("*.json")} == pairs.keys()
    for code, pair in pairs.items():
        verdict = read(JUDGE / "verdicts" / f"{code}.json")
        assert verdict["winner"] in {"X", "Y", "tie"} and verdict["reason"].strip()
        assert verdict["pair_id"] == code
        for side in ("X", "Y"):
            scores = verdict["scores"][side]
            assert set(scores) == {"novelty", "usefulness", "feasibility"}
            assert all(type(x) is int and 1 <= x <= 5 for x in scores.values())
        item = read(JUDGE / "queue" / f"{code}.json")
        for side in ("X", "Y"):
            ident = key(pair["project"], **pair[side])
            assert item[side] == read(OUT / "ideas" / f"{ident}.json")["ideas"]
    print("All pins, claims, patches and blinded pairs checked.")


if __name__ == "__main__":
    validate()
