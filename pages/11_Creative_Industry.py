# -*- coding: utf-8 -*-
"""Креативті индустрия: жобаның креативті экономикамен байланысы, бизнес-модель, даму перспективасы."""
import pandas as pd
import plotly.express as px
import streamlit as st

import ui
from i18n import lang, tr

ui.setup_page("creative", tr("Креативті индустрия", "Креативная индустрия", "Creative industry"), "🎨")
L = lang()
ui.header(tr("Креативті индустрия", "Креативная индустрия", "Creative industry"),
          tr("ArcheoData — мәдени мұра, технология және шығармашылықтың тоғысы", "ArcheoData — на стыке наследия, технологий и творчества",
             "ArcheoData — where heritage, technology and creativity meet"), "🎨")

DIRS = [
    ("🎨", tr("Цифрлық өнер", "Цифровое искусство", "Digital art"), tr("Ою-өрнекке негізделген авторлық интерфейс, иллюстрациялар, Hero-баннер.", "Авторский интерфейс на основе орнамента, иллюстрации.", "Ornament-based UI, illustrations, hero banner.")),
    ("🧊", tr("3D дизайн", "3D-дизайн", "3D design"), tr("Жәдігерлер мен кесенелердің Three.js реконструкциялары, GLB жүктеу.", "Three.js-реконструкции, загрузка GLB.", "Three.js reconstructions, GLB upload.")),
    ("🎮", "Game Development", tr("5 танымдық ойын: деңгейлер, медальдар, рейтинг.", "5 игр: уровни, медали, рейтинг.", "5 games: levels, medals, leaderboard.")),
    ("🏛️", tr("Виртуалды музей", "Виртуальный музей", "Virtual museum"), tr("360° айналатын экспонаттар, тақырыптық залдар.", "Экспонаты 360°, тематические залы.", "360° exhibits, themed halls.")),
    ("🧭", tr("Цифрлық туризм", "Цифровой туризм", "Digital tourism"), tr("Виртуалды маршруттар, QR-паспорттар, аудиогид.", "Маршруты, QR-паспорта, аудиогид.", "Virtual routes, QR passports, audio guide.")),
    ("🎬", tr("Мультимедиа", "Мультимедиа", "Multimedia"), tr("Аудио, бейне, интерактивті карта мен шкала.", "Аудио, видео, интерактивная карта.", "Audio, video, interactive map and timeline.")),
    ("✨", tr("Анимация", "Анимация", "Animation"), tr("Параллакс, 3D айналым, hover-эффектілер.", "Параллакс, 3D-вращение, hover.", "Parallax, 3D rotation, hover effects.")),
    ("📚", tr("Мәдени контент өндірісі", "Производство культурного контента", "Cultural content production"), tr("Дереккөзі көрсетілген үш тілді контент.", "Трёхъязычный контент с источниками.", "Sourced trilingual content.")),
    ("💼", tr("Шығармашылық кәсіпкерлік", "Творческое предпринимательство", "Creative entrepreneurship"), tr("Музейлер мен туризмге арналған SaaS-қызмет моделі.", "SaaS-модель для музеев и туризма.", "SaaS model for museums and tourism.")),
]
for i in range(0, 9, 3):
    cols = st.columns(3)
    for col, (ic, name, desc) in zip(cols, DIRS[i:i + 3]):
        col.markdown(f"<div class='ad-feature' style='margin-bottom:12px'><div class='i'>{ic}</div><b>{name}</b><br>"
                     f"<span style='color:var(--muted)'>{desc}</span></div>", unsafe_allow_html=True)

ui.divider()
st.markdown(f"### 🤝 {tr('Кімге ұсынылады', 'Для кого', 'Who it is for')}")
aud = [
    ("🏛️", tr("Музейлер", "Музеи", "Museums"), tr("Коллекцияның цифрлық залы, QR-жапсырмалар, 3D экспонаттар.", "Цифровой зал, QR-этикетки, 3D.", "Digital hall, QR labels, 3D exhibits.")),
    ("🏫", tr("Мектептер", "Школы", "Schools"), tr("Тарих сабағына интерактивті құрал, викторина және эксперимент модулі.", "Инструмент для уроков, викторина, эксперимент.", "Lesson tool, quizzes, experiment module.")),
    ("✈️", tr("Туристік ұйымдар", "Турорганизации", "Tourism organisations"), tr("Маршруттар, аудиогид, көптілді паспорттар.", "Маршруты, аудиогид, паспорта.", "Routes, audio guide, multilingual passports.")),
    ("🎭", tr("Мәдениет мекемелері", "Учреждения культуры", "Cultural institutions"), tr("Мұраны насихаттау, ескерткіштер тізілімін жүргізу.", "Популяризация, ведение реестра.", "Promotion, heritage registers.")),
]
cols = st.columns(4)
for col, (ic, n, d) in zip(cols, aud):
    col.markdown(f"<div class='ad-feature'><div class='i'>{ic}</div><b>{n}</b><br><span style='color:var(--muted)'>{d}</span></div>", unsafe_allow_html=True)

ui.divider()
st.markdown(f"### 💡 {tr('Бизнес-модель (жоба ұсынысы)', 'Бизнес-модель (предложение)', 'Business model (proposal)')}")
st.caption(tr("Төмендегі кесте — жоспарлы модель, нақты қаржылық көрсеткіштер емес.", "Ниже — планируемая модель, не фактические финансовые данные.",
              "Below is a planned model, not actual financial data."))
