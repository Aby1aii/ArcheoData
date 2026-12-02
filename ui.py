# -*- coding: utf-8 -*-
"""
ArcheoData — ортақ интерфейс модулі: бет баптауы, тақырып (қараңғы/жарық), тіл, бүйір панелі,
CSS дизайн-жүйесі (glassmorphism, ою-өрнек, hover-эффектілер), карточкалар.
"""
from __future__ import annotations

import base64
import socket
from functools import lru_cache
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

import database as db
from i18n import LANGS, lang, tr

BASE_DIR = Path(__file__).resolve().parent
ASSETS = BASE_DIR / "assets"
load_dotenv(BASE_DIR / ".env")

# Қошқар мүйіз мотивіндегі ою-өрнек (SVG), фон үшін
ORNAMENT_SVG = """<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120' viewBox='0 0 120 120'>
<g fill='none' stroke='#c9a24b' stroke-width='1.4' opacity='0.16'>
<path d='M60 60 C60 40 80 36 84 50 C88 62 74 66 70 58'/><path d='M60 60 C60 40 40 36 36 50 C32 62 46 66 50 58'/>
<path d='M60 60 C60 80 80 84 84 70 C88 58 74 54 70 62'/><path d='M60 60 C60 80 40 84 36 70 C32 58 46 54 50 62'/>
<path d='M0 0 L20 0 M0 0 L0 20 M120 120 L100 120 M120 120 L120 100'/><circle cx='60' cy='60' r='3'/>
</g></svg>"""


def ornament_uri() -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(ORNAMENT_SVG.encode()).decode()


@st.cache_resource
def _init_database() -> bool:
    db.init_db()
    return True


def _css(theme: str) -> str:
    dark = theme == "dark"
    v = {
        "bg": "#0b1f19" if dark else "#f3ead6",
        "bg2": "#10302a" if dark else "#e9dcc0",
        "text": "#f1e7cf" if dark else "#2a2016",
        "muted": "#bfb294" if dark else "#6b5a43",
        "gold": "#d4af5a" if dark else "#9a7424",
        "gold2": "#f0d58c" if dark else "#b8892c",
        "brown": "#6b4a2b",
        "glass": "rgba(16,48,40,0.55)" if dark else "rgba(255,250,238,0.70)",
        "border": "rgba(212,175,90,0.35)" if dark else "rgba(154,116,36,0.35)",
    }
    orn = ornament_uri()
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;700&family=Inter:wght@400;600&display=swap');
:root {{ --bg:{v['bg']}; --bg2:{v['bg2']}; --text:{v['text']}; --muted:{v['muted']}; --gold:{v['gold']};
        --gold2:{v['gold2']}; --brown:{v['brown']}; --glass:{v['glass']}; --border:{v['border']}; }}
