"""Тестові дані для перевірки конвеєра без мережі: імітація charts.csv і кешу Deezer.
Реальні значення з'являться після запуску з датасетом Kaggle і Deezer API."""
import json, random, sys
from datetime import date, timedelta
from pathlib import Path
import numpy as np, pandas as pd

out = Path(sys.argv[1] if len(sys.argv) > 1 else "data")
out.mkdir(parents=True, exist_ok=True)
rng = random.Random(7); np_rng = np.random.default_rng(7)
GENRES = {132: "Pop", 116: "Rap/Hip Hop", 113: "Dance", 152: "Rock", 165: "R&B", 85: "Alternative", 106: "Electro"}
LABELS = ["Republic Records", "Columbia", "Atlantic Records", "Interscope", "XO / Republic", "Warner Records",
          "Island Records", "Universal Music", "Def Jam", "Independent"]
REGIONS = ["Global", "United States", "United Kingdom", "Germany", "Ukraine"]
artists = {}
for i in range(120):
    artists[1000 + i] = {"name": f"Artist {i:03d}", "nb_fan": int(10 ** np_rng.uniform(3.5, 7.5))}
albums, tracks = {}, []
for i in range(220):
    aid = 5000 + i; art = rng.choice(list(artists)); g = rng.choice(list(GENRES))
    rd = date(2020, 1, 1) + timedelta(days=rng.randint(-900, 700))
    albums[aid] = {"title": f"Album {i}", "release_date": rd.isoformat(), "label": rng.choice(LABELS),
                   "record_type": rng.choice(["album", "single", "single", "ep"]), "genre_id": g,
                   "genre": GENRES[g], "artist_id": art}
cache = {"tracks": {}, "albums": {str(k): v for k, v in albums.items()},
         "artists": {str(k): v for k, v in artists.items()}}
for i in range(400):
    sid = f"mock{i:05d}"; aid = rng.choice(list(albums))
    title = f"Song {i}" + (" (feat. Someone)" if i % 9 == 0 else "")
    art = artists[albums[aid]["artist_id"]]["name"]
    hit = rng.random() < 0.88
    cache["tracks"][sid] = {"deezer_id": 90000 + i, "title": title, "duration": rng.randint(110, 300),
                            "explicit": rng.random() < 0.4, "album_id": aid,
                            "artist_id": albums[aid]["artist_id"]} if hit else None
    pop = 10 ** np_rng.uniform(0, 1.3)
    tracks.append((sid, title, art if hit else f"Unknown Act {i % 40}", pop, aid))
rows = []
d0 = date(2021, 1, 1)
for d in range(365):
    day = d0 + timedelta(days=d)
    for reg, scale in zip(REGIONS, [1.0, 0.35, 0.12, 0.09, 0.015]):
        w = np.array([t[3] * (1 + 0.5 * np.sin((d + hash(t[0]) % 365) / 40)) for t in tracks])
        idx = np.argsort(-(w * np_rng.lognormal(0, 0.35, len(w))))[:60]
        for pos, k in enumerate(idx, 1):
            t = tracks[k]
            streams = int(scale * 4_000_000 / pos ** 0.55 * np_rng.lognormal(0, 0.05))
            rows.append((t[1], pos, day.isoformat(), t[2], f"https://open.spotify.com/track/{t[0]}",
                         reg, "top200", rng.choice(["MOVE_UP", "MOVE_DOWN", "SAME_POSITION"]), streams))
    rows.append((t[1], 77, day.isoformat(), t[2], "x", "Global", "viral50", "NEW_ENTRY", None))
df = pd.DataFrame(rows, columns=["title", "rank", "date", "artist", "url", "region", "chart", "trend", "streams"])
df = pd.concat([df, df.sample(25, random_state=1)])  # кілька дублікатів для перевірки якості
df.to_csv(out / "charts.csv", index=False)
(out / "deezer_cache.json").write_text(json.dumps(cache), encoding="utf-8")
print(len(df), "rows")
