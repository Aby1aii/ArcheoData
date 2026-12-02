# -*- coding: utf-8 -*-
"""
ArcheoData — SQLite деректер базасы модулі.

* init_db() — кестелерді автоматты түрде құрады және бос болса бастапқы деректермен толтырады.
* Барлық функциялар dict тізімін қайтарады.
Тексеру: python database.py   (базаны құрып, статистиканы шығарады)
"""
from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from data import seed_data as S

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("ARCHEODATA_DB", BASE_DIR / "data" / "archeodata.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS sites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT UNIQUE NOT NULL,
    type TEXT NOT NULL, region TEXT NOT NULL, district TEXT,
    lat REAL, lon REAL, periods TEXT, dating TEXT, featured INTEGER DEFAULT 0,
    name_kk TEXT, name_ru TEXT, name_en TEXT,
    desc_kk TEXT, desc_ru TEXT, desc_en TEXT,
    significance_kk TEXT, significance_ru TEXT, significance_en TEXT,
    sources TEXT, image_path TEXT, model_path TEXT, audio_path TEXT, video_url TEXT,
    created_at TEXT
);
CREATE TABLE IF NOT EXISTS photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT, site_id INTEGER, path TEXT, caption TEXT,
    FOREIGN KEY(site_id) REFERENCES sites(id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS periods (
    key TEXT PRIMARY KEY, ord INTEGER,
    name_kk TEXT, name_ru TEXT, name_en TEXT,
    years_kk TEXT, years_ru TEXT, years_en TEXT,
    desc_kk TEXT, desc_ru TEXT, desc_en TEXT,
    culture_kk TEXT, culture_ru TEXT, culture_en TEXT
);
CREATE TABLE IF NOT EXISTS artifacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT, slug TEXT UNIQUE, kind TEXT, period TEXT, category TEXT, site_slug TEXT,
    name_kk TEXT, name_ru TEXT, name_en TEXT,
    material_kk TEXT, material_ru TEXT, material_en TEXT,
    desc_kk TEXT, desc_ru TEXT, desc_en TEXT, model_path TEXT
);
CREATE TABLE IF NOT EXISTS routes (
    id INTEGER PRIMARY KEY AUTOINCREMENT, slug TEXT UNIQUE, sites TEXT,
    name_kk TEXT, name_ru TEXT, name_en TEXT, desc_kk TEXT, desc_ru TEXT, desc_en TEXT
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT, year INTEGER, approx INTEGER, period TEXT,
    text_kk TEXT, text_ru TEXT, text_en TEXT
);
CREATE TABLE IF NOT EXISTS glossary (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    term_kk TEXT, term_ru TEXT, term_en TEXT, def_kk TEXT, def_ru TEXT, def_en TEXT
);
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT, level INTEGER, answer INTEGER, lang TEXT,
    question TEXT, options TEXT, explanation TEXT, source TEXT DEFAULT 'seed', grp INTEGER
);
CREATE TABLE IF NOT EXISTS favorites (
    user TEXT, site_id INTEGER, created_at TEXT, PRIMARY KEY(user, site_id)
);
CREATE TABLE IF NOT EXISTS scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT, user TEXT, game TEXT, score INTEGER, level INTEGER,
    details TEXT, created_at TEXT
);
CREATE TABLE IF NOT EXISTS survey (
    id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, age INTEGER, grade TEXT,
    interest_before INTEGER, interest_after INTEGER, used_platform TEXT,
    favorite_section TEXT, usefulness INTEGER, comment TEXT
);
CREATE TABLE IF NOT EXISTS experiment (
    id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, participant TEXT, grade TEXT,
    grp TEXT, score INTEGER, total INTEGER, duration_sec INTEGER, source TEXT DEFAULT 'app'
);
CREATE TABLE IF NOT EXISTS visits (
    id INTEGER PRIMARY KEY AUTOINCREMENT, page TEXT, created_at TEXT
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
"""


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


@contextmanager
def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _rows(cur) -> list[dict]:
    return [dict(r) for r in cur.fetchall()]


def query(sql: str, params: tuple = ()) -> list[dict]:
    with connect() as c:
        return _rows(c.execute(sql, params))


def execute(sql: str, params: tuple = ()) -> int:
    with connect() as c:
        cur = c.execute(sql, params)
        return cur.lastrowid


# ---------------------------------------------------------------------------
# Инициализация
# ---------------------------------------------------------------------------
def init_db(force_reseed: bool = False) -> None:
    with connect() as c:
        c.executescript(SCHEMA)
        empty = c.execute("SELECT COUNT(*) FROM sites").fetchone()[0] == 0
        if not (empty or force_reseed):
            return
        if force_reseed:
            for t in ("sites", "periods", "artifacts", "routes", "events", "glossary"):
                c.execute(f"DELETE FROM {t}")
            c.execute("DELETE FROM questions WHERE source='seed'")
        for s in S.SITES:
            cols = [k for k in s.keys()]
            c.execute(
                f"INSERT INTO sites ({','.join(cols)}, created_at) VALUES ({','.join('?' * len(cols))}, ?)",
                [s[k] for k in cols] + [now()],
            )
        for p in S.PERIODS:
            cols = list(p.keys())
            c.execute(f"INSERT INTO periods ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", [p[k] for k in cols])
        for a in S.ARTIFACTS:
            a = dict(a)
            a["site_slug"] = a.pop("site")
            cols = list(a.keys())
            c.execute(f"INSERT INTO artifacts ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", [a[k] for k in cols])
        for r in S.ROUTES:
            cols = list(r.keys())
            c.execute(f"INSERT INTO routes ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", [r[k] for k in cols])
        for y, approx, per, kk, ru, en in S.EVENTS:
            c.execute("INSERT INTO events (year, approx, period, text_kk, text_ru, text_en) VALUES (?,?,?,?,?,?)",
                      (y, approx, per, kk, ru, en))
        for row in S.GLOSSARY:
            c.execute("INSERT INTO glossary (term_kk, term_ru, term_en, def_kk, def_ru, def_en) VALUES (?,?,?,?,?,?)", row)
        for gi, (level, ans, langs) in enumerate(S.QUESTIONS):
            for lang, (q, opts, expl) in langs.items():
                c.execute(
                    "INSERT INTO questions (level, answer, lang, question, options, explanation, source, grp) "
                    "VALUES (?,?,?,?,?,?, 'seed', ?)",
                    (level, ans, lang, q, json.dumps(opts, ensure_ascii=False), expl, gi),
                )
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('supervisor', '')")
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('school', ?)",
                  ("Ақтөбе облыстық мамандандырылған лицей-интернаты",))


# ---------------------------------------------------------------------------
# Көмекші: локализация
# ---------------------------------------------------------------------------
def loc(row: dict, field: str, lang: str) -> str:
    val = row.get(f"{field}_{lang}")
    return val if val else (row.get(f"{field}_kk") or "")


def region_name(key: str, lang: str) -> str:
    r = S.REGIONS.get(key)
    if not r:
        return key
    return {"kk": r[0], "ru": r[1], "en": r[2]}.get(lang, r[0])


def type_name(key: str, lang: str) -> str:
    t = S.SITE_TYPES.get(key)
    if not t:
        return key
    return {"kk": t[0], "ru": t[1], "en": t[2]}.get(lang, t[0])


# ---------------------------------------------------------------------------
# Нысандар
# ---------------------------------------------------------------------------
def get_sites(region: str | None = None, period: str | None = None, stype: str | None = None,
              search: str | None = None) -> list[dict]:
    rows = query("SELECT * FROM sites ORDER BY id")
    out = []
    for r in rows:
        if region and r["region"] != region:
            continue
        if period and period not in (r["periods"] or "").split(","):
            continue
        if stype and r["type"] != stype:
            continue
        if search:
            hay = " ".join(str(r.get(k) or "") for k in ("name_kk", "name_ru", "name_en", "desc_kk", "district")).lower()
            if search.lower() not in hay:
                continue
        out.append(r)
    return out


def get_site(site_id: int) -> dict | None:
    rows = query("SELECT * FROM sites WHERE id=?", (int(site_id),))
    return rows[0] if rows else None


def get_site_by_slug(slug: str) -> dict | None:
    rows = query("SELECT * FROM sites WHERE slug=?", (slug,))
    return rows[0] if rows else None


SITE_FIELDS = ["slug", "type", "region", "district", "lat", "lon", "periods", "dating", "featured",
               "name_kk", "name_ru", "name_en", "desc_kk", "desc_ru", "desc_en",
               "significance_kk", "significance_ru", "significance_en", "sources",
               "image_path", "model_path", "audio_path", "video_url"]


def add_site(data: dict) -> int:
    cols = [k for k in SITE_FIELDS if k in data]
    return execute(
        f"INSERT INTO sites ({','.join(cols)}, created_at) VALUES ({','.join('?' * len(cols))}, ?)",
        tuple(data[k] for k in cols) + (now(),),
    )


def update_site(site_id: int, data: dict) -> None:
    cols = [k for k in SITE_FIELDS if k in data]
    if not cols:
        return
    execute(f"UPDATE sites SET {', '.join(f'{k}=?' for k in cols)} WHERE id=?",
            tuple(data[k] for k in cols) + (int(site_id),))


def delete_site(site_id: int) -> None:
    with connect() as c:
        c.execute("DELETE FROM photos WHERE site_id=?", (site_id,))
        c.execute("DELETE FROM favorites WHERE site_id=?", (site_id,))
        c.execute("DELETE FROM sites WHERE id=?", (site_id,))


def get_photos(site_id: int) -> list[dict]:
    return query("SELECT * FROM photos WHERE site_id=? ORDER BY id", (site_id,))


def add_photo(site_id: int, path: str, caption: str = "") -> int:
    return execute("INSERT INTO photos (site_id, path, caption) VALUES (?,?,?)", (site_id, path, caption))


def delete_photo(photo_id: int) -> None:
    execute("DELETE FROM photos WHERE id=?", (photo_id,))


# ---------------------------------------------------------------------------
# Кезеңдер, жәдігерлер, маршруттар, оқиғалар, сөздік
# ---------------------------------------------------------------------------
def get_periods() -> list[dict]:
    return query("SELECT * FROM periods ORDER BY ord")


def get_period(key: str) -> dict | None:
    r = query("SELECT * FROM periods WHERE key=?", (key,))
    return r[0] if r else None


def get_artifacts(period: str | None = None, category: str | None = None) -> list[dict]:
    rows = query("SELECT * FROM artifacts ORDER BY id")
    return [r for r in rows if (not period or r["period"] == period) and (not category or r["category"] == category)]


def update_artifact_model(art_id: int, path: str | None) -> None:
    execute("UPDATE artifacts SET model_path=? WHERE id=?", (path, art_id))


def get_routes() -> list[dict]:
    return query("SELECT * FROM routes ORDER BY id")


def get_events(period: str | None = None) -> list[dict]:
    if period:
        return query("SELECT * FROM events WHERE period=? ORDER BY year", (period,))
    return query("SELECT * FROM events ORDER BY year")


def get_glossary() -> list[dict]:
    return query("SELECT * FROM glossary ORDER BY term_kk")


# ---------------------------------------------------------------------------
# Викторина
# ---------------------------------------------------------------------------
def get_questions(lang: str, level: int | None = None) -> list[dict]:
    sql, params = "SELECT * FROM questions WHERE lang=?", [lang]
    if level:
        sql += " AND level<=?"
        params.append(level)
    rows = query(sql, tuple(params))
    for r in rows:
        r["options"] = json.loads(r["options"])
    return rows


def add_question(lang: str, level: int, question: str, options: list[str], answer: int, explanation: str) -> int:
    return execute(
        "INSERT INTO questions (level, answer, lang, question, options, explanation, source) VALUES (?,?,?,?,?,?, 'admin')",
        (level, answer, lang, question, json.dumps(options, ensure_ascii=False), explanation),
    )


def delete_question(qid: int) -> None:
    execute("DELETE FROM questions WHERE id=?", (qid,))


# ---------------------------------------------------------------------------
# Таңдаулылар
# ---------------------------------------------------------------------------
def get_favorites(user: str) -> list[int]:
    return [r["site_id"] for r in query("SELECT site_id FROM favorites WHERE user=?", (user,))]


def toggle_favorite(user: str, site_id: int) -> bool:
    """True — қосылды, False — алынып тасталды."""
    if site_id in get_favorites(user):
        execute("DELETE FROM favorites WHERE user=? AND site_id=?", (user, site_id))
        return False
    execute("INSERT OR IGNORE INTO favorites (user, site_id, created_at) VALUES (?,?,?)", (user, site_id, now()))
    return True


# ---------------------------------------------------------------------------
# Ұпайлар мен жетістіктер
# ---------------------------------------------------------------------------
GAMES = ["archaeologist", "puzzle", "quiz", "mapgame", "timeline"]


def add_score(user: str, game: str, score: int, level: int, details: str = "") -> int:
    return execute("INSERT INTO scores (user, game, score, level, details, created_at) VALUES (?,?,?,?,?,?)",
                   (user, game, int(score), int(level), details, now()))


def leaderboard(game: str | None = None, limit: int = 10) -> list[dict]:
    if game:
        return query("SELECT user, MAX(score) AS best, COUNT(*) AS plays FROM scores WHERE game=? "
                     "GROUP BY user ORDER BY best DESC LIMIT ?", (game, limit))
    return query("SELECT user, SUM(best) AS total FROM (SELECT user, game, MAX(score) AS best FROM scores "
                 "GROUP BY user, game) GROUP BY user ORDER BY total DESC LIMIT ?", (limit,))


def user_scores(user: str) -> list[dict]:
    return query("SELECT * FROM scores WHERE user=? ORDER BY created_at DESC", (user,))


def clear_scores() -> None:
    execute("DELETE FROM scores")


# ---------------------------------------------------------------------------
# Сауалнама және эксперимент
# ---------------------------------------------------------------------------
def add_survey(**kw) -> int:
    cols = ["age", "grade", "interest_before", "interest_after", "used_platform", "favorite_section", "usefulness", "comment"]
    return execute(f"INSERT INTO survey (created_at, {','.join(cols)}) VALUES (?, {','.join('?' * len(cols))})",
                   (now(), *[kw.get(k) for k in cols]))


def get_survey() -> list[dict]:
    return query("SELECT * FROM survey ORDER BY id")


def add_experiment(participant: str, grade: str, grp: str, score: int, total: int, duration: int, source: str = "app") -> int:
    return execute("INSERT INTO experiment (created_at, participant, grade, grp, score, total, duration_sec, source) "
                   "VALUES (?,?,?,?,?,?,?,?)", (now(), participant, grade, grp, score, total, duration, source))


def get_experiment() -> list[dict]:
    return query("SELECT * FROM experiment ORDER BY id")


def delete_research_rows(table: str, ids: list[int]) -> None:
    assert table in ("survey", "experiment")
    with connect() as c:
        c.executemany(f"DELETE FROM {table} WHERE id=?", [(i,) for i in ids])


# ---------------------------------------------------------------------------
# Келу статистикасы, параметрлер
# ---------------------------------------------------------------------------
def log_visit(page: str) -> None:
    try:
        execute("INSERT INTO visits (page, created_at) VALUES (?,?)", (page, now()))
    except sqlite3.Error:
        pass


def visits_by_page() -> list[dict]:
    return query("SELECT page, COUNT(*) AS n FROM visits GROUP BY page ORDER BY n DESC")


def clear_visits() -> None:
    execute("DELETE FROM visits")


def get_setting(key: str, default: str = "") -> str:
    r = query("SELECT value FROM settings WHERE key=?", (key,))
    return r[0]["value"] if r and r[0]["value"] is not None else default


def set_setting(key: str, value: str) -> None:
    execute("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))


# ---------------------------------------------------------------------------
# Басты беттегі статистика — тікелей базадан есептеледі
# ---------------------------------------------------------------------------
def get_stats() -> dict:
    with connect() as c:
        one = lambda sql: c.execute(sql).fetchone()[0]
        sites = _rows(c.execute("SELECT region, periods, type FROM sites"))
        periods_used = {p for s in sites for p in (s["periods"] or "").split(",") if p}
        return {
            "sites": len(sites),
            "regions": len({s["region"] for s in sites}),
            "periods": len(periods_used),
            "types": len({s["type"] for s in sites}),
            "artifacts": one("SELECT COUNT(*) FROM artifacts"),
            "routes": one("SELECT COUNT(*) FROM routes"),
            "questions": one("SELECT COUNT(*) FROM questions"),
            "games_played": one("SELECT COUNT(*) FROM scores"),
            "players": one("SELECT COUNT(DISTINCT user) FROM scores"),
            "survey": one("SELECT COUNT(*) FROM survey"),
            "experiment": one("SELECT COUNT(*) FROM experiment"),
            "visits": one("SELECT COUNT(*) FROM visits"),
            "unesco": sum(1 for s in _rows(c.execute("SELECT significance_kk, desc_kk FROM sites"))
                          if "ЮНЕСКО" in (s["significance_kk"] or "") + (s["desc_kk"] or "")),
        }


if __name__ == "__main__":
    init_db()
    print("DB:", DB_PATH)
    print(json.dumps(get_stats(), ensure_ascii=False, indent=2))
