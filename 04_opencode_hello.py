"""4. Запуск агента в песочнице: SandboxAgentRunner → opencode run "hello world".

Два шага, оба настоящие:
1. opencode --version внутри образа — Docker, образ и монтирование каталога
   ранов работают;
2. opencode run "hello world" — агент отвечает через LLM, лимит TIMEOUT_SECONDS.

Ключ агент берёт из env LLM_API_KEY: в opencode.json он подставляется как
{env:LLM_API_KEY}, в файлы воркспейса не пишется (D45). PROVIDER_ID и
PROVIDER_BASE_URL должны соответствовать ключу.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

SANDBOX_IMAGE = "renpy-sandbox:dev"

# Меняются вместе. Ключ — подписка на кодинг: она работает только через эндпоинт
# подписок, общий api/paas/v4 отвечает 429 с кодом 1113 «нет пакета ресурсов».
PROVIDER_ID = "zhipu"
PROVIDER_BASE_URL = "https://open.bigmodel.cn/api/coding/paas/v4"

SCRIPT_RUNS_ROOT = Path(__file__).resolve().parent / "runs"
RUN_ROOT = "/runs"
HELLO_RUN = "hello"
WORKSPACE = f"{RUN_ROOT}/{HELLO_RUN}/workspace"
PROMPT = "hello world"
TIMEOUT_SECONDS = 120.0
STD_INPUT_HANDLE = -10
_NULL_STDIN = None

from app.agent.runner import OPENCODE_ARGV, AgentError, SandboxAgentRunner
from app.llm.agent_config import API_KEY_ENV, build_workspace_opencode_config
from app.services.providers import DEFAULT_TASK_MODELS, get_provider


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


def _prepare_workspace() -> None:
    """Минимальный воркспейс: opencode.json и пустой trusted-манифест рядом."""
    hello_root = SCRIPT_RUNS_ROOT / HELLO_RUN
    workspace = hello_root / "workspace"
    workspace.mkdir(parents=True, exist_ok=True)
    (hello_root / "trusted.json").write_text("{}", encoding="utf-8")
    provider = replace(get_provider(PROVIDER_ID), base_url=PROVIDER_BASE_URL)
    opencode_config = build_workspace_opencode_config(
        provider, DEFAULT_TASK_MODELS[provider.id]
    )
    (workspace / "opencode.json").write_text(
        json.dumps(opencode_config, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def main() -> int:
    _close_stdin()
    _prepare_workspace()
    # Раннер читает путь к тому ранов из окружения процесса.
    os.environ["SANDBOX_RUN_VOLUME"] = SCRIPT_RUNS_ROOT.as_posix()
    runner = SandboxAgentRunner(
        SANDBOX_IMAGE, run_root=RUN_ROOT, backend="docker", timeout_seconds=TIMEOUT_SECONDS
    )
    # TRUSTED_MANIFEST задаём явно: путь от раннера на Windows содержит обратные слэши.
    sandbox_env = {"TRUSTED_MANIFEST": f"{RUN_ROOT}/{HELLO_RUN}/trusted.json"}

    try:
        version = runner.run_command(["opencode", "--version"], WORKSPACE, sandbox_env)
    except (AgentError, OSError, subprocess.TimeoutExpired) as exc:
        print(f"[04] Песочница не стартует: {type(exc).__name__}: {exc}")
        return 1
    if version.exit_code != 0:
        print(f"[04] Песочница не стартует (exit {version.exit_code}):")
        print(version.output.strip()[:500])
        return 1
    print(f"[04] Песочница: opencode {version.output.strip()} | {SANDBOX_IMAGE}")

    api_key = os.environ.get(API_KEY_ENV)
    if not api_key:
        print(f"[04] В env нет {API_KEY_ENV}: он нужен агенту, в файлы воркспейса ключ не пишется")
        return 1

    print(f"[04] opencode run {PROMPT!r} | провайдер: {PROVIDER_ID}")
    # Лимит времени держит timeout внутри контейнера: лимит раннера срабатывает
    # только после конца вывода и от зависания не спасает.
    command = ["timeout", "-k", "5", str(int(TIMEOUT_SECONDS)), *OPENCODE_ARGV, PROMPT]
    try:
        result = runner.run_command(
            command, WORKSPACE, {**sandbox_env, API_KEY_ENV: api_key}
        )
    except (AgentError, OSError, subprocess.TimeoutExpired) as exc:
        print(f"[04] Запуск агента не состоялся: {type(exc).__name__}: {exc}")
        return 1
    if result.output:
        print(result.output)
    if result.exit_code in (124, 137):
        print(f"[04] Агент не завершился за {TIMEOUT_SECONDS:.0f} с и остановлен")
    print(f"[04] exit_code={result.exit_code}")
    return result.exit_code


if __name__ == "__main__":
    sys.exit(main())