bm = pd.DataFrame([
    {tr("Блок", "Блок", "Block"): tr("Құндылық ұсынысы", "Ценностное предложение", "Value proposition"),
     tr("Мазмұны", "Содержание", "Content"): tr("Мұраны бір платформада көрсету: карта + 3D + ЖИ + ойын + QR; дереккөзге сүйенген контент.", "Наследие в одной платформе; контент с источниками.", "Heritage in one platform; sourced content.")},
    {tr("Блок", "Блок", "Block"): tr("Тұтынушылар", "Клиенты", "Customers"),
     tr("Мазмұны", "Содержание", "Content"): tr("Музейлер, мектептер, туроператорлар, әкімдіктердің мәдениет басқармалары.", "Музеи, школы, туроператоры, управления культуры.", "Museums, schools, tour operators, culture departments.")},
    {tr("Блок", "Блок", "Block"): tr("Табыс көздері", "Источники дохода", "Revenue streams"),
     tr("Мазмұны", "Содержание", "Content"): tr("Freemium (оқушыларға тегін) · мекемелерге жылдық лицензия (SaaS) · 3D сканерлеу және контент жасау қызметі · гранттар мен демеушілер.", "Freemium · лицензия SaaS · 3D-сканирование и контент · гранты.", "Freemium · SaaS licence · 3D scanning & content services · grants.")},
    {tr("Блок", "Блок", "Block"): tr("Арналар", "Каналы", "Channels"),
     tr("Мазмұны", "Содержание", "Content"): tr("Веб-сайт, QR-стендтер, мектеп жобалары, туристік көрмелер, әлеуметтік желілер.", "Сайт, QR-стенды, школы, выставки, соцсети.", "Website, QR stands, schools, fairs, social media.")},
    {tr("Блок", "Блок", "Block"): tr("Негізгі ресурстар", "Ключевые ресурсы", "Key resources"),
     tr("Мазмұны", "Содержание", "Content"): tr("Ашық бастапқы код, деректер базасы, археологтар мен тарихшылармен серіктестік.", "Открытый код, БД, партнёрство с учёными.", "Open code, database, partnerships with scholars.")},
    {tr("Блок", "Блок", "Block"): tr("Шығындар", "Затраты", "Costs"),
     tr("Мазмұны", "Содержание", "Content"): tr("Хостинг, ЖИ API, 3D сканерлеу жабдығы, контентті сараптау.", "Хостинг, API ИИ, 3D-оборудование, экспертиза.", "Hosting, AI API, 3D equipment, expert review.")},
])
st.dataframe(bm, hide_index=True)

st.markdown(f"### 🚀 {tr('Даму перспективалары (жол картасы)', 'Перспективы развития (дорожная карта)', 'Development roadmap')}")
road = pd.DataFrame([
    dict(Task=tr("MVP: 15 нысан, 9 модуль", "MVP: 15 объектов, 9 модулей", "MVP: 15 sites, 9 modules"), Start="2026-09-01", Finish="2026-12-31", Phase="1"),
    dict(Task=tr("Мектептерде апробация, эксперимент", "Апробация в школах, эксперимент", "School pilots, experiment"), Start="2027-01-01", Finish="2027-05-31", Phase="1"),
    dict(Task=tr("Музейлермен серіктестік, нақты 3D сканерлер", "Партнёрство с музеями, реальные 3D-сканы", "Museum partnerships, real 3D scans"), Start="2027-03-01", Finish="2027-12-31", Phase="2"),
    dict(Task=tr("Мобильді қосымша, AR режимі", "Мобильное приложение, AR", "Mobile app, AR mode"), Start="2027-09-01", Finish="2028-06-30", Phase="2"),
    dict(Task=tr("100+ нысан, барлық облыстар", "100+ объектов, все области", "100+ sites, all regions"), Start="2028-01-01", Finish="2028-12-31", Phase="3"),
])
fig = px.timeline(road, x_start="Start", x_end="Finish", y="Task", color="Phase", color_discrete_sequence=["#d4af5a", "#3aa0a8", "#a8763a"])
fig.update_yaxes(autorange="reversed", title="")
fig.update_layout(height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", legend_title=tr("Кезең", "Этап", "Phase"))
st.plotly_chart(fig, key="road")
st.caption(tr("Жол картасы — жоспар.", "Дорожная карта — план.", "The roadmap is a plan."))

st.markdown(f"### 🧭 SWOT")
c1, c2 = st.columns(2)
c1.markdown(tr("**Күшті жақтары:** 3 тіл, офлайн режим, дереккөздер, модульдік архитектура.  \n**Мүмкіндіктер:** цифрлық туризм, мектеп бағдарламасы, музейлерді цифрландыру.",
               "**Сильные:** 3 языка, офлайн, источники, модульность.  \n**Возможности:** цифровой туризм, школы, оцифровка музеев.",
               "**Strengths:** 3 languages, offline mode, sources, modular design.  \n**Opportunities:** digital tourism, schools, museum digitisation."))
c2.markdown(tr("**Әлсіз жақтары:** нақты 3D сканерлер мен фотолар әзірге аз, ЖИ API интернетті қажет етеді.  \n**Қауіптер:** ақпараттың дәлдігін тұрақты тексеру қажеттігі, авторлық құқық.",
               "**Слабые:** мало реальных 3D-сканов и фото, API требует интернета.  \n**Угрозы:** проверка точности, авторское право.",
               "**Weaknesses:** few real 3D scans/photos, AI API needs internet.  \n**Threats:** need for continuous fact-checking, copyright."))
