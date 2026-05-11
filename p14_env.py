from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

_P14_ROOT = Path(__file__).resolve().parent
_ENV_P14 = _P14_ROOT / ".env"
_ENV_P11 = _P14_ROOT.parent / "Project_1.1" / ".env"


def load_p14_dotenv() -> Path | None:
    """Подгружает переменные окружения. Возвращает путь к использованному .env или None."""
    if _ENV_P14.is_file():
        load_dotenv(_ENV_P14, override=True)
        return _ENV_P14
    if _ENV_P11.is_file():
        load_dotenv(_ENV_P11, override=False)
        return _ENV_P11
    return None


def postgres_connect_kwargs() -> dict:
    """Параметры psycopg2.connect из окружения (после load_p14_dotenv)."""
    return {
        "host": os.getenv("POSTGRES_HOST", "localhost").strip(),
        "port": int(os.getenv("POSTGRES_PORT", "5432")),
        "dbname": os.getenv("POSTGRES_DB", "bank_ds").strip(),
        "user": os.getenv("POSTGRES_USER", "postgres").strip(),
        "password": os.getenv("POSTGRES_PASSWORD", "").strip() or "postgres",
    }
