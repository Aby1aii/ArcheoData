# -*- coding: utf-8 -*-
"""Модульдік тесттер: python -m pytest -q"""
import json

import database as db
import ai_assistant as ai
import maps
import media
import security


def setup_module(_):
    db.init_db()


def test_database_seeded():
    s = db.get_stats()
    assert s["sites"] == 15 and s["periods"] == 7 and s["routes"] == 5
    assert db.get_site_by_slug("abat_baitak")["region"] == "aktobe"


def test_coordinates_are_generalised():
    for s in db.get_sites():
        assert round(s["lat"], 2) == s["lat"] and round(s["lon"], 2) == s["lon"]


def test_every_site_has_sources():
    for s in db.get_sites():
        assert s["sources"] and len(s["sources"]) > 20, s["slug"]


def test_filters_and_favorites():
    assert all(s["region"] == "aktobe" for s in db.get_sites(region="aktobe"))
    assert len(db.get_sites(period="saka")) == 2
    assert db.toggle_favorite("t", 1) is True and 1 in db.get_favorites("t")
    assert db.toggle_favorite("t", 1) is False


def test_scores_leaderboard():
    db.add_score("u1", "quiz", 120, 2, json.dumps({"pct": .6}))
    assert db.leaderboard("quiz")[0]["user"] == "u1"


def test_ai_demo_mode_uses_database():
    r = ai.ask("Ботай", "kk")
    assert r.mode == "demo" and "Ботай" in r.text and r.sources
    assert ai.analyze_image(b"x", "image/jpeg").mode == "demo"   # жалған талдау жоқ


def test_media_outputs():
    s = db.get_site(1)
    assert media.qr_png("http://x")[:4] == b"\x89PNG"
    pdf = media.passport_pdf(s, "kk", "http://x", "Ақтөбе", "Кесене", "Орта ғасырлар", media.site_illustration(s))
    assert pdf[:4] == b"%PDF"
    assert media.sound_wav("win")[:4] == b"RIFF"
    assert "three" in media.three_html("vase")


def test_maps():
    html = maps.site_map(db.get_sites(), "kk")
    assert "leaflet" in html.lower()
    assert maps.offline_figure(db.get_sites(), "en").data


def test_security():
    h = security.hash_password("secret-123")
    assert security.verify_password("secret-123", h) and not security.verify_password("bad", h)
