"""Чарти: топ треків і тижнева динаміка артиста (Use Case «переглянути динаміку релізу»)."""
from datetime import date

from fastapi import APIRouter, Depends, Query

from ..db import envelope, rows
from ..deps import existing_artist, period, region_param
from ..schemas import ListResponse, Region, TopTrack, WeeklyPoint

router = APIRouter(prefix="/api/v1", tags=["Чарти"])


@router.get("/meta/regions", response_model=ListResponse[Region], summary="Регіони та межі дат у БД")
def regions():
    return envelope(rows("meta_filters"))


@router.get("/charts/top-tracks", response_model=ListResponse[TopTrack],
            summary="Q1. Топ треків регіону за прослуховуваннями")
def top_tracks(region: str = Depends(region_param), dates: tuple[date, date] = Depends(period),
               limit: int = Query(20, ge=1, le=200)):
    items = rows("q01_top_tracks", region=region, date_from=dates[0], date_to=dates[1], limit=limit)
    return envelope(items, region=region, date_from=str(dates[0]), date_to=str(dates[1]), limit=limit)


@router.get("/charts/artists/{artist_id}/weekly", response_model=ListResponse[WeeklyPoint],
            summary="Q9. Тижнева динаміка артиста по регіонах",
            responses={404: {"description": "Артиста не знайдено"}})
def weekly(artist: dict = Depends(existing_artist)):
    items = rows("q09_weekly_dynamics", artist_id=artist["artist_id"])
    return envelope(items, artist_id=artist["artist_id"], artist=artist["name"])
