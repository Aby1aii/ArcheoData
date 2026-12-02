# -*- coding: utf-8 -*-
"""ArcheoMuseum — виртуалды 3D музей (Three.js демонстрациялық модельдер + GLB/GLTF жүктеу Model Viewer арқылы)."""
from pathlib import Path

import streamlit as st

import database as db
import media
import ui
from i18n import lang, tr

ui.setup_page("museum", "ArcheoMuseum", "🏛️")
L = lang()
ui.header("ArcheoMuseum", tr("Виртуалды 3D музей: жәдігерлерді 360° айналдырып, үлкейтіп, жан-жақты қараңыз",
                             "Виртуальный 3D-музей: вращайте экспонаты на 360°, приближайте и рассматривайте",
                             "Virtual 3D museum: rotate exhibits 360°, zoom and explore"), "🏛️")

CATS = {
    "ceramics": tr("🏺 Ежелгі қыш ыдыстар", "🏺 Древняя керамика", "🏺 Ancient pottery"),
    "gold": tr("👑 Алтын адамның әшекейлері", "👑 Украшения Золотого человека", "👑 Golden Man ornaments"),
    "coins": tr("🪙 Ежелгі монеталар", "🪙 Древние монеты", "🪙 Ancient coins"),
    "petroglyphs": tr("🪨 Тасқа қашалған таңбалар", "🪨 Наскальные знаки", "🪨 Rock carvings"),
    "household": tr("🍲 Тұрмыстық бұйымдар", "🍲 Бытовые предметы", "🍲 Household items"),
    "stone": tr("🗿 Тас мүсіндер", "🗿 Каменные изваяния", "🗿 Stone statues"),
    "architecture": tr("🕌 Кесенелердің 3D модельдері", "🕌 3D-модели мавзолеев", "🕌 3D mausoleum models"),
}

st.markdown(ui.reconstruction_badge() + " " + tr(
    "Барлық модельдер — жалпыланған демонстрациялық реконструкциялар. Нақты жәдігерлердің 3D сканерлерін (GLB/GLTF) әкімші панелі арқылы жүктеуге болады.",
    "Все модели — обобщённые демонстрационные реконструкции. 3D-сканы реальных предметов (GLB/GLTF) загружаются через админ-панель.",
    "All models are generalised demo reconstructions. 3D scans (GLB/GLTF) of real objects can be uploaded via the admin panel."),
    unsafe_allow_html=True)
st.write("")

periods = ui.period_names()
c1, c2 = st.columns(2)
cat = c1.selectbox(tr("Зал (санат)", "Зал (категория)", "Hall (category)"), ["all"] + list(CATS),
                   format_func=lambda k: tr("Барлық залдар", "Все залы", "All halls") if k == "all" else CATS[k], key="mus_cat")
per = c2.selectbox(tr("Кезең", "Период", "Period"), ["all"] + list(periods),
                   format_func=lambda k: tr("Барлығы", "Все", "All") if k == "all" else periods[k], key="mus_per")
arts = db.get_artifacts(None if per == "all" else per, None if cat == "all" else cat)

if not arts:
    st.info(tr("Бұл сүзгі бойынша жәдігер жоқ.", "Нет экспонатов по этому фильтру.", "No exhibits for this filter."))
else:
    names = {a["id"]: db.loc(a, "name", L) for a in arts}
    chosen = st.radio(tr("Экспонат", "Экспонат", "Exhibit"), list(names), format_func=lambda i: names[i], horizontal=True, key="mus_art")
    art = next(a for a in arts if a["id"] == chosen)
    v, info = st.columns([1.7, 1])
    with v:
        if art.get("model_path") and (media.BASE_DIR / art["model_path"]).exists():
            ui.embed(media.model_viewer_html((media.BASE_DIR / art["model_path"]).read_bytes(), Path(art["model_path"]).name, L), height=450)
        else:
            ui.embed(media.three_html(art["kind"], L, 440), height=450)
    with info:
        site = db.get_site_by_slug(art["site_slug"]) if art.get("site_slug") else None
        ui.glass(f"<h3 style='margin-top:0'>{db.loc(art, 'name', L)}</h3>"
                 f"<b>{tr('Кезең', 'Период', 'Period')}:</b> {periods.get(art['period'], art['period'])}<br>"
                 f"<b>{tr('Материал', 'Материал', 'Material')}:</b> {db.loc(art, 'material', L)}<br>"
                 f"<b>{tr('Зал', 'Зал', 'Hall')}:</b> {CATS.get(art['category'], art['category'])}<br><br>"
                 f"{db.loc(art, 'desc', L)}<br><br>{ui.reconstruction_badge()}")
        if site:
            st.write("")
            if st.button(tr(f"Байланысты нысан: {db.loc(site, 'name', L)} →", f"Связанный объект: {db.loc(site, 'name', L)} →",
                            f"Related site: {db.loc(site, 'name', L)} →"), key="mus_site"):
                ui.open_site(site["id"])
        st.caption(tr("🖱️ Тінтуірмен 360° айналдырыңыз, дөңгелекпен үлкейтіңіз. Телефонда — екі саусақпен.",
                      "🖱️ Вращайте мышью на 360°, колесо — масштаб. На телефоне — двумя пальцами.",
                      "🖱️ Drag to rotate 360°, scroll to zoom. On phones use two fingers."))

ui.divider()
st.markdown(f"#### 🕌 {tr('Тарихи нысандардың схемалық 3D модельдері', 'Схематические 3D-модели объектов', 'Schematic 3D models of sites')}")
sites = db.get_sites()
sid = st.selectbox(tr("Нысан", "Объект", "Site"), [s["id"] for s in sites],
                   format_func=lambda i: db.loc(next(s for s in sites if s["id"] == i), "name", L), key="mus_site_sel")
s = db.get_site(sid)
if s.get("model_path") and (media.BASE_DIR / s["model_path"]).exists():
    ui.embed(media.model_viewer_html((media.BASE_DIR / s["model_path"]).read_bytes(), Path(s["model_path"]).name, L), height=450)
else:
    ui.embed(media.three_html(media.TYPE_TO_KIND.get(s["type"], "mausoleum"), L, 400), height=410)

ui.divider()
st.markdown(f"#### 📤 {tr('Өз 3D моделіңізді қарау (GLB / GLTF)', 'Просмотр своей 3D-модели (GLB / GLTF)', 'View your own 3D model (GLB / GLTF)')}")
st.caption(tr("Файл тек қарау үшін ашылады және сақталмайды. Музейге тұрақты қосу — әкімші панелі арқылы. GLTF үшін барлық текстуралар файлдың ішінде болуы керек (embedded).",
              "Файл только просматривается и не сохраняется. Постоянно добавить — через админ-панель. GLTF должен быть embedded.",
              "The file is only previewed, not saved. Add permanently via the admin panel. GLTF must be embedded."))
up = st.file_uploader("GLB / GLTF", type=["glb", "gltf"], key="mus_up")
if up is not None:
    data = up.getvalue()
    if len(data) > 25 * 1024 * 1024:
        st.error(tr("Файл тым үлкен (25 МБ-тан аспауы керек).", "Файл слишком большой (макс. 25 МБ).", "File too large (max 25 MB)."))
    else:
        ui.embed(media.model_viewer_html(data, up.name, L), height=450)
