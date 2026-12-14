"""Спільні параметри й перевірки запитів (коди 400 і 404)."""
from datetime import date
from functools import lru_cache

from fastapi import HTTPException, Query

from .db import rows


@lru_cache(maxsize=1)
def _regions() -> tuple[str, ...]:
    return tuple(r["region"] for r in rows("meta_filters"))


def region_param(region: str = Query("Global", description="Регіон чарту, напр. Global, Ukraine")) -> str:
    if region not in _regions():
        raise HTTPException(400, detail=f"Невідомий регіон «{region}». Доступні: {', '.join(_regions())}")
    return region


def period(date_from: date = Query(date(2021, 1, 1), description="Початок періоду"),
           date_to: date = Query(date(2021, 12, 31), description="Кінець періоду")) -> tuple[date, date]:
    if date_from > date_to:
        raise HTTPException(400, detail="date_from не може бути пізніше за date_to")
    return date_from, date_to


def existing_artist(artist_id: int) -> dict:
    found = rows("meta_artist", artist_id=artist_id)
    if not found:
        raise HTTPException(404, detail=f"Артиста з id={artist_id} не існує")
    return found[0]
