import asyncio
import json
import os
import signal
from tempfile import TemporaryDirectory

PIPE = asyncio.subprocess.PIPE


def command(name, sitter):
    if name == "claude":
        return [
            "claude", "-p", "--restricted", "--strict-mcp-config",
            "--no-session-persistence", "--permission-mode", "dontAsk",
            "--tools", "Read,Glob,Grep" if sitter else "",
        ]

    disabled = ["apps", "plugins", "multi_agent", "image_generation", "view_image",
                "computer_use", "browser_use"]
    if not sitter:
        disabled.extend(["shell_tool", "code_mode_host", "sleep_tool"])
    return [
        "codex", "exec", "--sandbox", "read-only", "--json", "--ephemeral",
        "--ignore-user-config", "--skip-git-repo-check",
        "-c", 'web_search="disabled"', "-c", "agents.max_depth=0",
        *(flag for feature in disabled for flag in ("--disable", feature)), "-",
    ]


def codex_reply(output, sitter):
    answer = None
    for line in output.splitlines():
        event = json.loads(line)
        item = event.get("item", {})
        kind = item.get("type")
        if kind == "error":
            if not sitter and "code-mode host is disabled" in item["message"]:
                continue
            raise ValueError(item["message"])
        if kind == "agent_message":
            answer = item["text"]
        elif kind and kind != "reasoning" and not (sitter and kind == "command_execution"):
            raise ValueError(f"unexpected tool activity: {kind}")
    if not answer:
        raise ValueError("codex returned no answer")
    return answer


async def invoke(name, prompt, repo):
    sitter = repo is not None
    with TemporaryDirectory() as empty:
        child = await asyncio.create_subprocess_exec(
            *command(name, sitter), cwd=repo or empty,
            stdin=PIPE, stdout=PIPE, stderr=PIPE, start_new_session=True,
        )
        try:
            stdout, stderr = await child.communicate(prompt.encode())
        except asyncio.CancelledError:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            await child.wait()
            raise
    if child.returncode:
        detail = (stderr or stdout).decode(errors="replace").strip().splitlines()
        message = detail[-1][:400] if detail else "no diagnostic"
        raise ValueError(f"{name} exited {child.returncode}: {message}")
    return codex_reply(stdout, sitter) if name == "codex" else stdout.decode()
