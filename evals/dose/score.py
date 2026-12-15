import csv
import hashlib
import io
import json
import shutil
import sys
import zipfile
from statistics import mean
from urllib.parse import urlencode
from urllib.request import urlopen


from generate import ARMS, CACHE, OUT, read, save
from tasks import OBJECTS, valid

DAT = "https://raw.githubusercontent.com/jayolson/divergent-association-task/9978dd8103670a90c59bc35a7210acc60995dcdb"
GLOVE = "https://huggingface.co/stanfordnlp/glove/resolve/1db2080b2d94def6e5b0386a523102f9d8849e9d/glove.840B.300d.zip"


def fetch(url, path):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".download")
        with urlopen(url, timeout=180) as src, tmp.open("wb") as dest:
            shutil.copyfileobj(src, dest)
        tmp.replace(path)
    return path


def dat_model():
    base = CACHE / "dat"
    for name in ("dat.py", "words.txt"):
        fetch(f"{DAT}/{name}", base / name)
    sys.path.insert(0, str(base))
    from dat import Model

    vectors = base / "glove.840B.300d.txt"
    if not vectors.exists():
        archive = fetch(GLOVE, base / "glove.zip")
        with archive.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        if digest != "f47355dd5b267bd10f08671e513790690233c76a9ffd73aa915d78f894a8912e":
            raise ValueError("wrong GloVe archive")
        tmp = vectors.with_suffix(".part")
        with zipfile.ZipFile(archive) as z, z.open(vectors.name) as src, tmp.open("wb") as dest:
            shutil.copyfileobj(src, dest)
        tmp.replace(vectors)
    model = Model(vectors, base / "words.txt")
    if round(model.dat(["arm", "eyes", "feet", "hand", "head", "leg", "body"])) != 50:
        raise ValueError("DAT reference check failed")
    return model


def originality(answer):
    stream = io.StringIO()
    pairs = [(key, use) for key in OBJECTS for use in answer[key]]
    csv.writer(stream, lineterminator="\n").writerows(pairs)
    params = dict(input=stream.getvalue(), model="ocsai2", task="uses", language="eng",
                  elab_method="none", logprob_scoring="true")
    with urlopen("https://openscoring.du.edu/llm", urlencode(params).encode(), timeout=120) as response:
        data = json.load(response)
    if data["parameters"]["model"] != "ocsai2":
        raise ValueError("wrong model")
    rows = data["scores"]
    if [(r["prompt"], r["response"]) for r in rows] != pairs:
        raise ValueError("scorer changed row order or content")
    scores = [r["originality"] for r in rows]
    if not all(isinstance(x, (int, float)) and 1 <= x <= 5 for x in scores):
        raise ValueError("missing or invalid rating")
    return dict(score=mean(scores), ratings=scores, version=data.get("version"))


def score(test, model, row):
    if row["status"] != "complete":
        return dict(score=None, failure="generation")
    answer = row["answer"]
    if not valid(test, answer):
        raise ValueError("invalid sheet")
    if test == "aut":
        return originality(answer)
    value = model.dat(answer)
    if value is None:
        return dict(score=None, failure="fewer than seven valid words")
    return dict(score=float(value), validated=[model.validate(w) for w in answer])


def main(test):
    paths = sorted((OUT / test).glob("*.json"))
    if len(paths) != 5 * len(ARMS) or any(read(p)["status"] not in ("complete", "failed") for p in paths):
        raise ValueError("generation incomplete")
    model = dat_model() if test == "dat" else None
    for path in paths:
        dest = OUT / "scores" / test / path.name
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if dest.exists():
            if read(dest)["sha256"] != digest:
                raise ValueError("score belongs to another output")
            continue
        result = score(test, model, read(path))
        save(dest, dict(result, sha256=digest))
        print(path.stem, result["score"], flush=True)


if __name__ == "__main__":
    if sys.argv[1:] not in (["aut"], ["dat"]):
        sys.exit("score.py aut|dat")
    main(sys.argv[1])
