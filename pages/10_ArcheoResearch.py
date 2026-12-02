# -*- coding: utf-8 -*-
"""
ArcheoResearch — ғылыми зерттеу бөлімі.
Маңызды: барлық диаграммалар мен қорытынды сандар ТЕК базаға нақты енгізілген деректерден есептеледі.
Ойдан шығарылған статистика жоқ. Деректер жеткіліксіз болса, соны ашық айтады.
"""
import math
import random
import time

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import database as db
import ui
from data.seed_data import EXPERIMENT_TEST, EXPERIMENT_TEXT_KK
from i18n import lang, tr

ui.setup_page("research", "ArcheoResearch", "🔬")
L = lang()
ss = st.session_state
ui.header("ArcheoResearch", tr("Ғылыми жобаның зерттеу бөлімі", "Исследовательский раздел научного проекта", "Research section of the project"), "🔬")

tabs = st.tabs([tr("📘 Зерттеу паспорты", "📘 Паспорт исследования", "📘 Research outline"), tr("📝 Сауалнама", "📝 Опрос", "📝 Survey"),
                tr("🧪 Эксперимент", "🧪 Эксперимент", "🧪 Experiment"), tr("📊 Диаграммалар", "📊 Диаграммы", "📊 Charts"),
                tr("✅ Қорытынды", "✅ Выводы", "✅ Conclusion"), tr("📚 Әдебиеттер", "📚 Литература", "📚 References")])

