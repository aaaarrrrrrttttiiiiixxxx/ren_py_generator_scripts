"""Общие настройки скриптов workflow.

Всё захардкожено — никакого input(), никаких моков и фейков.
"""
from __future__ import annotations

import base64
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"

if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

GAME_TITLE = "Тестовая новелла"
GAME_DESCRIPTION = "История о роботе, который хочет стать человеком."
GAME_CHAPTERS = ["Глава 1: Пробуждение", "Глава 2: Поиск", "Глава 3: Выбор"]

MASTER_KEY_B64 = base64.b64encode(b"\x00" * 32).decode("ascii")

SCRIPT_DB_PATH = ROOT / ".scripts" / "runs" / "workflow.db"
SCRIPT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
SCRIPT_DATABASE_URL = f"sqlite+pysqlite:///{SCRIPT_DB_PATH}"

SCRIPT_RUNS_ROOT = ROOT / ".scripts" / "runs"
SCRIPT_RUNS_ROOT.mkdir(parents=True, exist_ok=True)

SANDBOX_SPAWN_URL = "http://localhost:8010/spawn"
SANDBOX_IMAGE = "renpy-sandbox:dev"
