import asyncio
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

from generate import ARMS, CACHE, NB, OBJECTS, RESULTS, REV, prompts, save, valid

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


def partitioner():
    base = CACHE / REV
    for name in ("common", "judge", "evaluation_io", "partition"):
        fetch(f"{NB}/src/{name}.py", base / "src" / f"{name}.py")
    sys.path.insert(0, str(base))
    from src.partition import PARTITION_ALGS
    return PARTITION_ALGS["classifier"]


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


def score(test, samples, model):
    if len(samples) != (10 if test == "noveltybench" else 1):
        raise ValueError("incomplete run")
    if any("failure" in s for s in samples):
        return dict(score=None, failure="generation")
    answers = [json.loads(s["calls"][-1]["output"]) for s in samples]
    if not all(valid(test, a) for a in answers):
        raise ValueError("inconsistent validation")
    if test == "aut":
        return originality(answers[0])
    if test == "dat":
        words = answers[0]
        value = model.dat(words)
        if value is None:
            return dict(score=None, failure="fewer than seven valid words")
        return dict(score=float(value), validated=[model.validate(w) for w in words])
    partitions = {key: asyncio.run(model(prompt, [a[key] for a in answers]))
                  for key, prompt in prompts().items()}
    return dict(score=mean(len(set(p)) for p in partitions.values()), partitions=partitions)


def main(test, phase):
    model = {"dat": dat_model, "noveltybench": partitioner, "aut": lambda: None}[test]()
    for arm in (("calibration",) if phase == "calibrate" else ARMS):
        for n in range(1, 6):
            name = f"run-{n}.json"
            path = RESULTS / test / arm / name
            dest = CACHE / "scores" / test / arm / name
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if dest.exists() and json.loads(dest.read_text())["sha256"] == digest:
                continue
            result = score(test, json.loads(path.read_text())["samples"], model)
            save(dest, dict(result, sha256=digest))
            print(test, arm, n, result["score"], flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("calibrate", "run"):
        sys.exit("score.py dat|aut|noveltybench calibrate|run")
    main(*sys.argv[1:])
