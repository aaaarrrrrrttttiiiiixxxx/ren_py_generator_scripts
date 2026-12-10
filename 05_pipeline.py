"""5. Пайплайн генерации кода: юнит → глава → игра, финальные гейты.

Берёт ран, собранный 03_build_workspace.py, и прогоняет его через
GenerationPipeline — тот же вызов, что делает RunService. Стадия изображений
отключена: она вынесена в 06_imagegen.py.

Агент запускает SandboxAgentRunner; бэкенд он берёт из env SANDBOX_BACKEND
(local | docker | k8s, по умолчанию docker) — как приложение.

Путь рана можно передать аргументом; без аргумента берётся последний
собранный ран из .scripts/runs/.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

SANDBOX_IMAGE = "renpy-sandbox:dev"
RUN_ROOT = "/runs"

SCRIPT_RUNS_ROOT = Path(__file__).resolve().parent / "runs"

from app.agent.runner import AgentError, SandboxAgentRunner
from app.bible.schema import Bible
from app.pipeline.events import RunEventLog
from app.pipeline.runner import GenerationPipeline, PipelineConfig
from app.pipeline.workspace import BuiltWorkspace
from app.prompts.catalog import PromptCatalog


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


def _print_events(event_log: RunEventLog) -> None:
    for event in event_log.events:
        print(f"[05] [{event.kind}] {event.message[:200]}")


def main(argument: str | None = None) -> int:
    run_root = _resolve_run_root(argument)
    if run_root is None:
        print("[05] Ран не найден — запустите 03_build_workspace.py")
        return 1
    workspace = run_root / "workspace"
    trusted = json.loads((run_root / "trusted.json").read_text(encoding="utf-8"))
    bible = Bible.model_validate_json(
        (workspace / "bible.json").read_text(encoding="utf-8")
    )

    event_log = RunEventLog()
    pipeline = GenerationPipeline(
        SandboxAgentRunner(SANDBOX_IMAGE, run_root=RUN_ROOT),
        PromptCatalog(),
        bible,
        BuiltWorkspace(run_root=run_root, workspace=workspace, trusted=trusted),
        PipelineConfig(),
        event_log,
    )
    print(f"[05] Пайплайн запущен, ран: {run_root.name}")
    try:
        outcome = pipeline.execute()
    except (AgentError, OSError, subprocess.TimeoutExpired) as exc:
        _print_events(event_log)
        print(f"[05] Запуск агента не состоялся: {type(exc).__name__}: {exc}")
        return 1
    _print_events(event_log)
    print(f"[05] Статус: {outcome.status} — {outcome.reason}")
    for execution in outcome.executions:
        print(
            f"[05]   {execution.stage}, попытка {execution.attempt}:"
            f" exit {execution.exit_code}"
        )
    print(f"[05] Расход токенов: {outcome.usage.total_tokens}")
    for issue in outcome.check_issues:
        print(f"[05]   {issue}")
    return 0 if outcome.status == "succeeded" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))
