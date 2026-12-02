# -*- coding: utf-8 -*-
"""Үш тілді интерфейс: қазақ (kk), орыс (ru), ағылшын (en)."""
import streamlit as st

LANGS = {"kk": "Қазақша", "ru": "Русский", "en": "English"}
SPEECH_LANG = {"kk": "kk-KZ", "ru": "ru-RU", "en": "en-US"}


def lang() -> str:
    return st.session_state.get("lang", "kk")


def tr(kk: str, ru: str | None = None, en: str | None = None) -> str:
    """Ағымдағы тілге сәйкес мәтінді қайтарады (аударма жоқ болса — қазақшасы)."""
    l = lang()
    if l == "ru" and ru:
        return ru
    if l == "en" and en:
        return en
    return kk
