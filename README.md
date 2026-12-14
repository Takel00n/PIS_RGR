# ReleasePulse

Інформаційна система аналітики музичного стрімінгу та ефективності релізів.
Поєднує щоденні чарти Spotify (Kaggle), метадані релізів з Deezer API і дані
промо-кампаній лейблу, щоб A&R-менеджер, маркетолог і керівник лейблу ухвалювали
рішення про підписання артистів і розподіл промо-бюджету на основі даних.

## Архітектура

```
Streamlit-дашборд (:8090)  ──HTTP/JSON──▶  FastAPI (:8000)  ──SQL──▶  PostgreSQL 16 (:5432)
                                                                         ▲
                                     конвеєр pipeline (одноразово) ──────┘
                                     Kaggle CSV + Deezer API + синтетика
```

| Каталог | Що всередині |
|---|---|
| `database/init/` | схема БД (7 таблиць), виконується при першому старті PostgreSQL |
| `pipeline/` | конвеєр даних: зріз Kaggle → Deezer API → промо-кампанії → БД |
| `queries/` | SQL-запити: Q1–Q10 (аналітика), DQ1–DQ4 (якість даних) |
| `core/` | спільний модуль виконання іменованих SQL-запитів |
| `backend/` | REST API на FastAPI (15 шляхів, OpenAPI на `/docs`) |
| `frontend/` | багатосторінковий дашборд Streamlit + Plotly |
| `analytics/` | графіки для звіту і вивантаження результатів запитів |
| `docs/` | OpenAPI-специфікація, діаграми |
| `docker/` | Dockerfile для конвеєра, API і дашборду |

## Запуск однією командою

Потрібен Docker Desktop (з Docker Compose).

```bash
git clone <посилання на репозиторій>
cd releasepulse
docker compose up --build
```

Після запуску:
- дашборд — http://localhost:8090
- документація API (Swagger) — http://localhost:8000/docs
- PostgreSQL — `localhost:5432`, БД/користувач/пароль `releasepulse`

Якщо в репозиторії вже є `data/charts_slice.csv.gz` і `data/deezer_cache.json`,
система запускається без завантаження датасету і без доступу до Deezer.

### Перший запуск із повним датасетом

1. Завантажте архів з https://www.kaggle.com/datasets/dhruvildave/spotify-charts
   і розпакуйте `charts.csv` у папку `data/`.
2. `docker compose up --build` — конвеєр прочитає зріз (2021 рік, 5 регіонів, топ-50),
   збагатить треки через Deezer API (5–10 хв, прогрес видно в логах сервісу `pipeline`)
   і збереже `charts_slice.csv.gz` та кеш Deezer.
3. Повторні запуски пропускають завантаження, якщо дані вже в БД.
   Перезавантажити: `FORCE_RELOAD=1 docker compose up pipeline`.

Налаштування зрізу — змінні `CHART_YEAR`, `CHART_REGIONS` (див. `pipeline/config.py`).
Якщо порт 8090 зайнятий: `DASHBOARD_PORT=8095 docker compose up`.

## Дашборд із прямим підключенням до БД (режим РГР 3)

```bash
docker compose --profile direct up -d dashboard-direct   # http://localhost:8091
```

## Локальний запуск без Docker

```bash
python -m venv .venv && .venv\Scripts\activate      # Windows
pip install -r requirements.txt
docker compose up -d db                               # лише база
python -m pipeline.run
set DATA_MODE=db                                      # дашборд напряму до БД
cd frontend && streamlit run Огляд.py
```

## Перевірка

```bash
python tests/smoke_test.py          # 19 перевірок кодів відповідей API
python analytics/visualize.py       # графіки → analytics/out/
python analytics/export_results.py  # результати запитів → analytics/out/query_results.json
```

## Джерела даних

- Spotify Charts — https://www.kaggle.com/datasets/dhruvildave/spotify-charts
- Deezer API — https://developers.deezer.com/api
- Промо-кампанії — синтетична генерація (`pipeline/promo.py`), прив'язана до реальних дат релізів.
