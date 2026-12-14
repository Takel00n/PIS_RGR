"""Доступ до БД для API: обгортка над core.sql із перетворенням помилок на HTTP-коди."""
import math

from fastapi import HTTPException
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from core import sql


def rows(name: str, **params) -> list[dict]:
    try:
        df = sql.run(name, **params)
    except OperationalError as e:
        raise HTTPException(503, detail="База даних недоступна") from e
    except SQLAlchemyError as e:
        raise HTTPException(500, detail=f"Помилка виконання запиту {name}") from e
    out = df.astype(object).where(df.notna(), None).to_dict("records")
    for r in out:  # NaN → None, Decimal → float для JSON
        for k, v in r.items():
            if isinstance(v, float) and math.isnan(v):
                r[k] = None
            elif v is not None and type(v).__name__ == "Decimal":
                r[k] = float(v)
    return out


def envelope(items: list[dict], **filters) -> dict:
    return {"count": len(items), "filters": filters, "items": items}
