"""Спільний модуль виконання іменованих SQL-запитів з каталогу queries/.

Використовується бекендом (FastAPI), дашбордом у режимі DATA_MODE=db (РГР 3)
і скриптами аналізу. Параметри передаються як :name і підставляються драйвером,
тому SQL-ін'єкції через фільтри неможливі.
"""
import os
import re
from functools import lru_cache
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

QUERY_DIR = Path(os.getenv("QUERY_DIR", Path(__file__).resolve().parent.parent / "queries"))
DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql+psycopg2://releasepulse:releasepulse@localhost:5432/releasepulse")
PARAM = re.compile(r"(?<!:):([a-z_]+)")


@lru_cache
def engine() -> Engine:
    return create_engine(DATABASE_URL, pool_pre_ping=True, pool_size=5)


@lru_cache
def load(name: str) -> str:
    path = QUERY_DIR / f"{name}.sql"
    if not path.exists():
        raise KeyError(f"Невідомий запит: {name}")
    return path.read_text(encoding="utf-8")


def params_of(name: str) -> set[str]:
    sql = re.sub(r"--.*", "", load(name))
    return set(PARAM.findall(sql))


def run(name: str, **params) -> pd.DataFrame:
    """Виконує запит queries/<name>.sql; зайві параметри відкидаються, відсутні — помилка."""
    need = params_of(name)
    missing = need - params.keys()
    if missing:
        raise ValueError(f"{name}: не передано параметри {sorted(missing)}")
    with engine().connect() as con:
        return pd.read_sql(text(load(name)), con, params={k: params[k] for k in need})
