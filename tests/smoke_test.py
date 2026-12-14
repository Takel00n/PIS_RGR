"""Перевірка розгорнутої системи: усі ендпоінти API відповідають очікуваними кодами.
Запуск після `docker compose up`:  python tests/smoke_test.py"""
import sys
import requests

API = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
CASES = [
    ("/health", 200), ("/api/v1/meta/regions", 200), ("/api/v1/charts/top-tracks?region=Global&limit=5", 200),
    ("/api/v1/genres/share", 200), ("/api/v1/genres/above-average", 200), ("/api/v1/tracks/longevity", 200),
    ("/api/v1/tracks/formats", 200), ("/api/v1/artists?q=a", 200), ("/api/v1/artists/rising", 200),
    ("/api/v1/artists/reach", 200), ("/api/v1/labels/portfolio", 200), ("/api/v1/promo/roi", 200),
    ("/api/v1/quality", 200), ("/api/v1/charts/artists/1/weekly", 200),
    ("/api/v1/charts/artists/999999/weekly", 404), ("/api/v1/quality/unknown", 404),
    ("/api/v1/charts/top-tracks?region=Mars", 400),
    ("/api/v1/charts/top-tracks?date_from=2021-12-31&date_to=2021-01-01", 400),
    ("/api/v1/charts/top-tracks?limit=0", 422),
]
failed = 0
for path, code in CASES:
    r = requests.get(API + path, timeout=30)
    ok = r.status_code == code
    failed += not ok
    print(f"{'OK ' if ok else 'ERR'} {r.status_code} (очікувано {code})  {path}")
sys.exit(1 if failed else 0)
