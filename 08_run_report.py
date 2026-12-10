"""8. Создание запуска генерации: RunService.create_run → RunReport.

Повторяет POST /api/games/{id}/generate: игра с валидной спекой и
сохранённый токен → GameVersion-снапшот + RunReport со статусом running.
Само исполнение рана (start_execution) не запускается: ему нужны агент
и настоящий LLM-ключ.

Игра и токен лежат в той же SQLite, что в 01_create_game.py. Если токена в
хранилище нет, скрипт кладёт заглушку: без токена create_run отказывает.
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

PLACEHOLDER_PROVIDER = "openai"
PLACEHOLDER_TOKEN = "sk-script-placeholder"

MASTER_KEY_B64 = base64.b64encode(b"\x00" * 32).decode("ascii")

SCRIPT_DB_PATH = Path(__file__).resolve().parent / "runs" / "workflow.db"
SCRIPT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
SCRIPT_DATABASE_URL = f"sqlite+pysqlite:///{SCRIPT_DB_PATH}"

from app.agent.runner import SandboxAgentRunner
from app.api.dto import GameCreateDTO
from app.config import Settings
from app.crypto.envelope import EnvelopeCipher
from app.db.base import Base
from app.db.engine import create_db_engine, create_session_factory
from app.llm.client import LLMClient
from app.llm.factory import client_for_token
from app.services.games import GameService
from app.services.providers import get_provider
from app.services.runs import RunRegistry, RunService
from app.services.storage import ArtifactStorage
from app.services.token_vault import TokenVault


def main() -> int:
    settings = Settings(
        database_url=SCRIPT_DATABASE_URL, master_key=MASTER_KEY_B64
    )
    engine = create_db_engine(settings.database_url)
    Base.metadata.create_all(engine)
    session_factory = create_session_factory(engine)
    cipher = EnvelopeCipher(settings.master_key_bytes)

    with session_factory() as session:
        game_service = GameService(session, settings.spec_limits)
        game = next(
            (item for item in game_service.list_all() if item.title == GAME_TITLE),
            None,
        )
        if game is None:
            game = game_service.create(
                GameCreateDTO(
                    title=GAME_TITLE,
                    description=GAME_DESCRIPTION,
                    chapters=GAME_CHAPTERS,
                )
            )
        vault = TokenVault(session, cipher)
        token = vault.get_active()
        if token is None:
            token = vault.save(PLACEHOLDER_PROVIDER, PLACEHOLDER_TOKEN)
        print(f"[08] Игра: {game.id} | токен в хранилище: {token.mask}")

    def agent_factory() -> SandboxAgentRunner:
        return SandboxAgentRunner(settings.sandbox_image, run_root=settings.runs_dir)

    def llm_client_factory() -> LLMClient:
        with session_factory() as session:
            record = TokenVault(session, cipher).get_active()
        if record is None:
            raise RuntimeError("LLM-токен не сохранён")
        return client_for_token(record, cipher, settings)

    run_service = RunService(
        session_factory,
        ArtifactStorage.from_settings(settings),
        settings,
        RunRegistry(),
        agent_factory=agent_factory,
        llm_client_factory=llm_client_factory,
        runs_root=Path(settings.runs_dir),
    )
    report = run_service.create_run(game.id)
    print(
        f"[08] RunReport: {report.id} | статус: {report.status}"
        f" | версия: {report.version_id}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
