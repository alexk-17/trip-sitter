import json
import sys
import time
from pathlib import Path

from trip import cli
from trip.pipeline import PROMPTS


def main():
    log = Path(sys.argv[1])
    real = cli.invoke

    async def timed(backend, prompt, repo, **kwargs):
        start = time.monotonic()
        outcome = "ok"
        try:
            reply = await real(backend, prompt, repo, **kwargs)
            with log.with_suffix(".replies.jsonl").open("a") as stream:
                stream.write(json.dumps({"prompt_head": prompt[:60], "reply": reply}) + "\n")
            return reply
        except BaseException as error:
            outcome = type(error).__name__
            raise
        finally:
            stage = next((k for k, v in PROMPTS.items() if v in prompt), "build")
            with log.open("a") as stream:
                stream.write(json.dumps({"stage": stage, "seconds": round(time.monotonic() - start, 1),
                                         "outcome": outcome}) + "\n")

    cli.invoke = timed
    started = time.monotonic()
    try:
        cli.main(sys.argv[2:])
    finally:
        with log.open("a") as stream:
            stream.write(json.dumps({"stage": "total", "seconds": round(time.monotonic() - started, 1)}) + "\n")


if __name__ == "__main__":
    main()
