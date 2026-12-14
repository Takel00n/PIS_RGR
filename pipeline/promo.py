"""Крок 3. Синтетична генерація промо-кампаній, прив'язана до реальних релізів.

Бюджети просування — комерційна таємниця лейблів, тому таблицю promo_campaigns
генеруємо за прозорим алгоритмом:
  * кампанії отримують лише альбоми, що вийшли в межах року чарту або за 6 міс. до нього;
  * кількість кампаній на реліз — 1–3 (більше для артистів із великою аудиторією);
  * старт кампанії — від 14 днів до релізу до 7 днів після, тривалість 14–42 дні;
  * бюджет — логнормальний розподіл, медіана залежить від log10(кількості фанів) і каналу;
  * цільовий регіон — один з регіонів, де трек альбому реально був у чарті.
Генератор детермінований (seed), тож повторний запуск дає ті самі дані.
"""
from datetime import date, timedelta

import numpy as np
import pandas as pd

from . import config

CHANNELS = {  # канал: (частка кампаній, множник бюджету)
    "TikTok Ads": (0.26, 0.8),
    "Instagram Ads": (0.22, 0.9),
    "YouTube Ads": (0.18, 1.3),
    "Spotify Marquee": (0.14, 1.1),
    "Playlist pitching": (0.12, 0.35),
    "Radio promo": (0.08, 1.8),
}


def generate(albums: pd.DataFrame, album_regions: dict, seed: int = config.PROMO_SEED) -> pd.DataFrame:
    """albums: album_id, release_date, nb_fans. album_regions: album_id → список регіонів."""
    rng = np.random.default_rng(seed)
    names = list(CHANNELS)
    probs = np.array([CHANNELS[c][0] for c in names])
    lo = date(config.YEAR - 1, 7, 1)
    hi = date(config.YEAR, 12, 31)
    rows = []
    for a in albums.sort_values("album_id").itertuples(index=False):
        rd = pd.to_datetime(a.release_date, errors="coerce")
        if pd.isna(rd) or not (lo <= rd.date() <= hi):
            continue
        fans = max(int(a.nb_fans or 0), 1_000)
        n = 1 + int(rng.random() < 0.45) + int(fans > 1_000_000 and rng.random() < 0.5)
        regions = album_regions.get(a.album_id) or ["Global"]
        for ch in rng.choice(names, size=n, replace=False, p=probs):
            start = rd.date() + timedelta(days=int(rng.integers(-14, 8)))
            end = start + timedelta(days=int(rng.integers(14, 43)))
            median = 800 * np.log10(fans) * CHANNELS[ch][1]
            budget = round(float(rng.lognormal(np.log(median), 0.45)), -1)
            rows.append({
                "album_id": a.album_id, "channel": ch,
                "target_region": regions[int(rng.integers(len(regions)))],
                "start_date": start, "end_date": end, "budget_usd": budget,
            })
    return pd.DataFrame(rows, columns=["album_id", "channel", "target_region",
                                       "start_date", "end_date", "budget_usd"])
