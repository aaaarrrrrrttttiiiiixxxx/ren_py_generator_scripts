"""1. Создать игру в БД (хардкод спеки).

Работает с временной файловой SQLite — не трогает основной стек и его Postgres.
"""
from __future__ import annotations

from app.config import Settings
from app.db.engine import create_db_engine, create_session_factory
from app.db.base import Base
from app.services.games import GameService
from app.api.dto import GameCreateDTO

from config import (
    GAME_TITLE,
    GAME_DESCRIPTION,
    GAME_CHAPTERS,
    SCRIPT_DATABASE_URL,
    MASTER_KEY_B64,
)


def main() -> str:
    settings = Settings(
        database_url=SCRIPT_DATABASE_URL,
        master_key=MASTER_KEY_B64,
    )
    engine = create_db_engine(settings.database_url)
    Base.metadata.create_all(engine)

    session_factory = create_session_factory(engine)
    with session_factory() as session:
        service = GameService(session, settings.spec_limits)
        existing = next(
            (g for g in service.list_all() if g.title == GAME_TITLE), None
        )
        if existing:
            game = existing
            print(f"[01] Игра уже существует: id={game.id}")
        else:
            game = service.create(
                GameCreateDTO(
                    title=GAME_TITLE,
                    description=GAME_DESCRIPTION,
                    chapters=GAME_CHAPTERS,
                )
            )
            print(f"[01] Создана игра: id={game.id}, title={game.title}")
        print(f"[01] GAME_ID={game.id}")
        return str(game.id)


if __name__ == "__main__":
    main()
