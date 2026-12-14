"""Перевірки якості даних (Use Case інженера даних «перевірити якість даних»)."""
from fastapi import APIRouter, HTTPException, Path

from ..db import rows
from ..schemas import QualityCheck

router = APIRouter(prefix="/api/v1/quality", tags=["Якість даних"])

CHECKS = {
    "duplicates": ("dq01_duplicates", "Дублікати записів чарту (трек, дата, регіон)"),
    "chart-before-release": ("dq02_chart_before_release", "Трек у чарті раніше дати релізу альбому"),
    "promo-rules": ("dq03_promo_rules", "Порушення правил промо-кампаній"),
    "missing-metadata": ("dq04_missing_metadata", "Повнота метаданих Deezer"),
}


def _check(key: str) -> dict:
    query, description = CHECKS[key]
    data = rows(query)
    problems = sum(r["problems"] for r in data) if key == "missing-metadata" else len(data)
    return {"check": key, "description": description, "problems": problems, "sample": data[:20]}


@router.get("", response_model=list[QualityCheck], summary="Усі перевірки якості даних")
def all_checks():
    return [_check(k) for k in CHECKS]


@router.get("/{check}", response_model=QualityCheck, summary="Одна перевірка якості",
            responses={404: {"description": "Невідома перевірка"}})
def one_check(check: str = Path(description=f"Одна з: {', '.join(CHECKS)}")):
    if check not in CHECKS:
        raise HTTPException(404, detail=f"Невідома перевірка «{check}». Доступні: {', '.join(CHECKS)}")
    return _check(check)
