"""4. Запуск агента в песочнице через SandboxAgentRunner.

Вызывает ``opencode run`` внутри эфемерной песочницы sandbox-runner (D50).
Требует поднятого стек: ``sandbox-service`` на ``SANDBOX_SPAWN_URL``.
Если стек не поднят — скрипт упадёт с честной ошибкой (нет fallback).

Принимает опциональный аргумент — путь к воркспейсу запуска.
Если не передан — берёт самую свежую папку из ``SCRIPT_RUNS_ROOT``
(созданную ранее ``03_build_workspace.py``).
"""
from __future__ import annotations

import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from app.agent.runner import SandboxAgentRunner

SANDBOX_SPAWN_URL = "http://localhost:8010/spawn"
SANDBOX_IMAGE = "renpy-sandbox:dev"
SCRIPT_RUNS_ROOT = Path(__file__).resolve().parent / "runs"

PROMPT = "hello world"


def _latest_workspace() -> Path | None:
    if not SCRIPT_RUNS_ROOT.is_dir():
        return None
    dirs = [p for p in SCRIPT_RUNS_ROOT.iterdir() if p.is_dir()]
    if not dirs:
        return None
    return max(dirs, key=lambda p: p.stat().st_mtime)


def main(workspace: str | None = None) -> int:
    if workspace is None:
        ws = _latest_workspace()
        if ws is None:
            print("[04] Нет воркспейсов в .scripts/runs/ — сначала запустите 03_build_workspace.py")
            return 1
        workspace = str(ws)

    print(f"[04] SandboxAgentRunner -> {SANDBOX_SPAWN_URL}")
    print(f"[04] workspace: {workspace}")
    runner = SandboxAgentRunner(
        spawn_url=SANDBOX_SPAWN_URL,
        image=SANDBOX_IMAGE,
        timeout_seconds=30.0,
    )
    result = runner.run(PROMPT, workspace, {"LLM_API_KEY": "placeholder"})
    print(f"[04] exit_code={result.exit_code}")
    print(f"[04] output={result.output!r}")
    return result.exit_code


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    sys.exit(main(arg))
