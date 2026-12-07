"""LLM backends. The default calls the local Claude Code CLI (owner's subscription, no API key).

    claude -p --model <model> --output-format json   (prompt on stdin)

The call runs in an empty temporary directory with its own system prompt, no
tools, no setting sources and no MCP servers, so no CLAUDE.md, memory or tool
can leak into the extraction. Variables set by a parent Claude Code session
are removed from the child environment, so the CLI uses the owner's own login.

ReplayBackend answers from files keyed by the prompt hash. It makes a run
reproducible from its raw outputs, and lets responses produced elsewhere (for
example by a model reached another way) be fed in with the same prompts.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

SYSTEM_PROMPT = "You are a precise research assistant. Follow the user's instructions exactly and answer with JSON only."
HOST_PREFIXES = ("CLAUDE_CODE_", "CLAUDE_AGENT_SDK_")
HOST_VARS = ("CLAUDECODE", "ANTHROPIC_BASE_URL")


def prompt_hash(prompt: str) -> str:
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()


@dataclass
class LLMResult:
    text: str
    model: str
    backend: str
    prompt_sha256: str
    raw: dict = field(default_factory=dict)  # full CLI JSON when available
    seconds: float = 0.0
    cost_usd: float | None = None


class LLMError(RuntimeError):
    pass


class PendingLLMCall(LLMError):
    """A replay response is missing; the prompt was written where it is expected."""

    def __init__(self, prompt_file: Path):
        super().__init__(f"no recorded response; prompt written to {prompt_file}")
        self.prompt_file = prompt_file


class Backend(Protocol):
    def complete(self, prompt: str, model: str) -> LLMResult: ...


def child_env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items()
            if not k.startswith(HOST_PREFIXES) and k not in HOST_VARS}


class ClaudeCLI:
    name = "claude-cli"

    def __init__(self, binary: str = "claude", timeout: int = 600):
        self.binary = binary
        self.timeout = timeout

    def command(self, model: str) -> list[str]:
        return [self.binary, "-p", "--model", model, "--output-format", "json",
                "--system-prompt", SYSTEM_PROMPT, "--tools", "", "--setting-sources", "",
                "--strict-mcp-config", "--no-session-persistence"]

    def complete(self, prompt: str, model: str) -> LLMResult:
        t0 = time.monotonic()
        with tempfile.TemporaryDirectory(prefix="argraph-llm-") as cwd:
            proc = subprocess.run(self.command(model), input=prompt, capture_output=True, text=True,
                                  cwd=cwd, env=child_env(), timeout=self.timeout)
        seconds = time.monotonic() - t0
        try:
            data = json.loads(proc.stdout)
        except json.JSONDecodeError as e:
            raise LLMError(f"claude CLI returned non-JSON (exit {proc.returncode}): "
                           f"{proc.stdout[:300]!r} {proc.stderr[:300]!r}") from e
        if data.get("is_error"):
            raise LLMError(f"claude CLI error: {data.get('result')}")
        used = list((data.get("modelUsage") or {}).keys())
        return LLMResult(text=data.get("result", ""), model=",".join(used) or model, backend=self.name,
                         prompt_sha256=prompt_hash(prompt), raw=data, seconds=seconds,
                         cost_usd=data.get("total_cost_usd"))


class ReplayBackend:
    """Answers from <dir>/<sha256[:16]>.txt; a missing answer writes <dir>/pending/<sha>.prompt.txt."""

    name = "replay"

    def __init__(self, directory: str | Path, label: str = ""):
        self.dir = Path(directory)
        self.label = label

    def path_for(self, prompt: str) -> Path:
        return self.dir / f"{prompt_hash(prompt)[:16]}.txt"

    def complete(self, prompt: str, model: str) -> LLMResult:
        path = self.path_for(prompt)
        if not path.exists():
            pending = self.dir / "pending" / f"{path.stem}.prompt.txt"
            pending.parent.mkdir(parents=True, exist_ok=True)
            pending.write_text(prompt, encoding="utf-8")
            meta = pending.with_suffix("").with_suffix(".model")
            meta.write_text(model, encoding="utf-8")
            raise PendingLLMCall(pending)
        for done in (self.dir / "pending").glob(f"{path.stem}.*"):  # answered: the prompt is kept in the run folder
            done.unlink()
        label = self.label or "replayed"
        return LLMResult(text=path.read_text(encoding="utf-8"), model=f"{model} ({label})",
                         backend=self.name, prompt_sha256=prompt_hash(prompt))


def parse_json_reply(text: str) -> dict | list:
    """Parse a model reply that should be JSON, tolerating code fences and leading prose."""
    t = text.strip()
    if t.startswith("```"):
        t = t.split("\n", 1)[1] if "\n" in t else ""
        t = t.rsplit("```", 1)[0]
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        pass
    starts = [i for i in (t.find("{"), t.find("[")) if i >= 0]
    if not starts:
        raise LLMError(f"no JSON in reply: {text[:200]!r}")
    start = min(starts)
    end = max(t.rfind("}"), t.rfind("]"))
    try:
        return json.loads(t[start:end + 1])
    except json.JSONDecodeError as e:
        raise LLMError(f"unparseable JSON in reply: {text[:200]!r}") from e
