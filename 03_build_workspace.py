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

from config import (
    GAME_DESCRIPTION,
    GAME_CHAPTERS,
    SCRIPT_RUNS_ROOT,
    MASTER_KEY_B64,
)


def main(bible: Bible | None = None) -> Path:
    if bible is None:
        from app.bible.fixtures import canonical_bible_payload

        bible = Bible.model_validate(canonical_bible_payload())

    run_id = uuid.uuid4()
    run_root = SCRIPT_RUNS_ROOT / str(run_id)

    catalog = PromptCatalog()
    builder = WorkspaceBuilder(catalog)

    # opencode-конфиг без реального ключа: в файле только плейсхолдер env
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
