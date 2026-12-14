"""Pydantic-схеми відповідей API. На їх основі FastAPI будує OpenAPI-специфікацію."""
from datetime import date
from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ListResponse(BaseModel, Generic[T]):
    """Обгортка для всіх списків: кількість рядків, застосовані фільтри, дані."""
    count: int = Field(description="Кількість рядків у відповіді")
    filters: dict = Field(description="Фільтри, з якими виконано запит")
    items: list[T]


class ErrorResponse(BaseModel):
    error: str = Field(examples=["not_found"])
    detail: str = Field(examples=["Артиста з id=999 не існує"])


class Region(BaseModel):
    region: str
    date_from: date
    date_to: date
    entries: int


class ArtistBrief(BaseModel):
    artist_id: int
    name: str
    nb_fans: int | None
    total_streams: int


class TopTrack(BaseModel):
    track_id: int
    title: str
    artist: str
    album: str
    total_streams: int = Field(description="Сума прослуховувань за період, разів")
    days_in_chart: int
    best_position: int


class WeeklyPoint(BaseModel):
    week: date
    region: str
    streams: int
    best_position: int
    tracks: int


class GenreShare(BaseModel):
    region: str
    genre: str
    streams: int
    tracks: int
    share_pct: float = Field(description="Частка жанру в прослуховуваннях регіону, %")


class TrackAboveGenre(BaseModel):
    title: str
    artist: str
    genre: str
    avg_daily_streams: float
    genre_avg_daily: float
    above_pct: float


class TrackLongevity(BaseModel):
    title: str
    artist: str
    genre: str | None
    days_in_chart: int
    first_day: date
    last_day: date
    genre_avg_days: float


class FormatStat(BaseModel):
    record_type: str | None
    explicit_label: str
    duration_group: str
    tracks: int
    avg_best_position: float
    avg_days_in_chart: float
    avg_daily_streams: float


class LabelPortfolio(BaseModel):
    label: str
    tracks_in_chart: int
    artists: int
    total_streams: int
    avg_position: float
    best_position: int


class RisingArtist(BaseModel):
    artist: str
    nb_fans: int | None
    streams_before: int | None
    streams_after: int
    growth_x: float | None = Field(description="У скільки разів зросли прослуховування")
    streams_per_fan: float | None


class ArtistReach(BaseModel):
    artist_id: int
    artist: str
    main_genre: str | None
    regions: int
    region_list: str
    total_streams: int


class ChannelRoi(BaseModel):
    channel: str
    campaigns: int
    budget_usd: float
    streams: int
    cost_per_1000: float | None = Field(description="Вартість 1000 прослуховувань, USD")
    no_chart_effect: int


class QualityCheck(BaseModel):
    check: str
    description: str
    problems: int
    sample: list[dict]
