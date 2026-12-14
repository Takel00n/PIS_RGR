"""Артисти й лейбли (Use Case «знайти перспективного артиста», «оцінити портфель лейблу»)."""
from datetime import date

from fastapi import APIRouter, Depends, Query

from ..db import envelope, rows
from ..deps import region_param
from ..schemas import ArtistBrief, ArtistReach, LabelPortfolio, ListResponse, RisingArtist

router = APIRouter(prefix="/api/v1", tags=["Артисти та лейбли"])


@router.get("/artists", response_model=ListResponse[ArtistBrief], summary="Пошук артиста за іменем")
def search(q: str = Query("", max_length=100), limit: int = Query(30, ge=1, le=200)):
    return envelope(rows("meta_artists", q=q, limit=limit), q=q, limit=limit)


@router.get("/artists/rising", response_model=ListResponse[RisingArtist],
            summary="Q4. Перспективні артисти з невеликою фан-базою")
def rising(region: str = Depends(region_param),
           split_date: date = Query(date(2021, 7, 1), description="Дата поділу на «до» і «після»"),
           max_fans: int = Query(2_000_000, ge=0, description="Максимум фанів у Deezer"),
           limit: int = Query(20, ge=1, le=200)):
    items = rows("q04_rising_artists", region=region, split_date=split_date, max_fans=max_fans, limit=limit)
    return envelope(items, region=region, split_date=str(split_date), max_fans=max_fans, limit=limit)


@router.get("/artists/reach", response_model=ListResponse[ArtistReach],
            summary="Q10. Артисти, присутні в чартах кількох країн")
def reach(min_regions: int = Query(2, ge=1, le=10), limit: int = Query(20, ge=1, le=200)):
    return envelope(rows("q10_regional_reach", min_regions=min_regions, limit=limit),
                    min_regions=min_regions, limit=limit)


@router.get("/labels/portfolio", response_model=ListResponse[LabelPortfolio],
            summary="Q3. Портфель лейблів у чарті регіону")
def labels(region: str = Depends(region_param), min_tracks: int = Query(3, ge=1, le=100)):
    return envelope(rows("q03_label_portfolio", region=region, min_tracks=min_tracks),
                    region=region, min_tracks=min_tracks)
