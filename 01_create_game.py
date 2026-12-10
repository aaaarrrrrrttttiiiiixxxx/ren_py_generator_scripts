"""1. Создать игру в БД (хардкод спеки).

Временная файловая SQLite — не трогает основной стек и его Postgres.
Использует GameService из app.services.games.
"""
from __future__ import annotations

import base64
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

GAME_TITLE = "Тестовая новелла"
GAME_DESCRIPTION = "История о роботе, который хочет стать человеком."
GAME_CHAPTERS = ["Глава 1: Пробуждение", "Глава 2: Поиск", "Глава 3: Выбор"]

MASTER_KEY_B64 = base64.b64encode(b"\x00" * 32).decode("ascii")

SCRIPT_DB_PATH = Path(__file__).resolve().parent / "runs" / "workflow.db"
SCRIPT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
SCRIPT_DATABASE_URL = f"sqlite+pysqlite:///{SCRIPT_DB_PATH}"

from app.config import Settings
from app.db.base import Base
from app.db.engine import create_db_engine, create_session_factory
from app.services.games import GameService
from app.api.dto import GameCreateDTO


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
