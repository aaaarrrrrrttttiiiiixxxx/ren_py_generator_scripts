"""2. Собрать библию хардкодом (без моков, без сети, без LLM).

Конструирует объект Bible прямо в коде — реальный класс, реальная схема,
никаких MockClient и фикстур.
Использует Bible из app.bible.schema.
"""
from __future__ import annotations

import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

GAME_TITLE = "Тестовая новелла"

from app.bible.schema import Bible


def main() -> Bible:
    bible = Bible(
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
    print(f"[02] Библия собрана хардкодом:")
    print(f"       юнитов: {len(bible.units)}")
    print(f"       персонажей: {len(bible.characters)}")
    print(f"       локаций: {len(bible.locations)}")
    print(f"       картинок в манифесте: {len(bible.image_manifest)}")
    for u in bible.units:
        print(f"       юнит {u.id}: {u.title} — {u.summary}")
    return bible


if __name__ == "__main__":
    main()
