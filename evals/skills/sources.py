import json
import os
import subprocess
import tarfile
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = Path(os.environ.get("TRIP_CACHE", ROOT / ".scratch/two")).resolve()
if not CACHE.is_relative_to(ROOT):
    raise ValueError("Keep TRIP_CACHE in this worktree")
BASE = "2e86d11b68570d6b8bd44df4e72f0f945b8f3e74"


def stage(name):
    dest = CACHE / name
    if dest.exists():
        return dest
    CACHE.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=CACHE) as directory:
        src = ROOT
        rev = BASE + ":swarm/examples/toy-repo"
        if name != "toy":
            suite = {"mitt": "coding-v2", "clsx": "coding", "p-limit": "coding",
                     "slugify": "coding", "string-width": "coding-v2"}[name]
            pin = json.loads((HERE.parent / suite / "manifest.json").read_text())[name]
            src = Path(directory) / "src"
            rev = pin["commit"]
            subprocess.run(["git", "init", "-q", src], check=True)
            subprocess.run(["git", "fetch", "-q", "--depth=1", pin["url"], rev], cwd=src, check=True)
        archive = Path(directory) / "src.tar"
        subprocess.run(["git", "archive", "-o", archive, rev], cwd=src, check=True)
        with tarfile.open(archive) as files:
            files.extractall(dest, filter="data")
    return dest


if __name__ == "__main__":
    for project in ("toy", "mitt", "clsx", "p-limit", "slugify", "string-width"):
        stage(project)
