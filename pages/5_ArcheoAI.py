# -*- coding: utf-8 -*-
"""ArcheoAI — жасанды интеллект экскурсоводы (Groq API немесе жергілікті демо-режим)."""
import pandas as pd
import streamlit as st

import ai_assistant as ai
import database as db
import ui
from i18n import lang, tr

ui.setup_page("ai", "ArcheoAI", "🤖")
L = lang()
ui.header("ArcheoAI", tr("Виртуалды тарихи экскурсовод — Қазақстан тарихы мен археологиясы туралы сұраңыз",
                         "Виртуальный исторический экскурсовод — спрашивайте об истории и археологии Казахстана",
                         "Virtual history guide — ask about Kazakhstan's history and archaeology"), "🤖")

cfg = ai.config()
if ai.api_available():
    online = ui.internet_ok(cfg["base"].split("/")[2])
    if online:
        st.markdown(f"<span class='ad-badge ad-ok'>● API: {cfg['model']}</span>", unsafe_allow_html=True)
    else:
        st.markdown("<span class='ad-badge'>● " + tr("API кілті бар, бірақ сервер интернетке шыға алмайды — демо-режим қолданылады",
                                                    "Ключ API есть, но нет интернета — используется демо-режим",
                                                    "API key set, but no internet — demo mode is used") + "</span>", unsafe_allow_html=True)
else:
    online = False
    st.markdown("<span class='ad-badge'>● " + tr("Демо-режим: .env файлында GROQ_API_KEY көрсетілмеген. Жауаптар жергілікті базадан беріледі.",
                                                "Демо-режим: GROQ_API_KEY не задан в .env. Ответы — из локальной базы.",
                                                "Demo mode: GROQ_API_KEY not set in .env. Answers come from the local database.") + "</span>",
                unsafe_allow_html=True)

AGES = {"junior": tr("7–10 жас", "7–10 лет", "7–10 years"), "middle": tr("11–14 жас", "11–14 лет", "11–14 years"),
        "senior": tr("15–18 жас", "15–18 лет", "15–18 years")}
c1, c2 = st.columns([2, 1])
age = c1.radio(tr("👦 Түсіндіру деңгейі (жас ерекшелігі)", "👦 Уровень объяснения (возраст)", "👦 Explanation level (age)"), list(AGES),
               index=1, format_func=lambda k: AGES[k], horizontal=True, key="ai_age")
if c2.button(tr("🧹 Чатты тазалау", "🧹 Очистить чат", "🧹 Clear chat"), key="ai_clear"):
    st.session_state["chat"] = []
    st.rerun()

st.session_state.setdefault("chat", [])
tab_chat, tab_tour, tab_terms = st.tabs([tr("💬 Сұрақ-жауап", "💬 Вопрос-ответ", "💬 Q&A"),
                                         tr("🧭 Виртуалды экскурсия", "🧭 Виртуальная экскурсия", "🧭 Virtual tour"),
                                         tr("📖 Терминдер сөздігі", "📖 Словарь терминов", "📖 Glossary")])


def run_question(q: str) -> None:
    hist = [{"role": m["role"], "content": m["content"]} for m in st.session_state["chat"]]
    st.session_state["chat"].append({"role": "user", "content": q})
    with st.spinner(tr("ArcheoAI ойланып жатыр…", "ArcheoAI думает…", "ArcheoAI is thinking…")):
        res = ai.ask(q, L, age, hist) if online or not ai.api_available() else ai.demo_answer(q, L, age)
    st.session_state["chat"].append({"role": "assistant", "content": res.text, "sources": res.sources, "mode": res.mode, "error": res.error})


with tab_chat:
    quick = [tr("Ботай қонысы немен маңызды?", "Чем важен Ботай?", "Why is Botai important?"),
             tr("Қорған деген не?", "Что такое курган?", "What is a kurgan?"),
             tr("Ясауи кесенесі туралы айтып бер", "Расскажи о мавзолее Ясави", "Tell me about the Yasawi mausoleum"),
             tr("Ақтөбе облысының ескерткіштері", "Памятники Актюбинской области", "Monuments of Aktobe Region")]
    qc = st.columns(len(quick))
    for col, q in zip(qc, quick):
        if col.button(q, key=f"quick_{q}"):
            run_question(q)
    for m in st.session_state["chat"]:
        with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "🏺"):
            st.markdown(m["content"])
            if m["role"] == "assistant":
                if m.get("error"):
                    st.caption("⚠️ " + tr("API қатесі, демо-режимге ауыстырылды: ", "Ошибка API, включён демо-режим: ", "API error, switched to demo: ") + m["error"])
                if m.get("sources"):
                    with st.expander(tr("📚 Дереккөздер (ArcheoData базасынан)", "📚 Источники (из базы ArcheoData)", "📚 Sources (ArcheoData database)")):
                        for s in m["sources"]:
                            st.markdown(f"- {s}")
    q = st.chat_input(tr("Сұрағыңызды жазыңыз…", "Введите вопрос…", "Type your question…"))
    if q:
        run_question(q)
        st.rerun()
    st.caption(tr("ЖИ қателесуі мүмкін. Маңызды мәліметтерді көрсетілген дереккөздерден тексеріңіз.",
                  "ИИ может ошибаться. Проверяйте важное по источникам.", "AI can make mistakes. Verify important facts with the sources."))

with tab_tour:
    routes = db.get_routes()
    rid = st.selectbox(tr("Маршрут", "Маршрут", "Route"), [r["id"] for r in routes],
                       format_func=lambda i: db.loc(next(r for r in routes if r["id"] == i), "name", L), key="ai_route")
    route = next(r for r in routes if r["id"] == rid)
    if st.button(tr("🎙️ Экскурсияны бастау", "🎙️ Начать экскурсию", "🎙️ Start the tour"), type="primary", key="ai_tour_go"):
        sites = [db.get_site_by_slug(sl) for sl in route["sites"].split(",")]
        sites = [s for s in sites if s]
        with st.spinner("…"):
            st.session_state["ai_tour"] = ai.tour(route, sites, L, age, force_demo=ai.api_available() and not online)
    res = st.session_state.get("ai_tour")
    if res:
        if res.mode == "demo":
            st.caption("🔸 " + tr("Демо-режим: экскурсия деректер базасынан құрылды.", "Демо-режим: экскурсия собрана из базы данных.",
                                 "Demo mode: tour built from the database."))
        st.markdown(res.text)
        with st.expander(tr("📚 Дереккөздер", "📚 Источники", "📚 Sources")):
            for s in dict.fromkeys(res.sources):
                st.markdown(f"- {s}")
        st.page_link("pages/9_ArcheoTour.py", label=tr("Маршрутты картада және аудиогидпен өту →", "Пройти маршрут на карте с аудиогидом →",
                                                       "Follow the route on the map with audio →"))

with tab_terms:
    g = db.get_glossary()
    st.dataframe(pd.DataFrame([{tr("Термин", "Термин", "Term"): db.loc(x, "term", L), tr("Түсіндірме", "Определение", "Definition"): db.loc(x, "def", L)}
                               for x in g]), hide_index=True)