# ---------------------------------------------------------------------------
with tabs[0]:
    blocks = [
        (tr("Зерттеудің өзектілігі", "Актуальность", "Relevance"), tr(
            "Қазақстан аумағында тас дәуірінен бастап Қазақ хандығына дейінгі мыңдаған тарихи-мәдени ескерткіш бар (мысалы, тек Ақтөбе облысында "
            "872 ескерткіш мемлекет қорғауына алынған — 24KZ). Алайда олар туралы ақпарат шашыраңқы, көбіне ғылыми басылымдарда ғана "
            "қолжетімді, ал жастар ақпаратты негізінен цифрлық құрылғылар арқылы қабылдайды. Мәдени мұраны цифрландыру оны сақтауға, "
            "насихаттауға және цифрлық туризмді дамытуға мүмкіндік береді.",
            "На территории Казахстана тысячи памятников от каменного века до Казахского ханства (только в Актюбинской области под охраной 872 памятника — 24KZ). "
            "Сведения о них разрознены, а молодёжь получает информацию в основном через цифровые устройства.",
            "Kazakhstan has thousands of heritage monuments (Aktobe Region alone protects 872 — 24KZ). Information is scattered, "
            "while young people mostly learn through digital devices.")),
        (tr("Мақсаты", "Цель", "Goal"), tr(
            "Қазақстанның тарихи-археологиялық мұраларын цифрландыратын, интерактивті карта, 3D музей, ЖИ экскурсовод және танымдық ойындарды "
            "біріктіретін веб-платформа әзірлеу және оның оқушылардың білімі мен қызығушылығына әсерін тексеру.",
            "Разработать веб-платформу, объединяющую карту, 3D-музей, ИИ-гида и игры, и проверить её влияние на знания и интерес школьников.",
            "Build a web platform combining a map, 3D museum, AI guide and games, and test its effect on students' knowledge and interest.")),
        (tr("Міндеттері", "Задачи", "Objectives"), tr(
            "1) Нысандар туралы сенімді дереккөздерді жинап, жүйелеу;<br>2) SQLite деректер базасын жобалау;<br>3) интерактивті карта мен уақыт шкаласын жасау;<br>"
            "4) 3D музей және ойын модульдерін әзірлеу;<br>5) ЖИ экскурсоводты дереккөзге сүйенетіндей етіп қосу;<br>6) сауалнама мен салыстырмалы эксперимент өткізіп, нәтижелерді талдау.",
            "1) Собрать надёжные источники; 2) спроектировать БД; 3) карта и шкала времени; 4) 3D-музей и игры; 5) ИИ-гид с источниками; 6) опрос и эксперимент.",
            "1) Collect reliable sources; 2) design the DB; 3) map & timeline; 4) 3D museum & games; 5) source-grounded AI guide; 6) survey & experiment.")),
        (tr("Зерттеу болжамы", "Гипотеза", "Hypothesis"), tr(
            "Егер тарихи материал интерактивті цифрлық платформа (карта, 3D, ойын, ЖИ) арқылы ұсынылса, оқушылардың тест нәтижелері мен тарихқа "
            "қызығушылығы дәл сол мазмұнды қарапайым мәтін түрінде оқыған оқушылармен салыстырғанда жоғары болады.",
            "Если материал подаётся через интерактивную платформу, результаты теста и интерес будут выше, чем при чтении того же содержания в виде текста.",
            "If content is delivered through an interactive platform, test scores and interest will be higher than when reading the same content as plain text.")),
        (tr("Зерттеу әдістері", "Методы", "Methods"), tr(
            "Дереккөздерді талдау және салыстыру; картографиялау; 3D модельдеу; бағдарламалау (Python, Streamlit, SQLite); сауалнама; "
            "педагогикалық эксперимент (мәтін тобы мен платформа тобы, бірдей тест); сипаттамалық статистика (орташа мән, стандартты ауытқу, Коэн d, Уэлч t).",
            "Анализ источников; картографирование; 3D-моделирование; программирование; опрос; педагогический эксперимент; описательная статистика.",
            "Source analysis; mapping; 3D modelling; programming; survey; pedagogical experiment; descriptive statistics.")),
        (tr("Ғылыми жаңалығы", "Научная новизна", "Novelty"), tr(
            "Қазақстанның әр өңіріндегі 15 ескерткіш (оның ішінде Ақтөбе облысының 4 нысаны) туралы дереккөзі көрсетілген мәліметтер бір платформада "
            "карта, уақыт машинасы, 3D реконструкция, QR-паспорт, ойындар және дереккөзге сүйенетін ЖИ экскурсоводпен алғаш рет біріктірілді; "
            "қорғалатын орындардың координаттарын жуықтау қағидасы енгізілді; тиімділікті өлшейтін кірістірілген эксперимент модулі жасалды.",
            "Впервые в одной платформе объединены сведения с источниками о 15 памятниках (включая 4 актюбинских), карта, машина времени, 3D, QR, игры и ИИ-гид; "
            "введено огрубление координат; встроен модуль эксперимента.",
            "For the first time, sourced data on 15 monuments (incl. 4 in Aktobe) is combined with a map, time machine, 3D, QR passports, games and an AI guide; "
            "coordinate generalisation and a built-in experiment module are introduced.")),
        (tr("Практикалық маңызы", "Практическая значимость", "Practical value"), tr(
            "Платформаны тарих сабақтарында, мектеп музейлерінде, өлкетану үйірмелерінде, туристік ұйымдарда және мәдениет мекемелерінде "
            "қолдануға болады; әкімші панелі арқылы жаңа нысандар мен деректерді оңай қосуға болады.",
            "Платформу можно использовать на уроках, в школьных музеях, кружках краеведения, турорганизациях и учреждениях культуры.",
            "Usable in history lessons, school museums, local-history clubs, tourism organisations and cultural institutions.")),
    ]
    for title, body in blocks:
        st.markdown(f"#### {title}")
        ui.glass(body)
        st.write("")

