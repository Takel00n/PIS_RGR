"""Жанри й формати релізів (Use Case «оцінити жанрову конкуренцію»)."""
from datetime import date

from fastapi import APIRouter, Depends, Query

from ..db import envelope, rows
from ..deps import period, region_param
from ..schemas import FormatStat, GenreShare, ListResponse, TrackAboveGenre, TrackLongevity

router = APIRouter(prefix="/api/v1", tags=["Жанри та треки"])


@router.get("/genres/share", response_model=ListResponse[GenreShare],
            summary="Q2. Частка жанрів у прослуховуваннях по регіонах")
def genre_share(dates: tuple[date, date] = Depends(period)):
    return envelope(rows("q02_genre_share", date_from=dates[0], date_to=dates[1]),
                    date_from=str(dates[0]), date_to=str(dates[1]))


@router.get("/genres/above-average", response_model=ListResponse[TrackAboveGenre],
            summary="Q6. Треки, сильніші за середнє свого жанру")
def above_average(region: str = Depends(region_param), limit: int = Query(20, ge=1, le=200)):
    return envelope(rows("q06_above_genre", region=region, limit=limit), region=region, limit=limit)


@router.get("/tracks/longevity", response_model=ListResponse[TrackLongevity],
            summary="Q5. Треки-довгожителі чарту")
def longevity(region: str = Depends(region_param), limit: int = Query(20, ge=1, le=200)):
    return envelope(rows("q05_longevity", region=region, limit=limit), region=region, limit=limit)


@router.get("/tracks/formats", response_model=ListResponse[FormatStat],
            summary="Q8. Вплив формату релізу на результат у чарті")
def formats(region: str = Depends(region_param), min_tracks: int = Query(3, ge=1, le=100)):
    return envelope(rows("q08_release_format", region=region, min_tracks=min_tracks),
                    region=region, min_tracks=min_tracks)
