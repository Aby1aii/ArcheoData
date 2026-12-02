# -*- coding: utf-8 -*-
"""ArcheoMap — Қазақстанның интерактивті картасы: іздеу, сүзгілер, спутник режимі, таңдаулылар."""
import streamlit as st

import database as db
import maps
import media
import ui
from data.seed_data import REGIONS, SITE_TYPES
from i18n import lang, tr

ui.setup_page("map", "ArcheoMap", "🗺️")
L = lang()
user = st.session_state["user"]
ui.header("ArcheoMap", tr("Қазақстанның тарихи-археологиялық мұраларының интерактивті картасы",
                          "Интерактивная карта историко-археологического наследия Казахстана",
                          "Interactive map of Kazakhstan's archaeological heritage"), "🗺️")

ALL = "__all__"
periods = ui.period_names()
used_regions = sorted({s["region"] for s in db.get_sites()}, key=lambda k: db.region_name(k, L))

c1, c2, c3, c4 = st.columns([2, 1.4, 1.2, 1.2])
search = c1.text_input(tr("🔎 Іздеу (атауы, ауданы)", "🔎 Поиск (название, район)", "🔎 Search (name, district)"), key="map_q")
region = c2.selectbox(tr("Облыс", "Область", "Region"), [ALL] + list(REGIONS),
                      format_func=lambda k: tr("Барлығы", "Все", "All") if k == ALL else
                      db.region_name(k, L) + (" ●" if k in used_regions else ""), key="map_region")
period = c3.selectbox(tr("Тарихи кезең", "Исторический период", "Period"), [ALL] + list(periods),
                      format_func=lambda k: tr("Барлығы", "Все", "All") if k == ALL else periods[k], key="map_period")
stype = c4.selectbox(tr("Нысан түрі", "Тип объекта", "Site type"), [ALL] + list(SITE_TYPES),
                     format_func=lambda k: tr("Барлығы", "Все", "All") if k == ALL else db.type_name(k, L), key="map_type")
c5, c6 = st.columns([2, 2])
mode = c5.radio(tr("Карта режимі", "Режим карты", "Map mode"), ["street", "sat"], horizontal=True,
                format_func=lambda k: tr("🗺️ Қарапайым", "🗺️ Обычная", "🗺️ Street") if k == "street" else tr("🛰️ Спутник", "🛰️ Спутник", "🛰️ Satellite"),
                key="map_mode")
only_fav = c6.toggle(tr("★ Тек таңдаулылар", "★ Только избранное", "★ Favourites only"), key="map_fav")

favs = set(db.get_favorites(user))
sites = db.get_sites(None if region == ALL else region, None if period == ALL else period,
                     None if stype == ALL else stype, search or None)
if only_fav:
    sites = [s for s in sites if s["id"] in favs]

st.caption(tr(f"Табылды: {len(sites)} нысан · Маркерді басып ақпарат алыңыз · Координаттар қорғау мақсатында жуықталған (~10 км).",
              f"Найдено: {len(sites)} · Нажмите на маркер · Координаты приблизительные (~10 км) в целях охраны.",
              f"Found: {len(sites)} · Click a marker · Coordinates are approximate (~10 km) for protection."))

if not sites:
    st.warning(tr("Сүзгілерге сәйкес нысан табылмады.", "По фильтрам ничего не найдено.", "No sites match the filters."))
else:
    center = (sum(s["lat"] for s in sites) / len(sites), sum(s["lon"] for s in sites) / len(sites)) if len(sites) < 15 else (48.2, 67.0)
    zoom = 5 if len(sites) > 3 else 6
    t1, t2 = st.tabs([tr("🗺️ Интерактивті карта", "🗺️ Интерактивная карта", "🗺️ Interactive map"),
                      tr("📡 Офлайн схема", "📡 Офлайн-схема", "📡 Offline scheme")])
    with t1:
        ui.embed(maps.site_map(sites, L, satellite=(mode == "sat"), favorites=favs, center=center, zoom=zoom), height=560)
    with t2:
        st.caption(tr("Бұл схема интернетсіз жұмыс істейді. Нүктені басып нысанды ашыңыз.",
                      "Схема работает без интернета. Нажмите на точку, чтобы открыть объект.",
                      "Works offline. Click a point to open the site."))
        ev = st.plotly_chart(maps.offline_figure(sites, L, highlight=favs), on_select="rerun", selection_mode="points", key="map_off")
        try:
            pts = ev.selection.points if ev else []
            sel = [p for p in pts if p.get("customdata")]
            if sel:
                ui.open_site(sel[0]["customdata"][0])
        except AttributeError:
            pass

ui.divider()
st.markdown(f"#### 📋 {tr('Нысандар тізімі', 'Список объектов', 'Site list')}")
for s in sites:
    with st.container(border=True):
        a, b, c, d = st.columns([1.1, 3.4, 1, 1])
        a.image(str(media.main_image(s, db.get_photos(s["id"]))))
        b.markdown(f"**{db.loc(s, 'name', L)}**  \n📍 {db.region_name(s['region'], L)} · {s['district'] or ''}  \n"
                   f"🕰 {', '.join(periods.get(p, p) for p in s['periods'].split(','))} · {db.type_name(s['type'], L)} · {s['dating']}")
        if c.button(tr("Ашу →", "Открыть →", "Open →"), key=f"open_{s['id']}"):
            ui.open_site(s["id"])
        is_fav = s["id"] in favs
        if d.button("★" if is_fav else "☆", key=f"fav_{s['id']}",
                    help=tr("Таңдаулыларға қосу/алу", "Добавить/убрать из избранного", "Add/remove favourite")):
            added = db.toggle_favorite(user, s["id"])
            st.toast(tr("Таңдаулыларға қосылды", "Добавлено в избранное", "Added to favourites") if added
                     else tr("Таңдаулылардан алынды", "Удалено из избранного", "Removed from favourites"))
            st.rerun()

with st.expander(tr(f"★ Менің таңдаулыларым ({user})", f"★ Моё избранное ({user})", f"★ My favourites ({user})")):
    fav_sites = [db.get_site(i) for i in db.get_favorites(user)]
    fav_sites = [f for f in fav_sites if f]
    if not fav_sites:
        st.write(tr("Әзірге таңдаулы нысан жоқ. Тізімдегі ☆ батырмасын басыңыз.", "Пока нет избранного. Нажмите ☆ в списке.",
                    "No favourites yet. Press ☆ in the list."))
    for f in fav_sites:
        st.write(f"★ {db.loc(f, 'name', L)} — {db.region_name(f['region'], L)}")
