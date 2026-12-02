# -*- coding: utf-8 -*-
"""
ArcheoData — веб-платформаның басты беті және кіру нүктесі.
Іске қосу:  streamlit run app.py

«Өткенді таны. Болашаққа сақта!»
Авторлар: Сарабек Берік, Жалғасбай Мади — Ақтөбе облыстық мамандандырылған лицей-интернаты.
"""
import streamlit as st

import database as db
import maps
import media
import ui
from i18n import lang, tr

ui.setup_page("home", "ArcheoData", "🏺")
L = lang()

ui.embed(media.hero_html(
    "ArcheoData",
    tr("Өткенді таны. Болашаққа сақта!", "Познай прошлое. Сохрани для будущего!", "Know the past. Preserve it for the future!"),
    tr("Қазақстанның тарихи-археологиялық мұраларын цифрландыру және интерактивті картасын әзірлеу",
       "Оцифровка историко-археологического наследия Казахстана и создание интерактивной карты",
       "Digitising Kazakhstan's historical and archaeological heritage and building an interactive map"),
), height=450)

c1, c2, c3 = st.columns([1, 1, 2])
with c1:
    st.page_link("pages/1_ArcheoMap.py", label=tr("🧭 Саяхатты бастау", "🧭 Начать путешествие", "🧭 Start the journey"))
with c2:
    st.page_link("pages/3_ArcheoMuseum.py", label=tr("🏛️ 3D музейге кіру", "🏛️ Войти в 3D-музей", "🏛️ Enter the 3D museum"))

ui.divider()

# --- Мақсат -------------------------------------------------------------------
st.markdown(f"### 🎯 {tr('Жобаның мақсаты', 'Цель проекта', 'Project goal')}")
ui.glass(tr(
    "Қазақстанның тарихи-археологиялық мұраларын цифрландыру, ескерткіштерді интерактивті картада көрсету, виртуалды музей құру, "
    "жасанды интеллект пен ойын технологиялары арқылы жастардың тарихқа қызығушылығын арттыру және цифрлық туризмді дамыту.",
    "Оцифровка историко-археологического наследия Казахстана, показ памятников на интерактивной карте, создание виртуального музея, "
    "повышение интереса молодёжи к истории с помощью ИИ и игровых технологий, развитие цифрового туризма.",
    "To digitise Kazakhstan's archaeological heritage, show monuments on an interactive map, build a virtual museum, "
    "raise young people's interest in history through AI and games, and develop digital tourism."))

# --- Статистика (базадан автоматты) -------------------------------------------
st.markdown(f"### 📊 {tr('Платформа сандармен', 'Платформа в цифрах', 'Platform in numbers')}")
s = db.get_stats()
ui.stat_tiles([
    (s["sites"], tr("тарихи нысан", "исторических объектов", "heritage sites")),
    (s["regions"], tr("өңір", "регионов", "regions")),
    (s["periods"], tr("тарихи кезең", "исторических периодов", "periods")),
    (s["artifacts"], tr("3D жәдігер", "3D-артефактов", "3D artifacts")),
    (s["routes"], tr("маршрут", "маршрутов", "routes")),
    (s["unesco"], tr("ЮНЕСКО нысаны", "объектов ЮНЕСКО", "UNESCO sites")),
])
st.write("")
ui.stat_tiles([
    (s["questions"], tr("викторина сұрағы", "вопросов викторины", "quiz questions")),
    (s["games_played"], tr("ойын ойналды", "сыграно игр", "games played")),
    (s["players"], tr("ойыншы", "игроков", "players")),
    (s["survey"] + s["experiment"], tr("зерттеу жазбасы", "записей исследования", "research records")),
])
st.caption(tr("Көрсеткіштер SQLite деректер базасынан әр жүктелгенде есептеледі.",
              "Показатели вычисляются из базы данных SQLite при каждой загрузке.",
              "Figures are computed live from the SQLite database."))

ui.divider()

# --- Танымал орындар ----------------------------------------------------------
st.markdown(f"### ⭐ {tr('Танымал тарихи орындар', 'Популярные исторические места', 'Popular heritage sites')}")
featured = [x for x in db.get_sites() if x["featured"]][:8]
cards = []
for site in featured:
    img = media.main_image(site, db.get_photos(site["id"]))
    cards.append(f"<a href='./Site?id={site['id']}&lang={L}&theme={st.session_state['theme']}' target='_self' style='text-decoration:none'>"
                 f"{ui.site_card_html(site, media.image_b64(img))}</a>")
st.markdown("<div class='ad-grid'>" + "".join(cards) + "</div>", unsafe_allow_html=True)

