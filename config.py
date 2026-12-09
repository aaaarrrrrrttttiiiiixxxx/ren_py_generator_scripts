"""Общие настройки скриптов workflow.

Всё захардкожено — никакого input(). Папка игнорируется основным репозиторием
(.gitignore) и ведёт свой git.
"""
from __future__ import annotations

import base64
import sys
from pathlib import Path

# Корень основного проекта (на уровень выше .scripts)
ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"

# Импортировать app.* из backend/
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

# --- Хардкодные данные игры ---
GAME_TITLE = "Тестовая новелла"
GAME_DESCRIPTION = "История о роботе, который хочет стать человеком."
GAME_CHAPTERS = ["Глава 1: Пробуждение", "Глава 2: Поиск", "Глава 3: Выбор"]

# --- Мастер-ключ envelope-шифрования (базовый64, 32 байта) ---
MASTER_KEY_B64 = base64.b64encode(b"\x00" * 32).decode("ascii")

# --- Временная файловая БД для скриптов (не трогает основной стек/Postgres) ---
SCRIPT_DB_PATH = ROOT / ".scripts" / "runs" / "workflow.db"
SCRIPT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
SCRIPT_DATABASE_URL = f"sqlite+pysqlite:///{SCRIPT_DB_PATH}"

# --- Куда складывать воркспейсы ранов ---
SCRIPT_RUNS_ROOT = ROOT / ".scripts" / "runs"
SCRIPT_RUNS_ROOT.mkdir(parents=True, exist_ok=True)

# --- sandbox-runner (dev-стек), захардкожено ---
SANDBOX_SPAWN_URL = "http://localhost:8010/spawn"
SANDBOX_IMAGE = "renpy-sandbox:dev"
