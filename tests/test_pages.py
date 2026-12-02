# -*- coding: utf-8 -*-
"""Барлық беттерді Streamlit AppTest арқылы іске қосып, қатесіз жұмыс істейтінін тексереді."""
import pytest
from streamlit.testing.v1 import AppTest

from conftest import ROOT

PAGES = sorted(p.name for p in (ROOT / "pages").glob("*.py"))


def _run(page=None, lang="kk"):
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
    at.session_state["lang"] = lang
    at.run()
    if page:
        at.switch_page(f"pages/{page}")
        at.run()
    return at


@pytest.mark.parametrize("lang", ["kk", "ru", "en"])
def test_home(lang):
    at = _run(lang=lang)
    assert not at.exception, at.exception


@pytest.mark.parametrize("page", PAGES)
def test_page_runs(page):
    at = _run(page)
    assert not at.exception, [e.value for e in at.exception]


def test_research_with_data():
    import database as db
    db.init_db()
    for i in range(6):
        db.add_experiment(f"t{i}", "9A", "text" if i % 2 else "platform", 4 + i % 3, 8, 300)
        db.add_survey(age=15, grade="9A", interest_before=3, interest_after=4, used_platform="Иә",
                      favorite_section="ArcheoMap", usefulness=4, comment="")
    at = _run("10_ArcheoResearch.py")
    assert not at.exception, [e.value for e in at.exception]


def test_admin_login_and_tabs():
    at = _run("13_Admin.py")
    at.text_input[0].set_value("admin")
    at.text_input[1].set_value("test-pass-123")
    at.button[0].click().run()
    assert at.session_state["admin_ok"] is True
    assert not at.exception, [e.value for e in at.exception]


def test_quest_quiz_round():
    at = _run("6_ArcheoQuest.py")
    at.button(key="quiz_new").click().run()
    for i in range(10):
        key = next(b.key for b in at.button if b.key and b.key.startswith(f"qa_{i}_"))
        at.button(key=key).click().run()
        at.button(key=f"qn_{i}").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.session_state["saved_quiz"] is True