.stApp {{
  background: radial-gradient(1200px 600px at 10% -10%, rgba(212,175,90,0.12), transparent 60%),
              radial-gradient(900px 500px at 110% 10%, rgba(107,74,43,0.25), transparent 60%),
              url("{orn}"), var(--bg);
  color: var(--text); font-family: 'Inter', 'Segoe UI', sans-serif;
}}
[data-testid="stSidebar"] {{ background: linear-gradient(180deg, var(--bg2), var(--bg)); border-right: 1px solid var(--border); }}
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"], [data-testid="stCaptionContainer"],
.stApp h1, .stApp h2, .stApp h3, .stApp h4, [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {{ color: var(--text); }}
.stApp h1, .stApp h2, .stApp h3 {{ font-family: 'Cormorant Garamond', Georgia, serif; letter-spacing: .3px; }}
.ad-title {{ font-family:'Cormorant Garamond',Georgia,serif; font-size:2.6rem; font-weight:700; margin:0;
  background: linear-gradient(90deg, var(--gold2), var(--gold), #a8763a); -webkit-background-clip:text; background-clip:text; color:transparent; }}
.ad-sub {{ color: var(--muted); font-size:1.05rem; margin-top:.2rem; }}
.ad-divider {{ height:14px; margin:18px 0; background: url("{orn}") repeat-x center/28px; opacity:.9; border-top:1px solid var(--border); }}
.ad-glass {{ background: var(--glass); border:1px solid var(--border); border-radius:18px; padding:18px 20px;
  backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); box-shadow: 0 10px 30px rgba(0,0,0,.18); }}
.ad-grid {{ display:grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap:18px; }}
.ad-card {{ position:relative; border-radius:18px; overflow:hidden; background:var(--glass); border:1px solid var(--border);
  transition: transform .45s cubic-bezier(.2,.8,.2,1), box-shadow .45s; transform-style:preserve-3d; }}
.ad-card:hover {{ transform: perspective(900px) rotateX(4deg) rotateY(-5deg) translateY(-6px) scale(1.02);
  box-shadow: 0 22px 40px rgba(0,0,0,.35), 0 0 0 1px var(--gold), 0 0 28px rgba(212,175,90,.35); }}
.ad-card img {{ width:100%; height:150px; object-fit:cover; display:block; transition: transform .6s; }}
.ad-card:hover img {{ transform: scale(1.08); }}
.ad-card .b {{ padding:12px 14px 14px; }}
.ad-card h4 {{ margin:0 0 4px; font-family:'Cormorant Garamond',Georgia,serif; font-size:1.25rem; color:var(--gold2); }}
.ad-card p {{ margin:0; font-size:.86rem; color:var(--muted); }}
.ad-tag {{ display:inline-block; font-size:.72rem; padding:2px 8px; border-radius:999px; border:1px solid var(--border);
  color:var(--gold2); margin:6px 4px 0 0; background:rgba(212,175,90,.08); }}
.ad-stat {{ text-align:center; padding:16px 8px; border-radius:16px; background:var(--glass); border:1px solid var(--border);
  transition: transform .3s; }}
.ad-stat:hover {{ transform: translateY(-4px); }}
.ad-stat .n {{ font-family:'Cormorant Garamond',Georgia,serif; font-size:2.4rem; font-weight:700; color:var(--gold2); line-height:1; }}
.ad-stat .l {{ font-size:.82rem; color:var(--muted); margin-top:6px; }}
.ad-badge {{ display:inline-block; padding:3px 10px; border-radius:8px; font-size:.78rem; font-weight:600;
  background:rgba(180,60,40,.15); color:#e7987f; border:1px solid rgba(231,152,127,.4); }}
.ad-ok {{ background:rgba(60,160,110,.15); color:#8fd6ae; border-color:rgba(143,214,174,.4); }}
.ad-feature {{ padding:16px; border-radius:16px; background:var(--glass); border:1px solid var(--border); height:100%;
  transition: all .35s; }}
.ad-feature:hover {{ border-color: var(--gold); transform: translateY(-4px); }}
.ad-feature .i {{ font-size:1.6rem; }} .ad-feature b {{ color:var(--gold2); }}
.stButton > button, .stDownloadButton > button, [data-testid="stMain"] [data-testid="stPageLink"] a {{
  border-radius: 12px !important; border: 1px solid var(--gold) !important; transition: all .25s; }}
[data-testid="stSidebar"] [data-testid="stPageLink"] a {{ padding: 2px 10px; border-radius: 10px; border: 1px solid transparent; }}
[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {{ border-color: var(--border); background: rgba(212,175,90,.10); }}
.stButton > button:hover, .stDownloadButton > button:hover {{ box-shadow: 0 0 18px rgba(212,175,90,.45); transform: translateY(-1px); }}
[data-testid="stMain"] [data-testid="stPageLink"] a {{ background: linear-gradient(90deg, rgba(212,175,90,.18), rgba(107,74,43,.18)); padding: 8px 14px; }}
@media (max-width: 640px) {{ .ad-title {{ font-size:1.9rem; }} .ad-card img {{ height:120px; }} }}
</style>"""


def apply_query_lang() -> None:
    """Сілтеме / QR арқылы келгенде ?lang=.. параметрін бір рет қолдану."""
    ss = st.session_state
    ss.setdefault("lang", "kk")
    if not ss.get("_qp_applied"):
        qlang = st.query_params.get("lang")
        if qlang in LANGS:
            ss["lang"] = qlang
        if st.query_params.get("theme") in ("dark", "light"):
            ss["theme"] = st.query_params.get("theme")
        ss["_qp_applied"] = True


def setup_page(page_key: str, title: str, icon: str = "🏺", layout: str = "wide") -> None:
    """Әр беттің басында шақырылады."""
    st.set_page_config(page_title=f"{title} · ArcheoData", page_icon=icon, layout=layout)
    _init_database()
    ss = st.session_state
    ss.setdefault("lang", "kk")
    ss.setdefault("theme", "dark")
    ss.setdefault("user", "Қонақ")
    ss.setdefault("sound", True)
    ss.setdefault("_visited", set())
    apply_query_lang()
    if page_key not in ss["_visited"]:
        db.log_visit(page_key)
        ss["_visited"].add(page_key)
    st.markdown(_css(ss["theme"]), unsafe_allow_html=True)
    _sidebar()


NAV = [  # (файл, белгіше, kk, ru, en)
    ("app.py", "🏺", "Басты бет", "Главная", "Home"),
    ("pages/1_ArcheoMap.py", "🗺️", "ArcheoMap", None, None),
    ("pages/2_Site.py", "🏛️", "Нысан паспорты", "Паспорт объекта", "Site passport"),
    ("pages/3_ArcheoMuseum.py", "🏺", "ArcheoMuseum", None, None),
    ("pages/4_ArcheoTime.py", "⏳", "ArcheoTime", None, None),
    ("pages/5_ArcheoAI.py", "🤖", "ArcheoAI", None, None),
    ("pages/6_ArcheoQuest.py", "🎮", "ArcheoQuest", None, None),
    ("pages/7_ArcheoScan.py", "🔍", "ArcheoScan", None, None),
    ("pages/8_ArcheoQR.py", "📱", "ArcheoQR", None, None),
    ("pages/9_ArcheoTour.py", "🧭", "ArcheoTour", None, None),
    ("pages/10_ArcheoResearch.py", "🔬", "ArcheoResearch", None, None),
    ("pages/11_Creative_Industry.py", "🎨", "Креативті индустрия", "Креативная индустрия", "Creative industry"),
    ("pages/12_Authors.py", "👥", "Жоба авторлары", "Авторы проекта", "Authors"),
    ("pages/13_Admin.py", "🔐", "Әкімшілік панелі", "Админ-панель", "Admin panel"),
]


def _sidebar() -> None:
    ss = st.session_state
    with st.sidebar:
        st.markdown(
            "<div style='text-align:center;margin-bottom:6px'>"
            f"<img src='data:image/svg+xml;base64,{logo_b64()}' width='64'/>"
            "<div class='ad-title' style='font-size:1.7rem'>ArcheoData</div>"
            f"<div class='ad-sub' style='font-size:.85rem'>{tr('Өткенді таны. Болашаққа сақта!', 'Познай прошлое. Сохрани для будущего!', 'Know the past. Preserve it for the future!')}</div>"
            "</div>", unsafe_allow_html=True)
        for path, icon, kk, ru, en in NAV:
            st.page_link(path, label=tr(kk, ru, en), icon=icon)
        st.markdown("<div class='ad-divider' style='margin:8px 0'></div>", unsafe_allow_html=True)
        keys = list(LANGS)
        ss["lang"] = st.selectbox("🌐 Тіл / Язык / Language", keys, index=keys.index(ss["lang"]),
                                  format_func=lambda k: LANGS[k], key="_lang_sel")
        dark = st.toggle(tr("🌙 Қараңғы режим", "🌙 Тёмная тема", "🌙 Dark mode"), value=ss["theme"] == "dark", key="_theme_t")
        new_theme = "dark" if dark else "light"
        if new_theme != ss["theme"]:
            ss["theme"] = new_theme
            st.rerun()
        ss["sound"] = st.toggle(tr("🔊 Дыбыс эффектілері", "🔊 Звуковые эффекты", "🔊 Sound effects"), value=ss["sound"], key="_snd_t")
        name = st.text_input(tr("👤 Есіміңіз (ұпай мен таңдаулылар үшін)", "👤 Ваше имя (для очков и избранного)",
                                "👤 Your name (for scores & favourites)"), value=ss["user"], max_chars=30, key="_user_in")
        name = (name or "").strip() or "Қонақ"
        ss["user"] = name
        st.caption("© 2026 ArcheoData · Сарабек Берік, Жалғасбай Мади")


@lru_cache(maxsize=1)
def logo_b64() -> str:
    svg = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'>
<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#f0d58c'/><stop offset='1' stop-color='#a8763a'/></linearGradient></defs>
<circle cx='50' cy='50' r='46' fill='#0f2a22' stroke='url(#g)' stroke-width='4'/>
<path d='M28 70 L28 48 Q50 18 72 48 L72 70 Z' fill='none' stroke='url(#g)' stroke-width='4'/>
<path d='M40 70 L40 56 Q50 44 60 56 L60 70' fill='none' stroke='url(#g)' stroke-width='3'/>
<path d='M50 22 L50 14' stroke='url(#g)' stroke-width='3'/><circle cx='50' cy='12' r='3' fill='#f0d58c'/>
<path d='M22 76 H78' stroke='url(#g)' stroke-width='4' stroke-linecap='round'/>
<path d='M34 84 C34 78 44 78 44 84 M56 84 C56 78 66 78 66 84' fill='none' stroke='#d4af5a' stroke-width='2'/>
</svg>"""
    return base64.b64encode(svg.encode()).decode()


def header(title: str, subtitle: str = "", icon: str = "") -> None:
    st.markdown(f"<div class='ad-title'>{icon} {title}</div><div class='ad-sub'>{subtitle}</div>", unsafe_allow_html=True)
    divider()


def divider() -> None:
    st.markdown("<div class='ad-divider'></div>", unsafe_allow_html=True)


def glass(html: str) -> None:
    st.markdown(f"<div class='ad-glass'>{html}</div>", unsafe_allow_html=True)


def stat_tiles(items: list[tuple[str, str]]) -> None:
    cols = st.columns(len(items))
    for c, (n, label) in zip(cols, items):
        c.markdown(f"<div class='ad-stat'><div class='n'>{n}</div><div class='l'>{label}</div></div>", unsafe_allow_html=True)


def reconstruction_badge() -> str:
    return "<span class='ad-badge'>" + tr("Реконструкция · тарихи түпнұсқа емес", "Реконструкция · не исторический оригинал",
                                         "Reconstruction · not a historical original") + "</span>"


def site_card_html(site: dict, img_b64: str) -> str:
    L = lang()
    periods = {p["key"]: db.loc(p, "name", L) for p in db.get_periods()}
    tags = "".join(f"<span class='ad-tag'>{periods.get(p, p)}</span>" for p in (site["periods"] or "").split(",") if p)
    return (f"<div class='ad-card'><img src='data:image/jpeg;base64,{img_b64}' alt=''/>"
            f"<div class='b'><h4>{db.loc(site, 'name', L)}</h4><p>📍 {db.region_name(site['region'], L)} · {site['dating'] or ''}</p>{tags}</div></div>")


def open_site(site_id: int) -> None:
    st.session_state["site_id"] = int(site_id)
    st.switch_page("pages/2_Site.py")


@st.cache_data(ttl=60, show_spinner=False)
def internet_ok(host: str = "api.groq.com", port: int = 443) -> bool:
    """Сервердің интернетке шыға алатынын тексереді (ЖИ API үшін)."""
    try:
        socket.create_connection((host, port), timeout=2).close()
        return True
    except OSError:
        return False


def offline_note(what: str) -> None:
    st.info("📡 " + tr(f"{what} интернет арқылы жүктеледі. Байланыс болмаса, төменде балама көрініс беріледі.",
                        f"{what} загружается из интернета. Без связи ниже показан альтернативный вид.",
                        f"{what} loads from the internet. Without a connection, an alternative view is shown below."))


def base_url() -> str:
    """QR-кодтар үшін сайттың жария мекенжайы (.env → APP_BASE_URL)."""
    import os
    return os.getenv("APP_BASE_URL", "http://localhost:8501").rstrip("/")


def site_url(site_id: int) -> str:
    return f"{base_url()}/Site?id={site_id}&lang={lang()}"


def period_names() -> dict:
    L = lang()
    return {p["key"]: db.loc(p, "name", L) for p in db.get_periods()}


def embed(html: str, height: int) -> None:
    """HTML/JS компонентін iframe ішінде көрсету (жаңа st.iframe, ескі нұсқаларда components.html)."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:  # Streamlit < 1.5x
        import streamlit.components.v1 as components
        components.html(html, height=height)
