"""Крок 1. Читання зрізу Kaggle Spotify Charts (dhruvildave/spotify-charts).

Файл charts.csv має ~26 млн рядків (3,5 ГБ), тому читаємо його частинами
і одразу відкидаємо все, що не потрапляє у зріз (рік, регіони, тип чарту, топ-N).
"""
import pandas as pd

from . import config

COLUMNS = ["title", "rank", "date", "artist", "url", "region", "chart", "trend", "streams"]


def read_chart_slice(path=config.CHARTS_CSV, chunksize: int = 500_000) -> pd.DataFrame:
    parts = []
    year = str(config.YEAR)
    for i, chunk in enumerate(pd.read_csv(path, usecols=COLUMNS, chunksize=chunksize,
                                          dtype={"rank": "Int64", "streams": "Float64"})):
        mask = (
            chunk["date"].str.startswith(year)
            & chunk["region"].isin(config.REGIONS)
            & (chunk["chart"] == config.CHART_TYPE)
            & (chunk["rank"] <= config.TOP_N)
        )
        if mask.any():
            parts.append(chunk.loc[mask])
        if i % 10 == 0:
            print(f"  прочитано ~{(i + 1) * chunksize:,} рядків, у зрізі {sum(len(p) for p in parts):,}",
                  flush=True)
    df = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=COLUMNS)
    df.to_csv(config.CHARTS_SLICE, index=False, compression="gzip")
    print(f"  зріз збережено у {config.CHARTS_SLICE.name}", flush=True)
    return clean(df)


def read_saved_slice(path=config.CHARTS_SLICE) -> pd.DataFrame:
    """Читає раніше збережений зріз (без повного charts.csv)."""
    df = pd.read_csv(path, dtype={"rank": "Int64", "streams": "Float64"})
    return clean(df)


def load_charts() -> pd.DataFrame:
    if config.CHARTS_CSV.exists():
        return read_chart_slice()
    if config.CHARTS_SLICE.exists():
        print(f"  charts.csv немає — використовую збережений зріз {config.CHARTS_SLICE.name}", flush=True)
        return read_saved_slice()
    raise FileNotFoundError(
        f"Немає ні {config.CHARTS_CSV.name}, ні {config.CHARTS_SLICE.name} у {config.DATA_DIR}. "
        "Завантажте charts.csv з Kaggle (dhruvildave/spotify-charts) у папку data/.")


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Очищення: ідентифікатор треку з URL, типи, обрізання пробілів."""
    df = df.copy()
    df["spotify_id"] = df["url"].str.extract(r"track/([A-Za-z0-9]+)", expand=False)
    df = df.dropna(subset=["spotify_id", "date", "rank"])
    df["title"] = df["title"].astype(str).str.strip()
    df["artist"] = df["artist"].fillna("Unknown").astype(str).str.strip()
    df["chart_date"] = pd.to_datetime(df["date"]).dt.date
    df["position"] = df["rank"].astype(int)
    df["streams"] = df["streams"].round().astype("Int64")
    return df[["spotify_id", "title", "artist", "chart_date", "region", "position", "streams", "trend"]]
