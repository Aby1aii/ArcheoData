# -*- coding: utf-8 -*-
"""ArcheoTour — цифрлық туризм: виртуалды маршруттар, картадағы бағыт, аялдамалар, аудиогид."""
import streamlit as st

import database as db
import maps
import media
import ui
from i18n import SPEECH_LANG, lang, tr

ui.setup_page("tour", "ArcheoTour", "🧭")
L = lang()
ui.header("ArcheoTour", tr("Қазақстанның тарихи орындары бойынша виртуалды туристік маршруттар",
                           "Виртуальные туристические маршруты по историческим местам Казахстана",
                           "Virtual tourist routes across Kazakhstan's historic sites"), "🧭")

routes = db.get_routes()
rid = st.radio(tr("Маршрутты таңдаңыз", "Выберите маршрут", "Choose a route"), [r["id"] for r in routes], horizontal=True,
               format_func=lambda i: db.loc(next(r for r in routes if r["id"] == i), "name", L), key="tour_route")
route = next(r for r in routes if r["id"] == rid)
stops = [s for s in (db.get_site_by_slug(x) for x in route["sites"].split(",")) if s]
if st.session_state.get("_tour_rid") != rid:
    st.session_state["_tour_rid"] = rid
    st.session_state["tour_i"] = 0

ui.glass(f"<h3 style='margin:0'>🧭 {db.loc(route, 'name', L)}</h3>{db.loc(route, 'desc', L)}<br>"
         f"<span style='color:var(--muted)'>{tr('Аялдамалар', 'Остановок', 'Stops')}: {len(stops)} · "
         f"{' → '.join(db.loc(s, 'name', L) for s in stops)}</span>")
st.write("")

t1, t2 = st.tabs([tr("🗺️ Маршрут картасы", "🗺️ Карта маршрута", "🗺️ Route map"), tr("📡 Офлайн схема", "📡 Офлайн-схема", "📡 Offline scheme")])
with t1:
    ui.embed(maps.site_map(stops, L, route=True), height=430)
with t2:
    st.plotly_chart(maps.offline_figure(stops, L, route=True, show_regions=False), key="tour_off")
st.caption(tr("Сызық аялдамалардың ретін көрсетеді (жол маршруты емес).", "Линия показывает порядок остановок (не дорогу).",
              "The line shows the order of stops (not a road route)."))

ui.divider()
st.markdown(f"### 🎧 {tr('Виртуалды саяхат', 'Виртуальное путешествие', 'Virtual journey')}")
i = min(st.session_state.get("tour_i", 0), len(stops) - 1)
s = stops[i]
st.progress((i + 1) / len(stops), text=f"{tr('Аялдама', 'Остановка', 'Stop')} {i + 1} / {len(stops)}")
a, b = st.columns([1.2, 1])
with a:
    img = media.main_image(s, db.get_photos(s["id"]))
    st.image(str(img))
    if media.is_illustration(img):
        st.caption(tr("Иллюстрация, фото емес", "Иллюстрация, не фото", "Illustration, not a photo"))
with b:
    st.markdown(f"## {db.loc(s, 'name', L)}")
    st.markdown(f"📍 {db.region_name(s['region'], L)} · {s['dating']}")
    st.write(db.loc(s, "desc", L))
    speech = (tr(f"Аялдама {i + 1}. ", f"Остановка {i + 1}. ", f"Stop {i + 1}. ") + f"{db.loc(s, 'name', L)}. {db.loc(s, 'desc', L)}")
    ui.embed(media.speech_html(speech, SPEECH_LANG[L], L), height=60)
    if s.get("audio_path") and (media.BASE_DIR / s["audio_path"]).exists():
        st.audio(str(media.BASE_DIR / s["audio_path"]))
n1, n2, n3 = st.columns([1, 1, 2])
if n1.button(tr("◀ Алдыңғы", "◀ Назад", "◀ Previous"), disabled=i == 0, key="tour_prev"):
    st.session_state["tour_i"] = i - 1
    st.rerun()
if n2.button(tr("Келесі ▶", "Далее ▶", "Next ▶"), disabled=i == len(stops) - 1, key="tour_next", type="primary"):
    st.session_state["tour_i"] = i + 1
    st.rerun()
if n3.button(tr("📄 Нысанның толық парақшасы", "📄 Полная страница объекта", "📄 Full site page"), key="tour_open"):
    ui.open_site(s["id"])

with st.expander(tr("🎙️ Бүкіл маршрутты тыңдау", "🎙️ Прослушать весь маршрут", "🎙️ Listen to the whole route")):
    full = db.loc(route, "name", L) + ". " + db.loc(route, "desc", L) + " " + " ".join(
        f"{n}. {db.loc(x, 'name', L)}. {db.loc(x, 'desc', L)}" for n, x in enumerate(stops, 1))
    ui.embed(media.speech_html(full, SPEECH_LANG[L], L), height=60)
st.page_link("pages/5_ArcheoAI.py", label=tr("🤖 ArcheoAI экскурсоводымен өту →", "🤖 Пройти с экскурсоводом ArcheoAI →", "🤖 Tour with the ArcheoAI guide →"))
