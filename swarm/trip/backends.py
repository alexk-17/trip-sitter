import asyncio
import json
import os
import shutil
import signal
from pathlib import Path
from tempfile import TemporaryDirectory

PIPE = asyncio.subprocess.PIPE


def repo_sandbox(write):
    # --sandbox read-only overrides custom read limits and permits host-wide reads.
    roots = [":minimal"]
    executable = shutil.which("codex")
    if executable:
        binary = Path(executable).resolve()
        if binary.name == "codex.js":
            # Linux re-execs the native Codex binary inside the sandbox.
            package = binary.parents[1]
            roots.extend(str(p) for p in package.glob("node_modules/@openai/codex-*/vendor/*/bin/codex"))
        else:
            roots.append(str(binary))
    filesystem = ", ".join(f'{json.dumps(root, ensure_ascii=False)}="read"' for root in roots)
    access = "write" if write else "read"
    filesystem += f', ":workspace_roots"="{access}"'
    return ["-c", 'default_permissions="trip"', "-c", f"permissions.trip.filesystem={{{filesystem}}}"]


def command(name, sitter, *, write=False):
    if write and not sitter:
        raise ValueError('builder requires a scratch directory')
    if name == "claude":
        tools = "Read,Glob,Grep" if sitter else ""
        if write:
            tools += ",Edit,Write"
        return [
            "claude", "-p", "--restricted", "--safe-mode", "--setting-sources", "",
            "--strict-mcp-config",
            "--no-session-persistence", "--permission-mode", "dontAsk",
            "--tools", tools,
            *(["--allowedTools", "Edit,Write"] if write else []),
        ]

    disabled = ["apps", "plugins", "multi_agent", "image_generation", "view_image",
                "computer_use", "browser_use", "hooks", "shell_snapshot"]
    sandbox = repo_sandbox(write) if sitter else ["--sandbox", "read-only"]
    if not sitter:
        disabled.extend(["shell_tool", "code_mode_host", "sleep_tool"])
    return [
        "codex", "exec", *sandbox, "--json", "--ephemeral", "--strict-config",
        "--ignore-user-config", "--ignore-rules", "--skip-git-repo-check",
        "--enable", "skip_host_skill_discovery", "-c", "suppress_unstable_features_warning=true",
        "-c", "project_doc_max_bytes=0", "-c", "project_root_markers=[]",
        "-c", 'approval_policy="never"', "-c", "allow_login_shell=false",
        "-c", 'shell_environment_policy.inherit="none"',
        "-c", 'web_search="disabled"', "-c", "agents.max_depth=0",
        *(flag for feature in disabled for flag in ("--disable", feature)), "-",
    ]


def environment(name, root):
    keep = {"PATH", "LANG", "TMPDIR", "TEMP", "TMP", "SYSTEMROOT", "SSL_CERT_FILE", "SSL_CERT_DIR"}
    keep.update(key for key in os.environ if key.upper() in {
        "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY"})
    if name == "claude":
        keep.update({"HOME", "USERPROFILE", "CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN",
                     "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL", "ANTHROPIC_MODEL",
                     "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX", "CLOUD_ML_REGION",
                     "GOOGLE_APPLICATION_CREDENTIALS"})
        keep.update(key for key in os.environ if key.startswith(("AWS_", "ANTHROPIC_VERTEX_")))
    env = {key: os.environ[key] for key in keep if key in os.environ}
    if name == "codex":
        source = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
        home = root / "codex"
        home.mkdir(mode=0o700)
        auth = home / "auth.json"
        shutil.copyfile(source / "auth.json", auth)
        auth.chmod(0o400)
        env.update(HOME=str(root), CODEX_HOME=str(home))
    return env


def codex_reply(output, sitter, *, write=False):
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
        elif write and kind == "file_change":
            continue
        elif kind and kind != "reasoning" and not (sitter and kind == "command_execution"):
            raise ValueError(f"unexpected tool activity: {kind}")
    if not answer:
        raise ValueError("codex returned no answer")
    return answer


async def communicate(child, data=None):
    try:
        return await child.communicate(data)
    except asyncio.CancelledError:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        await child.wait()
        raise


async def invoke(name, prompt, repo, *, write=False):
    sitter = repo is not None
    with TemporaryDirectory(dir=repo.parent if write else None) as directory:
        root = Path(directory)
        cwd = repo if sitter else root / "empty"
        if not sitter:
            cwd.mkdir()
        child = await asyncio.create_subprocess_exec(
            *command(name, sitter, write=write), cwd=cwd, env=environment(name, root),
            stdin=PIPE, stdout=PIPE, stderr=PIPE, start_new_session=True,
        )
        stdout, stderr = await communicate(child, prompt.encode())
    if child.returncode:
        detail = (stderr or stdout).decode(errors="replace").strip().splitlines()
        message = detail[-1][:400] if detail else "no diagnostic"
        raise ValueError(f"{name} exited {child.returncode}: {message}")
    return codex_reply(stdout, sitter, write=write) if name == "codex" else stdout.decode()