# ---------------------------------------------------------------------------
SECTIONS = ["ArcheoMap", "ArcheoMuseum", "ArcheoTime", "ArcheoAI", "ArcheoQuest", "ArcheoScan", "ArcheoQR", "ArcheoTour"]
with tabs[1]:
    st.markdown(tr("Сауалнама анонимді. Жауаптар тек зерттеу мақсатында базада сақталады.", "Опрос анонимный. Ответы хранятся только для исследования.",
                   "The survey is anonymous. Answers are stored only for research."))
    with st.form("survey", clear_on_submit=True):
        c1, c2 = st.columns(2)
        age = c1.number_input(tr("Жасыңыз", "Возраст", "Age"), 7, 80, 15)
        grade = c2.text_input(tr("Сынып / топ", "Класс / группа", "Grade / group"), max_chars=20)
        ib = st.slider(tr("Платформаны қолданғанға ДЕЙІН тарихқа қызығушылығыңыз (1–5)", "Интерес к истории ДО платформы (1–5)",
                          "Interest in history BEFORE the platform (1–5)"), 1, 5, 3)
        ia = st.slider(tr("Платформаны қолданғаннан КЕЙІН (1–5)", "ПОСЛЕ платформы (1–5)", "AFTER the platform (1–5)"), 1, 5, 3)
        used = st.radio(tr("Платформаны қолдандыңыз ба?", "Пользовались платформой?", "Did you use the platform?"),
                        [tr("Иә", "Да", "Yes"), tr("Жоқ", "Нет", "No")], horizontal=True)
        fav = st.selectbox(tr("Ең ұнаған бөлім", "Самый понравившийся раздел", "Favourite section"), SECTIONS)
        use = st.slider(tr("Оқуға пайдалылығы (1–5)", "Польза для учёбы (1–5)", "Usefulness for learning (1–5)"), 1, 5, 4)
        com = st.text_area(tr("Пікіріңіз (міндетті емес)", "Комментарий (необязательно)", "Comment (optional)"), max_chars=500)
        if st.form_submit_button(tr("📨 Жіберу", "📨 Отправить", "📨 Submit"), type="primary"):
            db.add_survey(age=int(age), grade=grade, interest_before=ib, interest_after=ia, used_platform=used,
                          favorite_section=fav, usefulness=use, comment=com)
            st.success(tr("Рахмет! Жауабыңыз сақталды.", "Спасибо! Ответ сохранён.", "Thank you! Your answer was saved."))
    st.caption(tr(f"Барлық жауап саны: {len(db.get_survey())}", f"Всего ответов: {len(db.get_survey())}", f"Total responses: {len(db.get_survey())}"))

