"""5. Полный воркфлоу: игра → библия → воркспейс → opencode hello world.

Каждый этап — отдельный скрипт; здесь они запускаются по порядку как
独立мые процессы (каждый автономен, не делит состояние в памяти).
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from config import ROOT, GAME_TITLE

SCRIPTS = [
    "01_create_game.py",
    "02_generate_bible.py",
    "03_build_workspace.py",
    "04_opencode_hello.py",
]


def run_script(name: str) -> None:
    script = Path(__file__).resolve().parent / name
    print(f"\n=== Запуск {name} ===")
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=Path(__file__).resolve().parent,
    )
    if result.returncode != 0:
        print(f"[05] {name} завершился с кодом {result.returncode}")
    else:
        print(f"[05] {name} ок")


def main() -> None:
    print(f"[05] Полный воркфлоу для игры: {GAME_TITLE!r}")
    for name in SCRIPTS:
        run_script(name)
    print("\n[05] Полный воркфлоу завершён.")


if __name__ == "__main__":
    main()
