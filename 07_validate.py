"""7. Проверки воркспейса: trusted-хеши + DSL-гейт + статические проверки.

Повторяет финальные гейты пайплайна (GenerationPipeline._finalize_checks):
verify_trusted и WorkspaceChecks — целостность trusted-файлов шаблона,
запрет Python вне trusted, разрешимость call/jump, картинки манифеста,
достижимость entry-label'ов юнитов из label start.

Путь рана можно передать аргументом; без аргумента берётся последний
собранный ран из .scripts/runs/. Код выхода 1 — проверки красные.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

SCRIPT_RUNS_ROOT = Path(__file__).resolve().parent / "runs"

from app.bible.schema import Bible
from app.pipeline.workspace import verify_trusted
from app.validator.checks import WorkspaceChecks
from app.validator.rules import ValidatorRules


def _is_built(run_root: Path) -> bool:
    return (run_root / "trusted.json").is_file() and (
        run_root / "workspace" / "bible.json"
    ).is_file()


def _resolve_run_root(argument: str | None) -> Path | None:
    if argument:
        candidate = Path(argument)
        return candidate if _is_built(candidate) else None
    if not SCRIPT_RUNS_ROOT.is_dir():
        return None
    built = [path for path in SCRIPT_RUNS_ROOT.iterdir() if _is_built(path)]
    return max(built, key=lambda path: path.stat().st_mtime) if built else None


def main(argument: str | None = None) -> int:
    run_root = _resolve_run_root(argument)
    if run_root is None:
        print("[07] Ран не найден — запустите 03_build_workspace.py")
        return 1
    workspace = run_root / "workspace"
    trusted = json.loads((run_root / "trusted.json").read_text(encoding="utf-8"))
    bible = Bible.model_validate_json(
        (workspace / "bible.json").read_text(encoding="utf-8")
    )
    print(f"[07] Ран: {run_root.name}")

    mismatched = verify_trusted(workspace, trusted)
    if mismatched:
        print("[07] Trusted-файлы шаблона изменены: " + ", ".join(mismatched))
        return 1

    issues = WorkspaceChecks(
        workspace, bible, ValidatorRules(), frozenset(trusted)
    ).run()
    if not issues:
        print("[07] Проверки зелёные")
        return 0
    print(f"[07] Проблем: {len(issues)}")
    for issue in issues:
        print(f"[07]   [{issue.code}] {issue.render()}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))
