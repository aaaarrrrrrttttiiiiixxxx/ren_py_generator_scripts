"""9. Общий прогон: скрипты 01–08 по порядку, каждый отдельным процессом.

Упавший шаг не останавливает остальные — в конце сводка по всем этапам.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPTS = [
    "01_create_game.py",
    "02_generate_bible.py",
    "03_build_workspace.py",
    "04_opencode_hello.py",
    "05_pipeline.py",
    "06_imagegen.py",
    "07_validate.py",
    "08_run_report.py",
]


def main() -> int:
    here = Path(__file__).resolve().parent
    results: list[tuple[str, int]] = []
    for name in SCRIPTS:
        print(f"\n=== {name} ===")
        code = subprocess.run([sys.executable, str(here / name)], cwd=here).returncode
        results.append((name, code))

    print("\n=== Сводка ===")
    for name, code in results:
        print(f"[09] {'ок' if code == 0 else f'код {code}'}\t{name}")
    return 0 if all(code == 0 for _, code in results) else 1


if __name__ == "__main__":
    sys.exit(main())
