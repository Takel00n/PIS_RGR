"""Налаштування конвеєра даних. Усі значення можна перевизначити змінними середовища."""
import os
from pathlib import Path

DATA_DIR = Path(os.getenv("DATA_DIR", Path(__file__).resolve().parent.parent / "data"))
CHARTS_CSV = Path(os.getenv("CHARTS_CSV", DATA_DIR / "charts.csv"))
# Компактний зріз (~2–3 МБ), який зберігається в репозиторії: з ним docker compose up
# працює на чистій машині без завантаження 3,5 ГБ з Kaggle
CHARTS_SLICE = Path(os.getenv("CHARTS_SLICE", DATA_DIR / "charts_slice.csv.gz"))
DEEZER_CACHE = Path(os.getenv("DEEZER_CACHE", DATA_DIR / "deezer_cache.json"))
UNMATCHED_LOG = Path(os.getenv("UNMATCHED_LOG", DATA_DIR / "unmatched_tracks.csv"))

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql+psycopg2://releasepulse:releasepulse@localhost:5432/releasepulse"
)

# Зріз Kaggle-датасету: рік, регіони, тип чарту і глибина топу
YEAR = int(os.getenv("CHART_YEAR", "2021"))
REGIONS = [r.strip() for r in os.getenv(
    "CHART_REGIONS", "Global,United States,United Kingdom,Germany,Ukraine").split(",")]
CHART_TYPE = os.getenv("CHART_TYPE", "top200")
TOP_N = int(os.getenv("CHART_TOP_N", "50"))

DEEZER_URL = "https://api.deezer.com"
DEEZER_PAUSE = float(os.getenv("DEEZER_PAUSE", "0.12"))  # ліміт Deezer ~50 запитів / 5 с
SKIP_DEEZER = os.getenv("SKIP_DEEZER", "0") == "1"       # лише кеш, без мережі
PROMO_SEED = int(os.getenv("PROMO_SEED", "42"))
FORCE_RELOAD = os.getenv("FORCE_RELOAD", "0") == "1"
