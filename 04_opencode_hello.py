"""4. Запуск opencode с "hello world".

Только SandboxAgentRunner (sandbox-runner). Никаких LocalAgentRunner,
никаких фейковых скриптов, никакого fallback. Если стек не поднят — скрипт
упадёт с честной ошибкой.
"""
from __future__ import annotations

import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

SANDBOX_SPAWN_URL = "http://localhost:8010/spawn"
SANDBOX_IMAGE = "renpy-sandbox:dev"
SCRIPT_RUNS_ROOT = Path(__file__).resolve().parent / "runs"

PROMPT = "hello world"

from app.agent.runner import SandboxAgentRunner


def main():
    print(f"[04] SandboxAgentRunner -> {SANDBOX_SPAWN_URL}")
    runner = SandboxAgentRunner(
        spawn_url=SANDBOX_SPAWN_URL,
        image=SANDBOX_IMAGE,
        timeout_seconds=30.0,
    )
    result = runner.run(PROMPT, str(SCRIPT_RUNS_ROOT), {"LLM_API_KEY": "placeholder"})
    print(f"[04] exit_code={result.exit_code}")
    print(f"[04] output={result.output!r}")
    return result


if __name__ == "__main__":
    main()
