"""3. Собрать воркспейс запуска (шаблон + библия + trusted-хеши + opencode.json).

В opencode.json ключ — только плейсхолдер {env:LLM_API_KEY}; расшифрованное
значение не попадает в файлы воркспейса (инвариант D45).
"""
from __future__ import annotations

import uuid
from pathlib import Path

from app.bible.schema import Bible
from app.pipeline.workspace import WorkspaceBuilder
from app.prompts.catalog import PromptCatalog
from app.llm.agent_config import build_workspace_opencode_config
from app.services.providers import get_provider

from config import GAME_DESCRIPTION, GAME_CHAPTERS, SCRIPT_RUNS_ROOT


def main(bible: Bible | None = None) -> Path:
    if bible is None:
        bible = Bible(
            title="Тестовая новелла",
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
                {"kind": "sprite", "path": "game/images/alice/alice casual smile.png", "character_id": "alice", "outfit": "casual", "expression": "smile"},
                {"kind": "sprite", "path": "game/images/alice/alice casual frown.png", "character_id": "alice", "outfit": "casual", "expression": "frown"},
            ],
        )

    run_id = uuid.uuid4()
    run_root = SCRIPT_RUNS_ROOT / str(run_id)

    catalog = PromptCatalog()
    builder = WorkspaceBuilder(catalog)

    provider = get_provider("openai")
    opencode_config = build_workspace_opencode_config(
        provider,
        {"codegen": "gpt-5"},
    )

    built = builder.build(
        run_root=run_root,
        bible=bible,
        description=GAME_DESCRIPTION,
        chapters=GAME_CHAPTERS,
        opencode_config=opencode_config,
    )
    print(f"[03] Воркспейс собран: {built.workspace}")
    print(f"       trusted-файлов: {len(built.trusted)}")
    print(f"       RUN_ID={run_id}")
    return built


if __name__ == "__main__":
    main()
