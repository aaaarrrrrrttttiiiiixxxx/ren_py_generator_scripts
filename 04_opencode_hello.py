"""4. Запуск opencode с "hello world".

Пробует реальный SandboxAgentRunner (sandbox-runner). Если стек не поднят —
фолбэкает на LocalAgentRunner с фейковым скриптом, который печатает hello world.
Никакого input — всё захардкожено.
"""
from __future__ import annotations

import sys
from pathlib import Path

from app.agent.runner import LocalAgentRunner, SandboxAgentRunner, AgentRunResult

from config import SANDBOX_SPAWN_URL, SANDBOX_IMAGE, SCRIPT_RUNS_ROOT

FAKE_OPencode = SCRIPT_RUNS_ROOT / "fake_opencode.py"
PROMPT = "hello world"


def _write_fake_opencode() -> Path:
    FAKE_OPencode.write_text(
        'print("hello world from opencode")\n',
        encoding="utf-8",
    )
    return FAKE_OPencode


def _try_local() -> AgentRunResult:
    print("[04] Стек недоступен — LocalAgentRunner с фейковым opencode")
    script = _write_fake_opencode()
    runner = LocalAgentRunner(agent_argv=[sys.executable, str(script)])
    result = runner.run(PROMPT, str(SCRIPT_RUNS_ROOT))
    print(f"[04] exit_code={result.exit_code}")
    print(f"[04] output={result.output!r}")
    return result


def _try_sandbox() -> AgentRunResult | None:
    print(f"[04] Пробую SandboxAgentRunner → {SANDBOX_SPAWN_URL}")
    runner = SandboxAgentRunner(
        spawn_url=SANDBOX_SPAWN_URL,
        image=SANDBOX_IMAGE,
        timeout_seconds=30.0,
    )
    result = runner.run(PROMPT, str(SCRIPT_RUNS_ROOT), {"LLM_API_KEY": "placeholder"})
    print(f"[04] exit_code={result.exit_code}")
    print(f"[04] output={result.output!r}")
    return result


def main() -> AgentRunResult:
    try:
        return _try_sandbox()
    except Exception as exc:
        print(f"[04] SandboxAgentRunner недоступен: {exc}")
        return _try_local()


if __name__ == "__main__":
    main()
