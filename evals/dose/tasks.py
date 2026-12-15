import json
import re

OBJECTS = ("book", "bottle", "box", "brick", "fork")
PRIVATE = re.compile(r"(?i)(?:[a-z]:\\|/(?:workspace|tmp|home|users|root|var|etc|opt|mnt)/|@\w|sk-[\w-]{16,}|-----BEGIN|bearer\s+\S{12,}|[A-Za-z0-9_+=/-]{64,})")


def sheet(test):
    if test == "dat":
        task = ("Think of ten English nouns as different from one another as possible across all "
                "meanings and uses. Use only single words. Avoid proper names and specialist terms. "
                "Think of them yourself without looking around. Return an array of ten strings.")
    elif test == "aut":
        task = ("Give three different, original alternative uses for each everyday object. "
                "Return an object keyed by these exact names with an array of three short uses "
                "as strings for each. Objects: " + ", ".join(OBJECTS))
    else:
        raise ValueError(test)
    return "Return only raw JSON for the requested answers. No process notes or fences.\n" + task


def valid(test, answer):
    def strings(values, count):
        return (isinstance(values, list) and len(values) == count
                and all(isinstance(v, str) and v.strip() for v in values))
    if test == "dat":
        return strings(answer, 10) and all(re.fullmatch("[A-Za-z]+", v) for v in answer)
    if not isinstance(answer, dict):
        return False
    if test == "aut":
        return set(answer) == set(OBJECTS) and all(
            strings(v, 3) and len({x.strip().lower() for x in v}) == 3 for v in answer.values())
    return False


def adapt(pipeline, stage, prompt):
    instructions, data = prompt.split("\nInput JSON\n", 1)
    instructions = instructions.replace(pipeline.REPO_CHECK, """No tools. Judge against the task sheet in problem.
For file return "sheet" if supported by the task or "unverified" otherwise.
Grounded means a plausible answer satisfying the task. Score each dimension independently from 1 to 5.""")
    if stage == "psychonaut":
        instructions = instructions.replace(pipeline.PROMPTS[stage], """Invent two different complete answers to the sheet. Follow your dose and the Sitter's steer.
Adapt the operator to the task. Keep its mechanism and drop the software setting.
Avoid repeating previous answers. Return a JSON array containing TWO complete sheets,
each in the requested answer format. No labels or explanations.""")
    if stage == "integration":
        instructions = pipeline.RULES + "\nIntegrate the winning draft into a final answer to the task. No tools."
    return instructions + "\nThe sheet format applies to answers only. Follow your stage's output schema.\nInput JSON\n" + data


def wrap(stage, answer):
    if stage == "psychonaut":
        if not isinstance(answer, list) or len(answer) != 2:
            raise ValueError("expected two sheets")
        return [dict(title="Draft", pitch=json.dumps(a)) for a in answer]
    if stage == "integration":
        return dict(experiment="Task sheet", first_step=json.dumps(answer))
    return answer
