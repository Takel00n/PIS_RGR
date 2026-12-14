"""Шар даних дашборду.

DATA_MODE=db  — прямі SQL-запити до PostgreSQL (варіант РГР 3);
DATA_MODE=api — HTTP-запити до ReleasePulse API (варіант РГР 4, за замовчуванням у Docker).
Сторінки дашборду викликають лише функції цього модуля й не знають, звідки дані.
"""
import os
import sys
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

MODE = os.getenv("DATA_MODE", "api")
API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")

if MODE == "db":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from core import sql  # noqa: E402


class DataError(RuntimeError):
    pass


def _fetch(query: str, path: str, **params) -> pd.DataFrame:
    if MODE == "db":
        return sql.run(query, **params)
    try:
        r = requests.get(f"{API_URL}{path}", params=params, timeout=30)
    except requests.RequestException as e:
        raise DataError(f"API недоступне: {e}") from e
    body = r.json()
    if r.status_code != 200:
        raise DataError(f"{r.status_code}: {body.get('detail')}")
    return pd.DataFrame(body["items"] if isinstance(body, dict) and "items" in body else body)


@st.cache_data(ttl=600, show_spinner=False)
def regions() -> pd.DataFrame:
    return _fetch("meta_filters", "/api/v1/meta/regions")


@st.cache_data(ttl=600, show_spinner=False)
def find_artists(q: str = "", limit: int = 50) -> pd.DataFrame:
    return _fetch("meta_artists", "/api/v1/artists", q=q, limit=limit)


@st.cache_data(ttl=600, show_spinner=False)
def top_tracks(region, date_from, date_to, limit=20):
    return _fetch("q01_top_tracks", "/api/v1/charts/top-tracks", region=region,
                  date_from=str(date_from), date_to=str(date_to), limit=limit)


@st.cache_data(ttl=600, show_spinner=False)
def genre_share(date_from, date_to):
    return _fetch("q02_genre_share", "/api/v1/genres/share", date_from=str(date_from), date_to=str(date_to))


@st.cache_data(ttl=600, show_spinner=False)
def label_portfolio(region, min_tracks=3):
    return _fetch("q03_label_portfolio", "/api/v1/labels/portfolio", region=region, min_tracks=min_tracks)


@st.cache_data(ttl=600, show_spinner=False)
def rising_artists(region, split_date, max_fans, limit=20):
    return _fetch("q04_rising_artists", "/api/v1/artists/rising", region=region,
                  split_date=str(split_date), max_fans=max_fans, limit=limit)


@st.cache_data(ttl=600, show_spinner=False)
def longevity(region, limit=20):
    return _fetch("q05_longevity", "/api/v1/tracks/longevity", region=region, limit=limit)


@st.cache_data(ttl=600, show_spinner=False)
def above_genre(region, limit=20):
    return _fetch("q06_above_genre", "/api/v1/genres/above-average", region=region, limit=limit)


@st.cache_data(ttl=600, show_spinner=False)
def promo_roi(min_campaigns=1):
    return _fetch("q07_promo_roi", "/api/v1/promo/roi", min_campaigns=min_campaigns)


@st.cache_data(ttl=600, show_spinner=False)
def release_formats(region, min_tracks=3):
    return _fetch("q08_release_format", "/api/v1/tracks/formats", region=region, min_tracks=min_tracks)


@st.cache_data(ttl=600, show_spinner=False)
def weekly(artist_id: int):
    return _fetch("q09_weekly_dynamics", f"/api/v1/charts/artists/{artist_id}/weekly", artist_id=artist_id)


@st.cache_data(ttl=600, show_spinner=False)
def reach(min_regions=2, limit=20):
    return _fetch("q10_regional_reach", "/api/v1/artists/reach", min_regions=min_regions, limit=limit)


QUALITY = [("duplicates", "dq01_duplicates", "Дублікати записів чарту"),
           ("chart-before-release", "dq02_chart_before_release", "Трек у чарті раніше релізу"),
           ("promo-rules", "dq03_promo_rules", "Порушення правил промо-кампаній"),
           ("missing-metadata", "dq04_missing_metadata", "Повнота метаданих Deezer")]


@st.cache_data(ttl=600, show_spinner=False)
def quality() -> list[dict]:
    if MODE == "db":
        out = []
        for key, q, title in QUALITY:
            df = sql.run(q)
            n = int(df["problems"].sum()) if key == "missing-metadata" else len(df)
            out.append({"check": key, "description": title, "problems": n, "sample": df.head(20)})
        return out
    r = requests.get(f"{API_URL}/api/v1/quality", timeout=60)
    if r.status_code != 200:
        raise DataError(f"{r.status_code}: {r.json().get('detail')}")
    return [{**c, "sample": pd.DataFrame(c["sample"])} for c in r.json()]
