"""Графіки для РГР 2: по одному на кожен тип даних. Результат — analytics/out/*.png і stats.json.

Запуск (з кореня проєкту, коли контейнер db працює):
    python analytics/visualize.py
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.sql import engine  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)
GREEN, BLUE, ORANGE, GREY = "#1DB954", "#2E77D0", "#F59B23", "#6B7280"
plt.rcParams.update({"figure.dpi": 130, "font.size": 12, "axes.titlesize": 13, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.3})
stats: dict = {}


def q(sql: str) -> pd.DataFrame:
    with engine().connect() as c:
        return pd.read_sql(sql, c)


PLAIN = FuncFormatter(lambda v, _: f"{v:g}")


def save(fig, name):
    for ax in fig.axes:
        if ax.get_xscale() == "log":
            ax.xaxis.set_major_formatter(PLAIN)
        if ax.get_yscale() == "log":
            ax.yaxis.set_major_formatter(PLAIN)
    fig.tight_layout()
    fig.savefig(OUT / name)
    plt.close(fig)
    print("  ", name)


# 1. Неперервна числова: добові прослуховування (Global) — гістограма в лог-шкалі
s = q("SELECT streams FROM chart_entries WHERE region = 'Global' AND streams IS NOT NULL")["streams"]
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(s / 1e6, bins=np.logspace(np.log10(s.min() / 1e6), np.log10(s.max() / 1e6), 40), color=GREEN)
ax.set_xscale("log")
ax.axvline(s.median() / 1e6, color="black", ls="--", label=f"медіана {s.median() / 1e6:.2f} млн")
ax.set(title="Розподіл добових прослуховувань треку в чарті Global",
       xlabel="Прослуховувань за добу, млн (лог. шкала)", ylabel="Кількість записів, шт.")
ax.legend()
save(fig, "01_streams_hist.png")
stats["streams"] = {"n": int(len(s)), "median": float(s.median()), "p10": float(s.quantile(.1)),
                    "p90": float(s.quantile(.9)), "max": float(s.max()), "min": float(s.min())}

# 2. Часовий ряд: сумарні добові прослуховування топ-50 по регіонах
ts = q("SELECT chart_date, region, SUM(streams) AS streams FROM chart_entries GROUP BY 1, 2 ORDER BY 1")
ts["chart_date"] = pd.to_datetime(ts["chart_date"])
fig, ax = plt.subplots(figsize=(9, 4.5))
for reg, g in ts.groupby("region"):
    ax.plot(g["chart_date"], g["streams"].rolling(7, min_periods=1).mean() / 1e6, label=reg, lw=1.6)
ax.set_yscale("log")
ax.set(title="Сумарні добові прослуховування топ-50 (ковзне середнє 7 днів)",
       xlabel="Дата", ylabel="Прослуховувань за добу, млн (лог. шкала)")
ax.legend(ncol=3, fontsize=8)
save(fig, "02_daily_streams_timeseries.png")
g = ts[ts["region"] == "Global"].set_index("chart_date")["streams"]
stats["timeseries"] = {
    "regions": sorted(ts["region"].unique().tolist()),
    "global_mean_m": float(g.mean() / 1e6), "global_max_day": str(g.idxmax().date()),
    "global_max_m": float(g.max() / 1e6), "global_min_day": str(g.idxmin().date()),
    "global_min_m": float(g.min() / 1e6),
    "region_mean_m": {r: float(x.mean() / 1e6) for r, x in ts.groupby("region")["streams"]},
    "weekday_mean_m": {int(k): float(v / 1e6) for k, v in g.groupby(g.index.dayofweek).mean().items()},
}

# 3. Категоріальна: кількість треків у чартах за жанрами
gen = q("""SELECT COALESCE(g.name, 'Не визначено') AS genre, COUNT(DISTINCT t.track_id) AS tracks
           FROM tracks t LEFT JOIN albums al ON al.album_id = t.album_id
           LEFT JOIN genres g ON g.genre_id = al.genre_id GROUP BY 1 ORDER BY 2""")
fig, ax = plt.subplots(figsize=(8, 4.8))
ax.barh(gen["genre"], gen["tracks"], color=[GREY if x == "Не визначено" else BLUE for x in gen["genre"]])
ax.set(title="Кількість треків у чартах за жанрами (Deezer)", xlabel="Треків, шт.", ylabel="Жанр")
save(fig, "03_genres_bar.png")
stats["genres"] = gen.sort_values("tracks", ascending=False).to_dict("records")

# 4. Числова за групами: тривалість треку залежно від жанру — box plot
dur = q("""SELECT g.name AS genre, t.duration_sec FROM tracks t JOIN albums al ON al.album_id = t.album_id
           JOIN genres g ON g.genre_id = al.genre_id WHERE t.duration_sec IS NOT NULL""")
top = dur["genre"].value_counts().head(7).index
data = [dur.loc[dur["genre"] == x, "duration_sec"] / 60 for x in top]
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.boxplot(data, tick_labels=list(top), patch_artist=True, boxprops=dict(facecolor="#C7F0D3"),
           medianprops=dict(color="black"))
ax.set(title="Тривалість треків за жанрами", xlabel="Жанр", ylabel="Тривалість, хв")
save(fig, "04_duration_box.png")
d = dur["duration_sec"]
stats["duration"] = {"median_sec": float(d.median()), "share_under_180": float((d < 180).mean()),
                     "by_genre_median_sec": {x: float(dur.loc[dur["genre"] == x, "duration_sec"].median()) for x in top}}

# 5. Дві числові: фан-база артиста і сумарні прослуховування — діаграма розсіювання
fa = q("""SELECT ar.name, ar.nb_fans, SUM(ce.streams) AS streams FROM artists ar
          JOIN tracks t ON t.artist_id = ar.artist_id JOIN chart_entries ce ON ce.track_id = t.track_id
          WHERE ar.nb_fans > 0 GROUP BY ar.artist_id, ar.name, ar.nb_fans""")
fig, ax = plt.subplots(figsize=(8, 5))
ax.scatter(fa["nb_fans"], fa["streams"] / 1e6, s=18, alpha=0.6, color=GREEN, edgecolor="none")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set(title="Фан-база артиста в Deezer і прослуховування в чартах",
       xlabel="Фанів у Deezer, осіб (лог. шкала)", ylabel="Прослуховувань у чартах, млн (лог. шкала)")
save(fig, "05_fans_vs_streams.png")
corr = float(np.corrcoef(np.log10(fa["nb_fans"]), np.log10(fa["streams"]))[0, 1])
stats["fans"] = {"n": int(len(fa)), "log_corr": corr, "median_fans": float(fa["nb_fans"].median()),
                 "under_100k": int((fa["nb_fans"] < 100_000).sum())}

# 6. Дата: рік виходу альбому треків, що були в чарті
yr = q("""SELECT EXTRACT(YEAR FROM release_date)::int AS year, COUNT(*) AS albums
          FROM albums WHERE release_date IS NOT NULL GROUP BY 1 ORDER BY 1""")
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.bar(yr["year"].astype(str), yr["albums"], color=ORANGE)
ax.set(title="Рік виходу альбомів, треки з яких були в чартах", xlabel="Рік релізу", ylabel="Альбомів, шт.")
ax.tick_params(axis="x", rotation=90, labelsize=7)
save(fig, "06_release_year_bar.png")
stats["release_year"] = {"total": int(yr["albums"].sum()), "years": dict(zip(yr["year"].astype(int).astype(str), yr["albums"].astype(int)))}

# 7. Синтетика: бюджети промо-кампаній за каналами — box plot
pb = q("SELECT channel, budget_usd FROM promo_campaigns")
pb["budget_usd"] = pb["budget_usd"].astype(float)
order = pb.groupby("channel")["budget_usd"].median().sort_values().index
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.boxplot([pb.loc[pb["channel"] == c, "budget_usd"] / 1000 for c in order], tick_labels=list(order),
           patch_artist=True, boxprops=dict(facecolor="#FDE3BD"), medianprops=dict(color="black"))
ax.set(title="Бюджети промо-кампаній за каналами (синтетичні дані)",
       xlabel="Канал просування", ylabel="Бюджет кампанії, тис. USD")
save(fig, "07_promo_budget_box.png")
stats["promo"] = {"n": int(len(pb)), "median": float(pb["budget_usd"].median()),
                  "by_channel": pb.groupby("channel")["budget_usd"].agg(["count", "median"]).round(0).to_dict("index")}

counts = q("""SELECT (SELECT COUNT(*) FROM genres) genres, (SELECT COUNT(*) FROM labels) labels,
                     (SELECT COUNT(*) FROM artists) artists, (SELECT COUNT(*) FROM albums) albums,
                     (SELECT COUNT(*) FROM tracks) tracks, (SELECT COUNT(*) FROM chart_entries) chart_entries,
                     (SELECT COUNT(*) FROM promo_campaigns) promo_campaigns,
                     (SELECT COUNT(*) FROM tracks WHERE album_id IS NULL) unmatched""")
stats["counts"] = {k: int(v) for k, v in counts.iloc[0].items()}
(OUT / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
print("Готово:", OUT)
