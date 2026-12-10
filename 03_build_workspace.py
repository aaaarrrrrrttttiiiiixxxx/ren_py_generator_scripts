"""3. Собрать воркспейс рана: шаблон + библия + trusted-хеши + opencode.json.

Повторяет шаг RunService перед пайплайном: WorkspaceBuilder.build(...).
В opencode.json ключ — плейсхолдер {env:LLM_API_KEY}, значение в файлы
воркспейса не попадает (D45).

Печатает путь рана — его принимают скрипты 05, 06 и 07.
"""
from __future__ import annotations

import sys
import uuid
from dataclasses import replace
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

GAME_TITLE = "Тестовая новелла"
GAME_DESCRIPTION = "История о роботе, который хочет стать человеком."
GAME_CHAPTERS = ["Глава 1: Пробуждение", "Глава 2: Поиск", "Глава 3: Выбор"]
# Меняются вместе. Ключ — подписка на кодинг: она работает только через эндпоинт
# подписок, общий api/paas/v4 отвечает 429 с кодом 1113 «нет пакета ресурсов».
PROVIDER_ID = "zhipu"
PROVIDER_BASE_URL = "https://open.bigmodel.cn/api/coding/paas/v4"

SCRIPT_RUNS_ROOT = Path(__file__).resolve().parent / "runs"

from app.bible.schema import Bible
from app.llm.agent_config import build_workspace_opencode_config
from app.pipeline.workspace import WorkspaceBuilder
from app.prompts.catalog import PromptCatalog
from app.services.providers import DEFAULT_TASK_MODELS, get_provider


def _bible() -> Bible:
    return Bible(
        title=GAME_TITLE,
        setting="Небольшой издательский офис в современном городе",
        style="Спокойный нуар с юмором",
        characters=[
            {
                "id": "alice",
                "name": "Алиса",
                "role": "редактор",
                "description": "Скептичная редакторша с острым языком",
                "outfits": [{"id": "casual", "name": "Повседневный"}],
                "expressions": ["smile", "frown"],
            }
        ],
        state_vars=[
            {"name": "trust", "default": 0, "description": "Доверие Алисы к героине"}
        ],
        locations=[
            {
                "id": "office",
                "name": "Офис",
                "description": "Заставленный рукописями кабинет",
            }
        ],
        units=[
            {
                "id": "unit_1",
                "title": "Знакомство",
                "summary": "Героиня приходит в офис и знакомится с Алисой",
                "entry_label": "unit_1_start",
                "labels": [{"name": "unit_1_intro", "summary": "Вводная сцена"}],
            }
        ],
        image_manifest=[
            {"kind": "bg", "path": "game/images/bg/office.png", "location_id": "office"},
            {
                "kind": "sprite",
                "path": "game/images/alice/alice casual smile.png",
                "character_id": "alice",
                "outfit": "casual",
                "expression": "smile",
            },
            {
                "kind": "sprite",
                "path": "game/images/alice/alice casual frown.png",
                "character_id": "alice",
                "outfit": "casual",
                "expression": "frown",
            },
        ],
    )


def main() -> int:
    run_root = SCRIPT_RUNS_ROOT / str(uuid.uuid4())
    provider = replace(get_provider(PROVIDER_ID), base_url=PROVIDER_BASE_URL)
    built = WorkspaceBuilder(PromptCatalog()).build(
        run_root,
        _bible(),
        GAME_DESCRIPTION,
        GAME_CHAPTERS,
        opencode_config=build_workspace_opencode_config(
            provider, DEFAULT_TASK_MODELS[provider.id]
        ),
    )
    print(f"[03] Воркспейс собран: {built.workspace}")
    print(f"[03] trusted-файлов: {len(built.trusted)}")
    print(f"[03] RUN_ROOT={run_root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
