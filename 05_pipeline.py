"""5. Пайплайн генерации кода: юнит → глава → игра, финальные гейты.

Берёт ран, собранный 03_build_workspace.py, и прогоняет его через
GenerationPipeline — тот же вызов, что делает RunService. Стадия изображений
отключена: она вынесена в 06_imagegen.py.

Агент исполняется в docker-образе SANDBOX_IMAGE. Каталог ранов скриптов
монтируется в него как SANDBOX_RUN_VOLUME (в /runs), поэтому песочница видит
те же файлы, что и хост. Ключ агент берёт из env LLM_API_KEY — только в
окружение песочницы, в файлы рана не пишется (D45).

Путь рана можно передать аргументом; без аргумента берётся последний
собранный ран из .scripts/runs/. Каждый запуск агента ограничен
AGENT_RUN_TIMEOUT_SECONDS (timeout внутри контейнера).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from collections.abc import Mapping
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

SANDBOX_IMAGE = "renpy-sandbox:dev"

SCRIPT_RUNS_ROOT = Path(__file__).resolve().parent / "runs"
RUN_ROOT = "/runs"
AGENT_RUN_TIMEOUT_SECONDS = 1800.0
STD_INPUT_HANDLE = -10
_NULL_STDIN = None

from app.agent.runner import (
    AgentError,
    AgentRunResult,
    OutputCallback,
    SandboxAgentRunner,
)
from app.bible.schema import Bible
from app.llm.agent_config import API_KEY_ENV
from app.pipeline.events import PollTimeout, RunEventLog
from app.pipeline.runner import GenerationPipeline, PipelineConfig
from app.pipeline.workspace import BuiltWorkspace
from app.prompts.catalog import PromptCatalog


def _close_stdin() -> None:
    """Дочерние процессы получают закрытый stdin.

    Раннер стартует контейнер с --interactive и передаёт ему stdin скрипта.
    Из консоли он не закрывается никогда, и opencode ждёт его EOF бесконечно.
    """
    global _NULL_STDIN
    _NULL_STDIN = open(os.devnull, "rb")
    if os.name == "nt":
        import ctypes
        import msvcrt

        handle = msvcrt.get_osfhandle(_NULL_STDIN.fileno())
        os.set_handle_inheritable(handle, True)
        set_std_handle = ctypes.windll.kernel32.SetStdHandle
        if not set_std_handle(STD_INPUT_HANDLE, ctypes.c_void_p(handle)):
            raise ctypes.WinError()
    else:
        os.dup2(_NULL_STDIN.fileno(), 0)


def _inside_volume(workspace: str) -> str:
    """Путь воркспейса на хосте → путь того же каталога внутри тома /runs."""
    try:
        relative = Path(workspace).resolve().relative_to(SCRIPT_RUNS_ROOT.resolve())
    except ValueError as exc:
        raise AgentError(
            f"Воркспейс вне каталога ранов {SCRIPT_RUNS_ROOT}: {workspace}"
        ) from exc
    return f"{RUN_ROOT}/{relative.as_posix()}"


class HostSandboxAgentRunner(SandboxAgentRunner):
    """SandboxAgentRunner для запуска пайплайна с хоста.

    Пайплайн передаёт агенту путь воркспейса на хосте, а контейнеру нужен
    путь внутри тома (/runs/...). Переводит путь и сам задаёт TRUSTED_MANIFEST:
    путь от раннера на Windows получается с обратными слэшами.
    """

    def run_command(
        self,
        argv: list[str],
        workspace: str,
        env: Mapping[str, str] | None = None,
        on_output: OutputCallback | None = None,
    ) -> AgentRunResult:
        inside = _inside_volume(workspace)
        sandbox_env = dict(env or {})
        sandbox_env.setdefault("RUN_WORKSPACE", inside)
        sandbox_env.setdefault(
            "TRUSTED_MANIFEST", f"{inside.rsplit('/', 1)[0]}/trusted.json"
        )
        # Лимит времени держит timeout внутри контейнера: лимит раннера срабатывает
        # только после конца вывода и от зависания не спасает.
        capped = [
            "timeout", "-k", "5", str(int(AGENT_RUN_TIMEOUT_SECONDS)), *argv
        ]
        return super().run_command(capped, inside, sandbox_env, on_output)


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


def _print_events_live(event_log: RunEventLog) -> threading.Thread:
    def follow() -> None:
        subscription = event_log.subscribe()
        while True:
            try:
                event = subscription.poll(timeout=0.5)
            except PollTimeout:
                continue
            if event is None:
                return
            print(f"[05] [{event.kind}] {event.message[:200]}", flush=True)

    thread = threading.Thread(target=follow, daemon=True)
    thread.start()
    return thread


def main(argument: str | None = None) -> int:
    _close_stdin()
    api_key = os.environ.get(API_KEY_ENV)
    if not api_key:
        print(f"[05] В env нет {API_KEY_ENV}: он нужен агенту, в файлы рана ключ не пишется")
        return 1
    run_root = _resolve_run_root(argument)
    if run_root is None:
        print("[05] Ран не найден — запустите 03_build_workspace.py")
        return 1
    workspace = run_root / "workspace"
    trusted = json.loads((run_root / "trusted.json").read_text(encoding="utf-8"))
    bible = Bible.model_validate_json(
        (workspace / "bible.json").read_text(encoding="utf-8")
    )

    # Раннер читает путь к тому ранов из окружения процесса.
    os.environ["SANDBOX_RUN_VOLUME"] = SCRIPT_RUNS_ROOT.as_posix()
    event_log = RunEventLog()
    pipeline = GenerationPipeline(
        HostSandboxAgentRunner(
            SANDBOX_IMAGE,
            run_root=RUN_ROOT,
            backend="docker",
            timeout_seconds=AGENT_RUN_TIMEOUT_SECONDS,
        ),
        PromptCatalog(),
        bible,
        BuiltWorkspace(run_root=run_root, workspace=workspace, trusted=trusted),
        PipelineConfig(),
        event_log,
        agent_env={API_KEY_ENV: api_key},
    )
    follower = _print_events_live(event_log)
    print(f"[05] Пайплайн запущен, ран: {run_root.name}")
    try:
        outcome = pipeline.execute()
    except (AgentError, OSError, subprocess.TimeoutExpired) as exc:
        event_log.close()
        follower.join(timeout=3)
        print(f"[05] Запуск агента не состоялся: {type(exc).__name__}: {exc}")
        return 1
    event_log.close()
    follower.join(timeout=3)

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