# --- Карта --------------------------------------------------------------------
ui.divider()
st.markdown(f"### 🗺️ {tr('Қазақстанның интерактивті картасы', 'Интерактивная карта Казахстана', 'Interactive map of Kazakhstan')}")
all_sites = db.get_sites()
tab1, tab2 = st.tabs([tr("Интерактивті карта", "Интерактивная карта", "Interactive map"),
                      tr("Офлайн схема", "Офлайн-схема", "Offline scheme")])
with tab1:
    ui.embed(maps.site_map(all_sites, L), height=460)
with tab2:
    st.plotly_chart(maps.offline_figure(all_sites, L), key="home_off")

# --- Мүмкіндіктер -------------------------------------------------------------
ui.divider()
st.markdown(f"### ✨ {tr('Платформа мүмкіндіктері', 'Возможности платформы', 'Platform features')}")
features = [
    ("pages/1_ArcheoMap.py", "🗺️", "ArcheoMap", tr("Интерактивті карта, сүзгілер, таңдаулылар", "Карта, фильтры, избранное", "Map, filters, favourites")),
    ("pages/3_ArcheoMuseum.py", "🏛️", "ArcheoMuseum", tr("3D виртуалды музей, GLB жүктеу", "3D-музей, загрузка GLB", "3D museum, GLB upload")),
    ("pages/4_ArcheoTime.py", "⏳", "ArcheoTime", tr("Уақыт машинасы, Before/After", "Машина времени, Before/After", "Time machine, Before/After")),
    ("pages/5_ArcheoAI.py", "🤖", "ArcheoAI", tr("ЖИ экскурсовод, 3 тілде", "ИИ-экскурсовод на 3 языках", "AI guide in 3 languages")),
    ("pages/6_ArcheoQuest.py", "🎮", "ArcheoQuest", tr("5 танымдық ойын, медальдар", "5 игр, медали", "5 games, medals")),
    ("pages/7_ArcheoScan.py", "🔍", "ArcheoScan", tr("Жәдігерді ЖИ арқылы тану", "Распознавание артефактов ИИ", "AI artifact recognition")),
    ("pages/8_ArcheoQR.py", "📱", "ArcheoQR", tr("QR-код, PDF паспорт", "QR-код, PDF-паспорт", "QR codes, PDF passport")),
    ("pages/9_ArcheoTour.py", "🧭", "ArcheoTour", tr("Виртуалды маршруттар, аудиогид", "Маршруты, аудиогид", "Virtual routes, audio guide")),
    ("pages/10_ArcheoResearch.py", "🔬", "ArcheoResearch", tr("Зерттеу, сауалнама, эксперимент", "Исследование, опрос, эксперимент", "Research, survey, experiment")),
]
for row in range(0, len(features), 3):
    cols = st.columns(3)
    for col, (page, icon, name, desc) in zip(cols, features[row:row + 3]):
        with col:
            st.markdown(f"<div class='ad-feature'><div class='i'>{icon}</div><b>{name}</b><br><span style='color:var(--muted)'>{desc}</span></div>",
                        unsafe_allow_html=True)
            st.page_link(page, label=tr("Ашу →", "Открыть →", "Open →"))

# --- Ғылыми зерттеу -----------------------------------------------------------
ui.divider()
st.markdown(f"### 🔬 {tr('Ғылыми зерттеу туралы', 'О научном исследовании', 'About the research')}")
ui.glass(tr(
    "<b>Болжам:</b> интерактивті цифрлық платформа (карта, 3D музей, ойындар, ЖИ экскурсовод) оқушылардың тарихи-археологиялық "
    "білімін және тарихқа қызығушылығын қарапайым мәтіндік материалға қарағанда тиімдірек арттырады. Платформаға сауалнама мен "
    "салыстырмалы эксперимент модулі енгізілген — нәтижелер тек нақты жиналған деректерден есептеледі.",
    "<b>Гипотеза:</b> интерактивная цифровая платформа эффективнее повышает знания и интерес школьников к истории, чем обычный текст. "
    "Встроены модули опроса и сравнительного эксперимента — результаты считаются только по реально собранным данным.",
    "<b>Hypothesis:</b> an interactive digital platform raises students' knowledge of and interest in history more effectively than plain text. "
    "Survey and comparative-experiment modules are built in — results are computed only from real collected data."))
st.page_link("pages/10_ArcheoResearch.py", label=tr("Зерттеу бөліміне өту →", "Перейти к исследованию →", "Go to research →"))
st.page_link("pages/11_Creative_Industry.py", label=tr("Креативті индустрия →", "Креативная индустрия →", "Creative industry →"))
st.page_link("pages/12_Authors.py", label=tr("Жоба авторлары →", "Авторы проекта →", "Project authors →"))
