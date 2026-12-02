# -*- coding: utf-8 -*-
"""ArcheoTime — уақыт машинасы: тарихи кезеңдер шкаласы, кезең нысандары, артефактілері, оқиғалары, Before/After слайдері."""
import plotly.graph_objects as go
import streamlit as st

import database as db
import media
import ui
from i18n import lang, tr

ui.setup_page("time", "ArcheoTime", "⏳")
L = lang()
ui.header("ArcheoTime", tr("Уақыт машинасы: кезеңді таңдап, өткенге саяхат жасаңыз", "Машина времени: выберите эпоху и отправляйтесь в прошлое",
                           "Time machine: pick an era and travel to the past"), "⏳")

periods = db.get_periods()
keys = [p["key"] for p in periods]
pname = {p["key"]: db.loc(p, "name", L) for p in periods}
sel = st.select_slider(tr("⏳ Кезеңді таңдаңыз", "⏳ Выберите период", "⏳ Choose an era"), options=keys,
                       format_func=lambda k: pname[k], key="time_sel")
P = db.get_period(sel)

# Оқиғалар шкаласы (барлық кезеңдер, таңдалғаны ерекшеленеді)
events = db.get_events()
colors = {k: c for k, c in zip(keys, ["#8c7b5a", "#b07a3a", "#d4a017", "#7a8c5a", "#3aa0a8", "#a8703f", "#c44f3a"])}


def fmt_year(y: int, approx: int) -> str:
    pre = "~" if approx else ""
    if y < 0:
        return pre + tr(f"б.з.д. {-y}", f"{-y} до н.э.", f"{-y} BC")
    return pre + str(y)


fig = go.Figure()
fig.add_trace(go.Scatter(x=list(range(len(events))), y=[0] * len(events), mode="lines", line=dict(color="#d4af5a", width=2),
                         hoverinfo="skip", showlegend=False))
fig.add_trace(go.Scatter(
    x=list(range(len(events))), y=[0] * len(events), mode="markers+text",
    marker=dict(size=[22 if e["period"] == sel else 12 for e in events], color=[colors.get(e["period"], "#999") for e in events],
                line=dict(color="#f0d58c", width=[3 if e["period"] == sel else 0 for e in events])),
    text=[fmt_year(e["year"], e["approx"]) for e in events], textposition=["top center" if i % 2 else "bottom center" for i in range(len(events))],
    customdata=[[db.loc(e, "text", L), pname.get(e["period"], "")] for e in events],
    hovertemplate="<b>%{text}</b><br>%{customdata[0]}<br><i>%{customdata[1]}</i><extra></extra>", showlegend=False))
fig.update_layout(height=190, margin=dict(l=10, r=10, t=20, b=20), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                  xaxis=dict(visible=False), yaxis=dict(visible=False, range=[-1, 1]), font=dict(color="#d4af5a"))
st.plotly_chart(fig, key="time_fig")
st.caption(tr("Шкала оқиғалардың ретін көрсетеді (масштабсыз). «~» — шамамен алынған дата.",
              "Шкала показывает порядок событий (без масштаба). «~» — приблизительная дата.",
              "The scale shows the order of events (not to scale). '~' marks approximate dates."))

ui.glass(f"<h2 style='margin:0'>{pname[sel]}</h2><div style='color:var(--gold2)'>{db.loc(P, 'years', L)}</div><br>"
         f"{db.loc(P, 'desc', L)}<br><br><b>{tr('Мәдениеті', 'Культура', 'Culture')}:</b> {db.loc(P, 'culture', L)}")

c1, c2 = st.columns([1.3, 1])
with c1:
    st.markdown(f"#### 🏛️ {tr('Кезеңнің тарихи нысандары', 'Исторические объекты периода', 'Sites of this era')}")
    ps = db.get_sites(period=sel)
    if not ps:
        st.write(tr("Базада бұл кезеңге жататын нысан әзірге жоқ.", "В базе пока нет объектов этого периода.", "No sites for this era yet."))
    for s in ps:
        a, b = st.columns([1, 2.4])
        a.image(str(media.main_image(s, db.get_photos(s["id"]))))
        b.markdown(f"**{db.loc(s, 'name', L)}**  \n{db.region_name(s['region'], L)} · {s['dating']}")
        if b.button(tr("Ашу →", "Открыть →", "Open →"), key=f"t_open_{s['id']}"):
            ui.open_site(s["id"])
with c2:
    st.markdown(f"#### 🏺 {tr('Артефактілер', 'Артефакты', 'Artifacts')}")
    arts = db.get_artifacts(period=sel)
    if not arts:
        st.write(tr("Бұл кезеңнің 3D жәдігері әзірге жоқ.", "Пока нет 3D-артефактов периода.", "No 3D artifacts for this era yet."))
    for a in arts:
        st.markdown(f"- **{db.loc(a, 'name', L)}** — {db.loc(a, 'material', L)}")
    if arts:
        st.page_link("pages/3_ArcheoMuseum.py", label=tr("3D музейде қарау →", "Смотреть в 3D-музее →", "View in 3D museum →"))
    st.markdown(f"#### 📅 {tr('Оқиғалар', 'События', 'Events')}")
    for e in db.get_events(sel):
        st.markdown(f"- **{fmt_year(e['year'], e['approx'])}** — {db.loc(e, 'text', L)}")

ui.divider()
st.markdown(f"#### ↔️ Before / After: {tr('қазіргі көрінісі және болжамды реконструкция', 'современный вид и предполагаемая реконструкция', 'today vs hypothetical reconstruction')}")
kind = st.radio(tr("Нысан түрі", "Тип", "Type"), ["mausoleum", "city", "palace"], horizontal=True,
                format_func=lambda k: {"mausoleum": tr("Кесене", "Мавзолей", "Mausoleum"), "city": tr("Қалашық", "Городище", "Ancient town"),
                                       "palace": tr("Тас сарай кешені (Ақыртас типі)", "Каменный комплекс (тип Акыртаса)", "Stone complex (Akyrtas type)")}[k],
                key="ba_kind")
ui.embed(media.before_after_html(kind, L), height=390)
st.caption(tr("Слайдерді жылжытып салыстырыңыз. Суреттер — оқу мақсатындағы схемалар; нақты ғылыми реконструкция емес.",
              "Двигайте ползунок. Изображения — учебные схемы, а не научная реконструкция.",
              "Move the slider. Images are educational schematics, not scientific reconstructions."))
