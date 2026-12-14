-- ReleasePulse: схема аналітичної бази даних (PostgreSQL 16)
-- Скрипт виконується автоматично при першому старті контейнера db
-- (каталог /docker-entrypoint-initdb.d).

CREATE TABLE IF NOT EXISTS genres (
    genre_id      INTEGER PRIMARY KEY,              -- ідентифікатор жанру в Deezer
    name          VARCHAR(80)  NOT NULL
);

CREATE TABLE IF NOT EXISTS labels (
    label_id      SERIAL PRIMARY KEY,
    name          VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS artists (
    artist_id     SERIAL PRIMARY KEY,
    deezer_id     BIGINT UNIQUE,                    -- NULL, якщо артиста не знайдено в Deezer
    name          VARCHAR(255) NOT NULL,
    nb_fans       INTEGER CHECK (nb_fans >= 0)      -- кількість фанів у Deezer, осіб
);

CREATE TABLE IF NOT EXISTS albums (
    album_id      SERIAL PRIMARY KEY,
    deezer_id     BIGINT UNIQUE NOT NULL,
    artist_id     INTEGER NOT NULL REFERENCES artists(artist_id),
    genre_id      INTEGER REFERENCES genres(genre_id),
    label_id      INTEGER REFERENCES labels(label_id),
    title         VARCHAR(255) NOT NULL,
    release_date  DATE,
    record_type   VARCHAR(20)                       -- album / single / ep / compile
);

CREATE TABLE IF NOT EXISTS tracks (
    track_id      SERIAL PRIMARY KEY,
    spotify_id    VARCHAR(32) NOT NULL UNIQUE,      -- з URL треку в Spotify Charts
    deezer_id     BIGINT,
    artist_id     INTEGER NOT NULL REFERENCES artists(artist_id),
    album_id      INTEGER REFERENCES albums(album_id),  -- NULL для незіставлених треків
    title         VARCHAR(255) NOT NULL,
    chart_artists VARCHAR(500) NOT NULL,            -- рядок виконавців як у чарті
    duration_sec  INTEGER,
    explicit      BOOLEAN
);

CREATE TABLE IF NOT EXISTS chart_entries (
    entry_id      BIGSERIAL PRIMARY KEY,
    track_id      INTEGER NOT NULL REFERENCES tracks(track_id),
    chart_date    DATE NOT NULL,
    region        VARCHAR(60) NOT NULL,
    position      SMALLINT NOT NULL CHECK (position BETWEEN 1 AND 200),
    streams       INTEGER,                          -- прослуховувань за добу
    trend         VARCHAR(16)                       -- MOVE_UP / MOVE_DOWN / SAME_POSITION / NEW_ENTRY
);

CREATE TABLE IF NOT EXISTS promo_campaigns (
    campaign_id   SERIAL PRIMARY KEY,
    album_id      INTEGER NOT NULL REFERENCES albums(album_id),
    channel       VARCHAR(40) NOT NULL,
    target_region VARCHAR(60) NOT NULL,
    start_date    DATE NOT NULL,
    end_date      DATE NOT NULL,
    budget_usd    NUMERIC(10, 2) NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_entries_track      ON chart_entries(track_id);
CREATE INDEX IF NOT EXISTS ix_entries_date_reg   ON chart_entries(chart_date, region);
CREATE INDEX IF NOT EXISTS ix_tracks_album       ON tracks(album_id);
CREATE INDEX IF NOT EXISTS ix_albums_artist      ON albums(artist_id);
CREATE INDEX IF NOT EXISTS ix_promo_album        ON promo_campaigns(album_id);
