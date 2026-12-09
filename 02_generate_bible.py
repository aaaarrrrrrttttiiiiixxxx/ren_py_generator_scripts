"""2. Сгенерировать библию через MockClient (без сети и без реального токена).

Используется каноничная фикстура библии — аналог LLM_MOCK_ENABLED в dev-стеке.
"""
from __future__ import annotations

from app.bible.generator import BibleGenerator
from app.bible.fixtures import canonical_bible_payload
from app.bible.schema import Bible
from app.llm.mock import MockClient
from app.prompts.catalog import PromptCatalog

from config import GAME_DESCRIPTION, GAME_CHAPTERS


def main() -> Bible:
    fixtures = {Bible: lambda _prompt: canonical_bible_payload()}
    client = MockClient(structured_fixtures=fixtures)
    generator = BibleGenerator(client, PromptCatalog(), attempts=1)
    result = generator.generate(GAME_DESCRIPTION, GAME_CHAPTERS)
    bible = result.bible
    print(f"[02] Библия готова:")
    print(f"       юнитов: {len(bible.units)}")
    print(f"       персонажей: {len(bible.characters)}")
    print(f"       локаций: {len(bible.locations)}")
    print(f"       картинок в манифесте: {len(bible.image_manifest)}")
    for u in bible.units:
        print(f"       юнит {u.id}: {u.title} — {u.summary}")
    return bible


if __name__ == "__main__":
    main()
