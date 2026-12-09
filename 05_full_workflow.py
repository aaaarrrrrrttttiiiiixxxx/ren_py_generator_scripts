"""5. Полный воркфлоу: игра → библия → воркспейс → opencode hello world.

Каждый этап — отдельный скрипт; здесь они запускаются по порядку как
независимые процессы. Путь к воркспейсу (созданный 03) передаётся в 04.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

GAME_TITLE = "Тестовая новелла"

SCRIPTS = [
    "01_create_game.py",
    "02_generate_bible.py",
    "03_build_workspace.py",
    "04_opencode_hello.py",
]

SCRIPT_RUNS_ROOT = Path(__file__).resolve().parent / "runs"


def run_script(name: str, extra_arg: str | None = None) -> int:
    script = Path(__file__).resolve().parent / name
    print(f"\n=== Запуск {name} ===")
    cmd = [sys.executable, str(script)]
    if extra_arg is not None:
        cmd.append(extra_arg)
    result = subprocess.run(
        cmd,
        cwd=Path(__file__).resolve().parent,
    )
    if result.returncode != 0:
        print(f"[05] {name} завершился с кодом {result.returncode}")
    else:
        print(f"[05] {name} ок")
    return result.returncode


def _latest_workspace() -> Path | None:
    if not SCRIPT_RUNS_ROOT.is_dir():
        return None
    dirs = [p for p in SCRIPT_RUNS_ROOT.iterdir() if p.is_dir()]
    if not dirs:
        return None
    return max(dirs, key=lambda p: p.stat().st_mtime)


def main() -> None:
    print(f"[05] Полный воркфлоу для игры: {GAME_TITLE!r}")
    for name in SCRIPTS[:3]:
        run_script(name)

    ws = _latest_workspace()
    if ws is None:
        print("[05] Не найден воркспейс после запуска 03 — пропускаем 04")
    else:
        run_script("04_opencode_hello.py", str(ws))

    print("\n[05] Полный воркфлоу завершён.")


if __name__ == "__main__":
    main()
