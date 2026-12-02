# -*- coding: utf-8 -*-
"""
Сыртқы JS кітапханалар (Three.js, Leaflet, Model Viewer) static/vendor/ папкасында жергілікті сақталған —
платформа интернетсіз де жұмыс істейді. Static serving өшірулі болса немесе файл жоқ болса, CDN қолданылады.
"""
from pathlib import Path

VENDOR = Path(__file__).resolve().parent / "static" / "vendor"


def _prefix() -> str | None:
    try:
        import streamlit as st
        if not st.get_option("server.enableStaticServing"):
            return None
        base = (st.get_option("server.baseUrlPath") or "").strip("/")
        return f"/{base}/app/static/vendor/" if base else "/app/static/vendor/"
    except Exception:
        return None


def lib(rel: str, cdn: str) -> str:
    pre = _prefix()
    return pre + rel if pre and (VENDOR / rel).exists() else cdn


def three_urls() -> tuple[str, str]:
    core = lib("three/three.module.min.js", "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.min.js")
    addons = lib("three/addons/controls/OrbitControls.js", "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/OrbitControls.js")
    return core, addons.rsplit("controls/OrbitControls.js", 1)[0]


def jquery_url() -> str:
    return lib("jquery/jquery.min.js", "https://code.jquery.com/jquery-3.7.1.min.js")


def leaflet_urls() -> tuple[str, str]:
    return (lib("leaflet/leaflet.js", "https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js"),
            lib("leaflet/leaflet.css", "https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.css"))


def model_viewer_url() -> str:
    return lib("model-viewer/model-viewer.min.js", "https://cdn.jsdelivr.net/npm/@google/model-viewer@3.5.0/dist/model-viewer.min.js")
