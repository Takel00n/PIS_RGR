"""Крок 2. Збагачення треків метаданими з публічного Deezer API.

Для кожного треку: /search → /album/{id} → /artist/{id}.
Альбоми й артисти кешуються, тому повторні запити не виконуються.
Весь кеш зберігається у data/deezer_cache.json, і повторний запуск
конвеєра не звертається до API для вже оброблених треків.
"""
import difflib
import json
import re
import time

import requests

from . import config

session = requests.Session()


def _get(path: str, params: dict | None = None, tries: int = 4) -> dict:
    for attempt in range(tries):
        time.sleep(config.DEEZER_PAUSE)
        try:
            r = session.get(f"{config.DEEZER_URL}{path}", params=params, timeout=15)
            data = r.json()
        except (requests.RequestException, ValueError):
            time.sleep(2 * (attempt + 1))
            continue
        # Deezer повертає 200 з {"error": {"code": 4, ...}} при перевищенні квоти
        if isinstance(data, dict) and data.get("error", {}).get("code") == 4:
            time.sleep(5)
            continue
        return data
    return {}


def _clean_title(title: str) -> str:
    """Прибирає «(feat. ...)», «- Remix» тощо: так пишуть по-різному в Spotify і Deezer."""
    t = re.sub(r"\s*[\(\[].*?[\)\]]", "", title)
    t = re.sub(r"\s+-\s+.*$", "", t)
    return t.strip()


def _main_artist(artists: str) -> str:
    return re.split(r",|&| feat\.? | x ", artists, maxsplit=1)[0].strip()


def _similar(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()


def search_track(title: str, artists: str) -> dict | None:
    """Двоетапний пошук: точний за полями, потім м'який текстовий із перевіркою схожості."""
    artist, clean = _main_artist(artists), _clean_title(title)
    exact = _get("/search", {"q": f'artist:"{artist}" track:"{clean}"', "limit": 1}).get("data") or []
    if exact:
        return exact[0]
    soft = _get("/search", {"q": f"{artist} {clean}", "limit": 5}).get("data") or []
    best = max(soft, key=lambda d: _similar(_clean_title(d["title"]), clean), default=None)
    if best and _similar(_clean_title(best["title"]), clean) >= 0.6:
        return best
    return None


class DeezerEnricher:
    def __init__(self, cache_path=config.DEEZER_CACHE):
        self.cache_path = cache_path
        if cache_path.exists():
            self.cache = json.loads(cache_path.read_text(encoding="utf-8"))
        else:
            self.cache = {"tracks": {}, "albums": {}, "artists": {}}

    def save(self):
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        self.cache_path.write_text(json.dumps(self.cache, ensure_ascii=False), encoding="utf-8")

    def album(self, album_id: int) -> dict:
        key = str(album_id)
        if key not in self.cache["albums"]:
            a = _get(f"/album/{album_id}")
            genres = (a.get("genres") or {}).get("data") or []
            self.cache["albums"][key] = {
                "title": a.get("title"), "release_date": a.get("release_date"),
                "label": a.get("label"), "record_type": a.get("record_type"),
                "genre_id": genres[0]["id"] if genres else None,
                "genre": genres[0]["name"] if genres else None,
                "artist_id": (a.get("artist") or {}).get("id"),
            }
        return self.cache["albums"][key]

    def artist(self, artist_id: int) -> dict:
        key = str(artist_id)
        if key not in self.cache["artists"]:
            a = _get(f"/artist/{artist_id}")
            self.cache["artists"][key] = {"name": a.get("name"), "nb_fan": a.get("nb_fan")}
        return self.cache["artists"][key]

    def enrich(self, tracks) -> dict:
        """tracks: ітерабельне (spotify_id, title, artists). Повертає dict spotify_id → метадані|None."""
        tracks = list(tracks)
        todo = [t for t in tracks if t[0] not in self.cache["tracks"]]
        print(f"  Deezer: у кеші {len(tracks) - len(todo)}, треба знайти {len(todo)}", flush=True)
        if config.SKIP_DEEZER:
            todo = []
        for i, (sid, title, artists) in enumerate(todo, 1):
            hit = search_track(title, artists)
            if hit:
                alb = self.album(hit["album"]["id"])
                art = self.artist(hit["artist"]["id"])
                # якщо детальний запит не вдався — беремо назви з результату пошуку
                alb["title"] = alb.get("title") or hit["album"].get("title") or "Unknown"
                art["name"] = art.get("name") or hit["artist"].get("name") or artists
                self.cache["tracks"][sid] = {
                    "deezer_id": hit["id"], "title": hit["title"], "duration": hit.get("duration"),
                    "explicit": hit.get("explicit_lyrics"),
                    "album_id": hit["album"]["id"], "artist_id": hit["artist"]["id"],
                }
            else:
                self.cache["tracks"][sid] = None
            if i % 50 == 0:
                self.save()
                print(f"  Deezer: {i}/{len(todo)}", flush=True)
        self.save()
        return {t[0]: self.cache["tracks"].get(t[0]) for t in tracks}
