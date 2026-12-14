"""Конвеєр ReleasePulse: Kaggle CSV → Deezer API → синтетика → PostgreSQL.

Запуск: python -m pipeline.run
"""
import sys
import time

import pandas as pd
from sqlalchemy import create_engine, text

from . import config, promo
from .deezer import DeezerEnricher, _main_artist
from .extract_charts import load_charts

TABLES = ["promo_campaigns", "chart_entries", "tracks", "albums", "artists", "labels", "genres"]


def wait_for_db(engine, tries: int = 30):
    for _ in range(tries):
        try:
            with engine.connect() as c:
                c.execute(text("SELECT 1"))
            return
        except Exception:  # БД ще стартує
            time.sleep(2)
    sys.exit("База даних недоступна")


def already_loaded(engine) -> bool:
    with engine.connect() as c:
        return c.execute(text("SELECT COUNT(*) FROM chart_entries")).scalar() > 0


def build_tables(charts: pd.DataFrame, meta: dict, enr: DeezerEnricher) -> dict[str, pd.DataFrame]:
    first = charts.drop_duplicates("spotify_id")[["spotify_id", "title", "artist"]]

    # --- жанри, лейбли, альбоми, артисти з Deezer ---
    used_albums = {m["album_id"] for m in meta.values() if m}
    album_rows = [{"deezer_id": int(k), **enr.cache["albums"][str(k)]} for k in sorted(used_albums)]
    alb = pd.DataFrame(album_rows)

    genres = (alb.dropna(subset=["genre_id"])[["genre_id", "genre"]]
              .drop_duplicates("genre_id").rename(columns={"genre": "name"}))
    genres["genre_id"] = genres["genre_id"].astype(int)

    labels = pd.DataFrame({"name": sorted(alb["label"].dropna().str.strip().replace("", pd.NA).dropna().unique())})
    labels.insert(0, "label_id", range(1, len(labels) + 1))

    dz_artist_ids = {m["artist_id"] for m in meta.values() if m} | set(alb["artist_id"].dropna().astype(int))
    artists = pd.DataFrame([{"deezer_id": int(a), "name": enr.cache["artists"][str(a)]["name"],
                             "nb_fans": enr.cache["artists"][str(a)]["nb_fan"]}
                            for a in sorted(dz_artist_ids) if str(a) in enr.cache["artists"]])
    # незіставлені треки: артист з рядка чарту, без deezer_id
    unmatched = first[first["spotify_id"].map(lambda s: meta.get(s) is None)]
    extra = pd.DataFrame({"deezer_id": pd.NA, "name": sorted(set(unmatched["artist"].map(_main_artist))),
                          "nb_fans": pd.NA})
    artists = pd.concat([artists, extra], ignore_index=True)
    artists.insert(0, "artist_id", range(1, len(artists) + 1))
    by_dz = dict(zip(artists["deezer_id"].dropna().astype(int), artists["artist_id"]))
    by_name = dict(zip(artists.loc[artists["deezer_id"].isna(), "name"],
                       artists.loc[artists["deezer_id"].isna(), "artist_id"]))

    lab_id = dict(zip(labels["name"], labels["label_id"]))
    albums = pd.DataFrame({
        "album_id": range(1, len(alb) + 1),
        "deezer_id": alb["deezer_id"],
        "artist_id": alb["artist_id"].map(lambda a: by_dz.get(int(a)) if pd.notna(a) else None),
        "genre_id": alb["genre_id"].astype("Int64"),
        "label_id": alb["label"].map(lambda l: lab_id.get(str(l).strip())).astype("Int64"),
        "title": alb["title"],
        "release_date": pd.to_datetime(alb["release_date"], errors="coerce").dt.date,
        "record_type": alb["record_type"],
    })
    # альбом без власного артиста в кеші — беремо артиста першого треку
    alb_id = dict(zip(albums["deezer_id"], albums["album_id"]))

    # --- треки ---
    rows = []
    for i, r in enumerate(first.itertuples(index=False), 1):
        m = meta.get(r.spotify_id)
        rows.append({
            "track_id": i, "spotify_id": r.spotify_id,
            "deezer_id": m["deezer_id"] if m else None,
            "artist_id": by_dz[m["artist_id"]] if m else by_name[_main_artist(r.artist)],
            "album_id": alb_id.get(m["album_id"]) if m else None,
            "title": r.title, "chart_artists": r.artist[:500],
            "duration_sec": m["duration"] if m else None,
            "explicit": m["explicit"] if m else None,
        })
    tracks = pd.DataFrame(rows).astype({"deezer_id": "Int64", "album_id": "Int64", "duration_sec": "Int64"})
    first_artist = tracks.dropna(subset=["album_id"]).drop_duplicates("album_id").set_index("album_id")["artist_id"]
    albums["artist_id"] = albums["artist_id"].fillna(albums["album_id"].map(first_artist)).astype(int)

    # --- записи чартів ---
    tid = dict(zip(tracks["spotify_id"], tracks["track_id"]))
    entries = charts.assign(track_id=charts["spotify_id"].map(tid))[
        ["track_id", "chart_date", "region", "position", "streams", "trend"]]

    # --- синтетичні промо-кампанії ---
    fans = albums["artist_id"].map(dict(zip(artists["artist_id"], artists["nb_fans"])))
    regions = (entries.merge(tracks[["track_id", "album_id"]], on="track_id").dropna(subset=["album_id"])
               .groupby("album_id")["region"].apply(lambda s: sorted(set(s))).to_dict())
    campaigns = promo.generate(albums.assign(nb_fans=fans), {int(k): v for k, v in regions.items()})

    return {"genres": genres, "labels": labels, "artists": artists, "albums": albums,
            "tracks": tracks, "chart_entries": entries, "promo_campaigns": campaigns}


