"""Промо-кампанії (Use Case «порівняти канали просування»)."""
from fastapi import APIRouter, Query

from ..db import envelope, rows
from ..schemas import ChannelRoi, ListResponse

router = APIRouter(prefix="/api/v1", tags=["Промо"])


@router.get("/promo/roi", response_model=ListResponse[ChannelRoi],
            summary="Q7. Вартість 1000 прослуховувань за каналами")
def roi(min_campaigns: int = Query(1, ge=1, le=100)):
    return envelope(rows("q07_promo_roi", min_campaigns=min_campaigns), min_campaigns=min_campaigns)
