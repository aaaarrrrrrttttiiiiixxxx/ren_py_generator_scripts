"""4. Запуск opencode с "hello world".

Sandbox-service вырезан из dev-стека (AGENTS.md), поэтому опенкод запускается
прямо на хосте через subprocess. В продакшене исполнение происходит только
в эфемерной песочнице за DSL-гейтом.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

PROMPT = "hello world"
WORKSPACE = Path(__file__).resolve().parent / "runs" / "hello_workspace"


def main() -> int:
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    print(f"[04] opencode run {PROMPT!r} in {WORKSPACE}")
    result = subprocess.run(
        ["opencode", "run", PROMPT],
        cwd=str(WORKSPACE),
        env={**os.environ, "LLM_API_KEY": "placeholder"},
        capture_output=True,
        text=True,
    )
    print(f"[04] exit_code={result.returncode}")
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