# ---------------------------------------------------------------------------
with tabs[2]:
    st.markdown(tr(
        "**Салыстырмалы эксперимент.** Қатысушы екі топтың біріне бөлінеді: **А — мәтін тобы** (қысқа мәтінді оқиды), **Б — платформа тобы** "
        "(ArcheoData бөлімдерін зерттейді). Кейін екі топ та бірдей 8 сұрақтық тест тапсырады. Нәтиже базаға сақталады.",
        "**Сравнительный эксперимент.** Группа **А — текст** (читает короткий текст), группа **Б — платформа** (изучает разделы ArcheoData). Затем одинаковый тест из 8 вопросов.",
        "**Comparative experiment.** Group **A — text** (reads a short text), group **B — platform** (explores ArcheoData). Both then take the same 8-question test."))
    E = ss.setdefault("exp", {"step": 0})
    if E["step"] == 0:
        with st.form("exp_start"):
            c1, c2 = st.columns(2)
            code = c1.text_input(tr("Қатысушы коды (аты-жөнсіз, мысалы: 9А-07)", "Код участника (без ФИО, напр. 9А-07)", "Participant code (no full name, e.g. 9A-07)"), max_chars=20)
            grade = c2.text_input(tr("Сынып", "Класс", "Grade"), max_chars=10)
            grp = st.radio(tr("Топ", "Группа", "Group"), ["random", "text", "platform"], horizontal=True,
                           format_func=lambda k: {"random": tr("🎲 Кездейсоқ бөлу (ұсынылады)", "🎲 Случайно (рекомендуется)", "🎲 Random (recommended)"),
                                                  "text": tr("А — мәтін", "А — текст", "A — text"), "platform": tr("Б — платформа", "Б — платформа", "B — platform")}[k])
            if st.form_submit_button(tr("▶️ Бастау", "▶️ Начать", "▶️ Start"), type="primary"):
                if not code.strip():
                    st.error(tr("Қатысушы кодын енгізіңіз.", "Введите код участника.", "Enter a participant code."))
                else:
                    E.update(step=1, code=code.strip(), grade=grade, grp=random.choice(["text", "platform"]) if grp == "random" else grp, t0=time.time())
                    st.rerun()
    elif E["step"] == 1:
        st.info(tr(f"Сіздің тобыңыз: **{'А — мәтін' if E['grp'] == 'text' else 'Б — платформа'}**",
                   f"Ваша группа: **{'А — текст' if E['grp'] == 'text' else 'Б — платформа'}**",
                   f"Your group: **{'A — text' if E['grp'] == 'text' else 'B — platform'}**"))
        if E["grp"] == "text":
            ui.glass(EXPERIMENT_TEXT_KK)
            st.caption(tr("Мәтінді мұқият оқыңыз (шамамен 5 минут).", "Внимательно прочитайте текст (≈5 минут; текст на казахском).",
                          "Read the text carefully (≈5 minutes; text in Kazakh)."))
        else:
            st.markdown(tr("Шамамен 10 минут ішінде келесі бөлімдерді зерттеңіз, содан кейін осы бетке оралып, тестті бастаңыз:",
                           "Изучите разделы ≈10 минут, затем вернитесь и начните тест:", "Explore these sections for ≈10 minutes, then return and start the test:"))
            for p, n in [("pages/1_ArcheoMap.py", "🗺️ ArcheoMap"), ("pages/4_ArcheoTime.py", "⏳ ArcheoTime"),
                         ("pages/3_ArcheoMuseum.py", "🏛️ ArcheoMuseum"), ("pages/6_ArcheoQuest.py", "🎮 ArcheoQuest")]:
                st.page_link(p, label=n)
        if st.button(tr("📝 Тестке өту", "📝 Перейти к тесту", "📝 Go to the test"), type="primary", key="exp_to_test"):
            E["step"], E["t1"] = 2, time.time()
            st.rerun()
    elif E["step"] == 2:
        with st.form("exp_test"):
            answers = []
            for n, q in enumerate(EXPERIMENT_TEST):
                text, opts = q[L] if L in q else q["kk"]
                answers.append(st.radio(f"{n + 1}. {text}", list(range(len(opts))), format_func=lambda j, o=opts: o[j], index=None, key=f"exp_q{n}"))
            if st.form_submit_button(tr("✅ Аяқтау", "✅ Завершить", "✅ Finish"), type="primary"):
                if any(a is None for a in answers):
                    st.error(tr("Барлық сұраққа жауап беріңіз.", "Ответьте на все вопросы.", "Answer all questions."))
                else:
                    score = sum(1 for a, q in zip(answers, EXPERIMENT_TEST) if a == q["a"])
                    db.add_experiment(E["code"], E["grade"], E["grp"], score, len(EXPERIMENT_TEST), int(time.time() - E["t0"]))
                    E.update(step=3, score=score)
                    st.rerun()
    else:
        st.success(tr(f"Рахмет! Нәтиже: {E['score']} / {len(EXPERIMENT_TEST)}. Деректер сақталды.",
                      f"Спасибо! Результат: {E['score']} / {len(EXPERIMENT_TEST)}. Данные сохранены.",
                      f"Thank you! Score: {E['score']} / {len(EXPERIMENT_TEST)}. Data saved."))
        if st.button(tr("🔁 Келесі қатысушы", "🔁 Следующий участник", "🔁 Next participant"), key="exp_next"):
            ss["exp"] = {"step": 0}
            st.rerun()

# ---------------------------------------------------------------------------
survey = pd.DataFrame(db.get_survey())
exp = pd.DataFrame(db.get_experiment())


def group_stats(df: pd.DataFrame) -> dict:
    out = {}
    if df.empty:
        return out
    df = df.assign(pct=df["score"] / df["total"] * 100)
    for g, sub in df.groupby("grp"):
        out[g] = {"n": len(sub), "mean": sub["pct"].mean(), "sd": sub["pct"].std(ddof=1) if len(sub) > 1 else float("nan"),
                  "dur": sub["duration_sec"].mean() / 60}
    if {"text", "platform"} <= set(out) and out["text"]["n"] > 1 and out["platform"]["n"] > 1:
        a, b = out["platform"], out["text"]
        sp = math.sqrt(((a["n"] - 1) * a["sd"] ** 2 + (b["n"] - 1) * b["sd"] ** 2) / (a["n"] + b["n"] - 2))
        out["d"] = (a["mean"] - b["mean"]) / sp if sp else float("nan")
        se = math.sqrt(a["sd"] ** 2 / a["n"] + b["sd"] ** 2 / b["n"])
        out["t"] = (a["mean"] - b["mean"]) / se if se else float("nan")
    return out


