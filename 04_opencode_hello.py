"""4. Запуск агента: SandboxAgentRunner → opencode run "hello world".

SandboxAgentRunner — нижняя ступень пайплайна, тонкая обёртка над запуском
процесса (docker / kubectl / локальная команда — по env SANDBOX_BACKEND,
по умолчанию docker). Воркспейс раннер не читает и не проверяет: он только
передаёт его путь в песочницу (рабочая папка + env RUN_WORKSPACE и
TRUSTED_MANIFEST). Для «hello world» хватает захардкоженного пути.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

SANDBOX_IMAGE = "renpy-sandbox:dev"
RUN_ROOT = "/runs"
WORKSPACE = f"{RUN_ROOT}/hello/workspace"
PROMPT = "hello world"
TIMEOUT_SECONDS = 120.0

from app.agent.runner import AgentError, SandboxAgentRunner


def main() -> int:
    runner = SandboxAgentRunner(
        SANDBOX_IMAGE, run_root=RUN_ROOT, timeout_seconds=TIMEOUT_SECONDS
    )
    backend = os.environ.get("SANDBOX_BACKEND", "docker")
    print(f"[04] opencode run {PROMPT!r} | backend: {backend}")
    try:
        result = runner.run(PROMPT, WORKSPACE)
    except (AgentError, OSError, subprocess.TimeoutExpired) as exc:
        print(f"[04] Запуск агента не состоялся: {type(exc).__name__}: {exc}")
        return 1
    if result.output:
        print(result.output)
    print(f"[04] exit_code={result.exit_code}")
    return result.exit_code


if __name__ == "__main__":
    sys.exit(main())