def load(engine, tables: dict[str, pd.DataFrame]):
    with engine.begin() as c:
        c.execute(text(f"TRUNCATE {', '.join(TABLES)} RESTART IDENTITY CASCADE"))
        for name in reversed(TABLES):
            df = tables[name]
            df.to_sql(name, c, if_exists="append", index=False, method="multi", chunksize=5000)
            print(f"  {name}: {len(df):,} рядків", flush=True)
        for name, pk in [("labels", "label_id"), ("artists", "artist_id"), ("albums", "album_id"),
                         ("tracks", "track_id"), ("chart_entries", "entry_id"),
                         ("promo_campaigns", "campaign_id")]:
            c.execute(text(f"SELECT setval(pg_get_serial_sequence('{name}', '{pk}'), "
                           f"COALESCE((SELECT MAX({pk}) FROM {name}), 1))"))


def main():
    engine = create_engine(config.DATABASE_URL)
    wait_for_db(engine)
    if already_loaded(engine) and not config.FORCE_RELOAD:
        print("Дані вже завантажені — пропускаю (FORCE_RELOAD=1 для повторного завантаження).")
        return
    print(f"[1/4] Читаю зріз Kaggle: {config.YEAR}, {config.REGIONS}, {config.CHART_TYPE}, топ-{config.TOP_N}")
    try:
        charts = load_charts()
    except FileNotFoundError as e:
        sys.exit(str(e))
    print(f"  у зрізі {len(charts):,} записів, {charts['spotify_id'].nunique():,} унікальних треків")

    print("[2/4] Збагачую треки через Deezer API")
    enr = DeezerEnricher()
    uniq = charts.drop_duplicates("spotify_id")[["spotify_id", "title", "artist"]].itertuples(index=False)
    meta = enr.enrich(uniq)
    miss = [s for s, m in meta.items() if m is None]
    (charts[charts["spotify_id"].isin(miss)].drop_duplicates("spotify_id")[["spotify_id", "title", "artist"]]
     .to_csv(config.UNMATCHED_LOG, index=False))
    print(f"  зіставлено {len(meta) - len(miss)} з {len(meta)}; незнайдені → {config.UNMATCHED_LOG.name}")

    print("[3/4] Будую таблиці та генерую промо-кампанії")
    tables = build_tables(charts, meta, enr)

    print("[4/4] Завантажую в PostgreSQL")
    load(engine, tables)
    print("Готово.")


if __name__ == "__main__":
    main()