with tabs[3]:
    if survey.empty and exp.empty:
        st.info(tr("Диаграммалар үшін әлі деректер жоқ. Сауалнама мен эксперимент өткізіңіз немесе нақты нәтижелерді әкімші панелі арқылы импорттаңыз.",
                   "Пока нет данных. Проведите опрос и эксперимент или импортируйте реальные результаты через админ-панель.",
                   "No data yet. Run the survey and experiment or import real results via the admin panel."))
    if not exp.empty:
        st.markdown(f"#### 🧪 {tr('Эксперимент: топтардың орташа нәтижесі', 'Эксперимент: средний результат групп', 'Experiment: group means')}")
        gs = group_stats(exp)
        names = {"text": tr("А — мәтін", "А — текст", "A — text"), "platform": tr("Б — платформа", "Б — платформа", "B — platform")}
        keys = [k for k in ("text", "platform") if k in gs]
        fig = go.Figure(go.Bar(x=[names[k] for k in keys], y=[gs[k]["mean"] for k in keys],
                               error_y=dict(type="data", array=[0 if math.isnan(gs[k]["sd"]) else gs[k]["sd"] for k in keys]),
                               text=[f"{gs[k]['mean']:.1f}% (n={gs[k]['n']})" for k in keys], textposition="outside",
                               marker_color=["#a8763a", "#3aa0a8"][:len(keys)]))
        fig.update_layout(yaxis=dict(range=[0, 110], title="%"), height=380, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, key="exp_bar")
        e2 = exp.assign(pct=exp["score"] / exp["total"] * 100, grp=exp["grp"].map(names))
        st.plotly_chart(px.box(e2, x="grp", y="pct", points="all", labels={"grp": "", "pct": "%"}, color="grp",
                               color_discrete_sequence=["#a8763a", "#3aa0a8"]).update_layout(height=360, showlegend=False,
                                                                                             paper_bgcolor="rgba(0,0,0,0)"), key="exp_box")
    if not survey.empty:
        st.markdown(f"#### 📝 {tr('Сауалнама', 'Опрос', 'Survey')} (n={len(survey)})")
        c1, c2 = st.columns(2)
        f1 = go.Figure(go.Bar(x=[tr("Дейін", "До", "Before"), tr("Кейін", "После", "After")],
                              y=[survey["interest_before"].mean(), survey["interest_after"].mean()], marker_color=["#8c7b5a", "#d4af5a"],
                              text=[f"{survey['interest_before'].mean():.2f}", f"{survey['interest_after'].mean():.2f}"], textposition="outside"))
        f1.update_layout(title=tr("Тарихқа қызығушылық (орташа, 1–5)", "Интерес к истории (среднее, 1–5)", "Interest in history (mean, 1–5)"),
                         yaxis=dict(range=[0, 5.5]), height=340, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        c1.plotly_chart(f1, key="sv1")
        cnt = survey["favorite_section"].value_counts()
        f2 = go.Figure(go.Bar(x=cnt.values, y=cnt.index, orientation="h", marker_color="#3aa0a8"))
        f2.update_layout(title=tr("Ең ұнаған бөлім", "Любимый раздел", "Favourite section"), height=340, paper_bgcolor="rgba(0,0,0,0)",
                         plot_bgcolor="rgba(0,0,0,0)")
        c2.plotly_chart(f2, key="sv2")
        f3 = px.histogram(survey, x="usefulness", nbins=5, color_discrete_sequence=["#d4af5a"],
                          labels={"usefulness": tr("Пайдалылық бағасы (1–5)", "Оценка пользы (1–5)", "Usefulness (1–5)")})
        f3.update_layout(height=300, paper_bgcolor="rgba(0,0,0,0)", bargap=.2)
        st.plotly_chart(f3, key="sv3")

# ---------------------------------------------------------------------------
with tabs[4]:
    st.caption(tr("Бұл қорытынды базадағы нақты деректерден автоматты түрде құрылады.", "Вывод формируется автоматически из реальных данных базы.",
                  "This conclusion is generated automatically from the real data in the database."))
    gs = group_stats(exp)
    MIN_N = 10
    if not gs or not ({"text", "platform"} <= set(gs)):
        st.warning(tr("Эксперимент деректері жоқ немесе екі топтың біреуі ғана бар — болжамды тексеруге әлі ерте.",
                      "Нет данных эксперимента или есть только одна группа — проверять гипотезу рано.",
                      "No experiment data or only one group — too early to test the hypothesis."))
    else:
        a, b = gs["platform"], gs["text"]
        diff = a["mean"] - b["mean"]
        st.markdown(tr(f"- Платформа тобы: орташа **{a['mean']:.1f}%** (n={a['n']})\n- Мәтін тобы: орташа **{b['mean']:.1f}%** (n={b['n']})\n- Айырмашылық: **{diff:+.1f}** пайыздық пункт",
                       f"- Платформа: **{a['mean']:.1f}%** (n={a['n']})\n- Текст: **{b['mean']:.1f}%** (n={b['n']})\n- Разница: **{diff:+.1f}** п.п.",
                       f"- Platform: **{a['mean']:.1f}%** (n={a['n']})\n- Text: **{b['mean']:.1f}%** (n={b['n']})\n- Difference: **{diff:+.1f}** pp"))
        if "d" in gs and not math.isnan(gs["d"]):
            st.markdown(f"- Cohen d = **{gs['d']:.2f}**, Welch t = **{gs['t']:.2f}**")
        if min(a["n"], b["n"]) < MIN_N:
            st.warning(tr(f"Әр топта кемінде {MIN_N} қатысушы болмайынша, нәтиже алдын ала сипатта ғана болады.",
                          f"Пока в каждой группе меньше {MIN_N} участников, результат предварительный.",
                          f"With fewer than {MIN_N} participants per group, results are preliminary."))
        elif diff > 0 and gs.get("t", 0) >= 2:
            st.success(tr("Деректер болжамды қолдайды: платформа тобының нәтижесі жоғары және айырмашылық айтарлықтай (|t| ≥ 2).",
                          "Данные поддерживают гипотезу: результат платформенной группы выше, различие заметное (|t| ≥ 2).",
                          "The data support the hypothesis: the platform group scored higher with a notable difference (|t| ≥ 2)."))
        elif diff > 0:
            st.info(tr("Платформа тобының нәтижесі жоғары, бірақ айырмашылық статистикалық тұрғыдан әлсіз (|t| < 2) — көбірек дерек қажет.",
                       "Платформа выше, но различие слабое (|t| < 2) — нужно больше данных.",
                       "Platform is higher but the difference is weak (|t| < 2) — more data needed."))
        else:
            st.info(tr("Деректер болжамды қолдамайды: платформа тобының нәтижесі жоғары емес. Бұл да маңызды ғылыми нәтиже.",
                       "Данные не поддерживают гипотезу. Это тоже важный научный результат.",
                       "The data do not support the hypothesis. That is also a valid scientific result."))
    if not survey.empty:
        d = survey["interest_after"].mean() - survey["interest_before"].mean()
        st.markdown(tr(f"- Сауалнама (n={len(survey)}): қызығушылықтың орташа өзгерісі **{d:+.2f}** балл (1–5 шкала, өзін-өзі бағалау).",
                       f"- Опрос (n={len(survey)}): среднее изменение интереса **{d:+.2f}** балла (самооценка).",
                       f"- Survey (n={len(survey)}): mean change in interest **{d:+.2f}** points (self-report)."))

# ---------------------------------------------------------------------------
with tabs[5]:
    refs = sorted({line.strip() for s in db.get_sites() for line in (s["sources"] or "").splitlines() if line.strip()})
    refs += ["24KZ. Ақтөбе облысында 4 тарихи ескерткіш қалпына келтіріліп жатыр — https://24.kz/kz/zha-aly-tar/m-denie/662959-a-t-be-oblysynda-4-tarikhi-eskertkish-alpyna-keltirilip-zhatyr"]
    for n, r in enumerate(refs, 1):
        st.markdown(f"{n}. {r}")
