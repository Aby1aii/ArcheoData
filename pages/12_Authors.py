# -*- coding: utf-8 -*-
"""Жоба авторлары."""
import streamlit as st

import database as db
import ui
from i18n import tr

ui.setup_page("authors", tr("Жоба авторлары", "Авторы проекта", "Authors"), "👥")
ui.header(tr("Жоба авторлары", "Авторы проекта", "Project authors"),
          tr("«Дарын» республикалық ғылыми жобалар байқауы · «Креативті индустрия» секциясы",
             "Республиканский конкурс научных проектов «Дарын» · секция «Креативная индустрия»",
             "Daryn National Science Project Competition · Creative Industry section"), "👥")

school = db.get_setting("school", "Ақтөбе облыстық мамандандырылған лицей-интернаты")
supervisor = db.get_setting("supervisor", "")

cols = st.columns(2)
for col, name, initials in zip(cols, ["Сарабек Берік", "Жалғасбай Мади"], ["СБ", "ЖМ"]):
    col.markdown(f"""<div class='ad-card' style='text-align:center;padding:26px 16px'>
      <div style='width:110px;height:110px;margin:0 auto 12px;border-radius:50%;display:flex;align-items:center;justify-content:center;
        background:radial-gradient(circle,#1d4a3d,#0b1f19);border:3px solid var(--gold);font-family:Cormorant Garamond,serif;font-size:2.4rem;color:var(--gold2)'>{initials}</div>
      <h4 style='font-size:1.6rem'>{name}</h4>
      <p>{tr('Жоба авторы', 'Автор проекта', 'Project author')}<br>{school}</p></div>""", unsafe_allow_html=True)

st.write("")
ui.glass(f"<b>{tr('Ғылыми жетекші', 'Научный руководитель', 'Supervisor')}:</b> " +
         (supervisor or f"<span style='color:var(--muted)'>{tr('әкімші панеліндегі «Параметрлер» бөлімінде көрсетіледі', 'указывается в админ-панели («Параметры»)', 'set in the admin panel (Settings)')}</span>") +
         f"<br><b>{tr('Оқу орны', 'Учебное заведение', 'School')}:</b> {school}<br><b>{tr('Жоба', 'Проект', 'Project')}:</b> "
         + tr("«ArcheoData: Қазақстанның тарихи-археологиялық мұраларын цифрландыру және интерактивті картасын әзірлеу»",
              "«ArcheoData: оцифровка историко-археологического наследия Казахстана и разработка интерактивной карты»",
              "“ArcheoData: digitising Kazakhstan's historical and archaeological heritage and developing an interactive map”"))

ui.divider()
st.markdown(f"### 🛠️ {tr('Авторлық шығармашылық жұмыс', 'Авторская творческая работа', 'Authors’ creative work')}")
st.markdown(tr(
    "- 15 тарихи нысан бойынша үш тілде дереккөзі көрсетілген мәліметтер базасы\n"
    "- Қазақ ою-өрнегіне негізделген авторлық дизайн-жүйе (қараңғы/жарық режим)\n"
    "- ArcheoMap, ArcheoMuseum, ArcheoTime, ArcheoAI, ArcheoQuest, ArcheoScan, ArcheoQR, ArcheoTour, ArcheoResearch модульдері\n"
    "- Жәдігерлер мен ескерткіштердің процедуралық 3D реконструкциялары\n"
    "- 5 танымдық ойын, жетістіктер мен медальдар жүйесі\n"
    "- Тиімділікті өлшейтін сауалнама және салыстырмалы эксперимент модулі",
    "- База данных по 15 объектам на 3 языках с источниками\n- Авторская дизайн-система на основе казахского орнамента\n"
    "- 9 модулей платформы\n- Процедурные 3D-реконструкции\n- 5 игр, достижения и медали\n- Модуль опроса и эксперимента",
    "- A sourced trilingual database of 15 sites\n- An original design system based on Kazakh ornament\n- 9 platform modules\n"
    "- Procedural 3D reconstructions\n- 5 games with achievements and medals\n- Survey and experiment module"))
st.markdown(f"### 🙏 {tr('Алғыс', 'Благодарности', 'Acknowledgements')}")
st.write(tr("Ашық дереккөздер үшін: Ә.Х. Марғұлан атындағы Археология институты (archaeology.kz), ЮНЕСКО Бүкіләлемдік мұра орталығы, "
            "ғылыми мақалалар авторлары. Карта: © OpenStreetMap contributors, Esri World Imagery.",
            "За открытые источники: Институт археологии им. А.Х. Маргулана, Центр всемирного наследия ЮНЕСКО, авторы статей. Карта: © OpenStreetMap, Esri.",
            "For open sources: Margulan Institute of Archaeology, UNESCO World Heritage Centre, article authors. Map: © OpenStreetMap, Esri."))
