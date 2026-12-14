"""Вивантажує результати всіх запитів (Q1–Q10, DQ1–DQ4) у analytics/out/query_results.json
для таблиць у звіті РГР 3. Параметри — ті самі, що в звіті."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import sql  # noqa: E402

PARAMS = dict(region="Global", date_from="2021-01-01", date_to="2021-12-31", limit=10, min_tracks=5,
              split_date="2021-07-01", max_fans=2_000_000, min_campaigns=3, min_regions=3, q="")
OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)

top_artist = sql.run("meta_artists", q="", limit=1)
PARAMS["artist_id"] = int(top_artist["artist_id"].iloc[0])
result = {"params": PARAMS, "artist_for_q9": top_artist["name"].iloc[0], "queries": {}}
for f in sorted(sql.QUERY_DIR.glob("*.sql")):
    name = f.stem
    if name.startswith("meta_artist"):
        continue
    df = sql.run(name, **PARAMS)
    result["queries"][name] = {"rows": len(df), "columns": list(df.columns),
                               "head": df.head(60).astype(str).values.tolist()}
    print(f"  {name}: {len(df)} рядків")
(OUT / "query_results.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
print("Готово:", OUT / "query_results.json")
