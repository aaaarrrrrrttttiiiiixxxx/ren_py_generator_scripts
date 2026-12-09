"""4. Запуск opencode с "hello world".

Только SandboxAgentRunner (sandbox-runner). Никаких LocalAgentRunner,
никаких фейковых скриптов, никакого fallback. Если стек не поднят — скрипт
упадёт с честной ошибкой.
"""
from __future__ import annotations

from app.agent.runner import SandboxAgentRunner

from config import SANDBOX_SPAWN_URL, SANDBOX_IMAGE, SCRIPT_RUNS_ROOT

PROMPT = "hello world"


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
