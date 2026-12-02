# -*- coding: utf-8 -*-
"""
ArcheoScan — жәдігер фотосуретін ЖИ арқылы талдау.
Көру моделі қосылмаса — ЖАЛҒАН ТАЛДАУ ЖАСАЛМАЙДЫ: тек демо-режим екені белгіленеді.
"""
import io
import json

import numpy as np
import streamlit as st
from PIL import Image

import ai_assistant as ai
import database as db
import ui
from i18n import lang, tr

ui.setup_page("scan", "ArcheoScan", "🔍")
L = lang()
ui.header("ArcheoScan", tr("Тарихи жәдігердің фотосуретін жүктеп, ЖИ болжамын алыңыз", "Загрузите фото артефакта и получите предположение ИИ",
                           "Upload a photo of an artifact and get an AI hypothesis"), "🔍")

st.warning(tr("⚠️ Нәтиже — сараптамалық қорытынды емес, тек жасанды интеллекттің болжамы. Нақты анықтама үшін музей мамандарына немесе археологтарға жүгініңіз.",
              "⚠️ Результат — не экспертное заключение, а лишь предположение ИИ. Для точной атрибуции обратитесь к музейным специалистам.",
              "⚠️ The result is not an expert conclusion, only an AI hypothesis. Consult museum specialists for proper identification."))

cfg = ai.config()
vision_on = ai.api_available() and ui.internet_ok(cfg["base"].split("/")[2])
if vision_on:
    st.markdown(f"<span class='ad-badge ad-ok'>● {tr('Тану моделі қосулы', 'Модель распознавания подключена', 'Recognition model connected')}: {cfg['vision']}</span>",
                unsafe_allow_html=True)
else:
    st.markdown("<span class='ad-badge'>● " + tr("ДЕМО-РЕЖИМ: тану моделі қосылмаған (GROQ_API_KEY жоқ немесе интернет жоқ). Сурет талданбайды.",
                                                "ДЕМО-РЕЖИМ: модель распознавания не подключена. Изображение не анализируется.",
                                                "DEMO MODE: no recognition model connected. The image is not analysed.") + "</span>",
                unsafe_allow_html=True)
st.write("")

src = st.radio(tr("Сурет көзі", "Источник", "Source"), ["file", "camera"], horizontal=True,
               format_func=lambda k: tr("📁 Файл жүктеу", "📁 Загрузить файл", "📁 Upload file") if k == "file" else tr("📷 Камера", "📷 Камера", "📷 Camera"),
               key="scan_src")
up = st.file_uploader(tr("Жәдігер суреті (JPG, PNG, WEBP)", "Фото артефакта (JPG, PNG, WEBP)", "Artifact photo (JPG, PNG, WEBP)"),
                      type=["jpg", "jpeg", "png", "webp"], key="scan_up") if src == "file" else st.camera_input(tr("Суретке түсіру", "Сделать фото", "Take a photo"), key="scan_cam")

if up is not None:
    raw = up.getvalue()
    try:
        img = Image.open(io.BytesIO(raw)).convert("RGB")
    except Exception:
        st.error(tr("Файлды сурет ретінде ашу мүмкін болмады.", "Не удалось открыть файл как изображение.", "Could not open the file as an image."))
        st.stop()
    if max(img.size) > 1280:  # API-ге жіберу үшін кішірейту
        img.thumbnail((1280, 1280))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=88)
    jpeg = buf.getvalue()
    c1, c2 = st.columns([1, 1.3])
    c1.image(img, caption=f"{img.width}×{img.height}px")
    with c2:
        if vision_on:
            if st.button(tr("🧠 ЖИ арқылы талдау", "🧠 Анализ ИИ", "🧠 Analyse with AI"), type="primary", key="scan_go"):
                with st.spinner(tr("Талдау жүріп жатыр…", "Идёт анализ…", "Analysing…")):
                    st.session_state["scan_res"] = ai.analyze_image(jpeg, "image/jpeg", L)
            res = st.session_state.get("scan_res")
            if res is not None:
                if res.mode == "api" and res.text:
                    d = json.loads(res.text)
                    labels = {"name": tr("Ықтимал атауы", "Возможное название", "Probable name"),
                              "period": tr("Болжамды тарихи кезеңі", "Предполагаемый период", "Probable period"),
                              "material": tr("Материалы", "Материал", "Material"),
                              "purpose": tr("Қолданылу мақсаты", "Назначение", "Purpose"),
                              "similar": tr("Ұқсас музейлік жәдігерлер", "Похожие музейные предметы", "Similar museum artifacts"),
                              "confidence": tr("Сенімділік деңгейі", "Уверенность", "Confidence"),
                              "notes": tr("Шектеулер / ескертпе", "Ограничения", "Limitations")}
                    html = "".join(f"<b>{labels[k]}:</b> {d.get(k, '—') if not isinstance(d.get(k), list) else ', '.join(map(str, d.get(k)))}<br>"
                                   for k in labels)
                    ui.glass("<span class='ad-badge'>" + tr("ЖИ БОЛЖАМЫ", "ПРЕДПОЛОЖЕНИЕ ИИ", "AI HYPOTHESIS") + "</span><br><br>" + html)
                else:
                    st.error(tr("Талдау орындалмады: ", "Анализ не выполнен: ", "Analysis failed: ") + (res.error or "—"))
        else:
            ui.glass(tr(
                "<b>Демо-режим.</b> Тану моделі қосылмағандықтан, жүйе суреттің мазмұнын <u>талдамайды</u> және ойдан нәтиже шығармайды.<br><br>"
                "Толық режимді қосу: <code>.env</code> файлына <code>GROQ_API_KEY</code> жазыңыз (көру моделі: <code>GROQ_VISION_MODEL</code>).",
                "<b>Демо-режим.</b> Модель не подключена, поэтому система <u>не анализирует</u> содержимое фото и не выдумывает результат.<br><br>"
                "Чтобы включить: укажите <code>GROQ_API_KEY</code> в <code>.env</code> (модель зрения: <code>GROQ_VISION_MODEL</code>).",
                "<b>Demo mode.</b> With no model connected, the system does <u>not</u> analyse the image and does not invent results.<br><br>"
                "To enable: set <code>GROQ_API_KEY</code> in <code>.env</code> (vision model: <code>GROQ_VISION_MODEL</code>)."))
            arr = np.asarray(img.resize((64, 64))).reshape(-1, 3)
            mean = arr.mean(axis=0).astype(int)
            st.caption(tr("Суреттің техникалық параметрлері (тану емес):", "Технические параметры изображения (не распознавание):",
                          "Technical image parameters (not recognition):") +
                       f" {img.width}×{img.height}px · RGB≈({mean[0]}, {mean[1]}, {mean[2]})")

    ui.divider()
    st.markdown(f"#### 🏛️ {tr('Музей коллекциясынан салыстыру', 'Сравнение с коллекцией музея', 'Compare with the museum collection')}")
    st.caption(tr("Жәдігер түрін өзіңіз таңдаңыз — ArcheoMuseum-дағы сол санаттағы экспонаттар көрсетіледі (бұл автоматты тану емес).",
                  "Выберите тип сами — покажем экспонаты ArcheoMuseum этой категории (это не автоматическое распознавание).",
                  "Choose the type yourself — we'll show ArcheoMuseum exhibits of that category (not automatic recognition)."))
    cats = {"ceramics": tr("Қыш ыдыс", "Керамика", "Pottery"), "gold": tr("Алтын әшекей", "Золотое украшение", "Gold ornament"),
            "coins": tr("Монета", "Монета", "Coin"), "petroglyphs": tr("Тастағы сурет", "Изображение на камне", "Rock image"),
            "household": tr("Тұрмыстық бұйым / құрал", "Бытовой предмет / орудие", "Household item / tool"),
            "stone": tr("Тас мүсін", "Каменное изваяние", "Stone statue")}
    cat = st.selectbox(tr("Жәдігер түрі", "Тип предмета", "Object type"), list(cats), format_func=lambda k: cats[k], key="scan_cat")
    periods = ui.period_names()
    for a in db.get_artifacts(category=cat):
        st.markdown(f"- **{db.loc(a, 'name', L)}** — {periods.get(a['period'])}, {db.loc(a, 'material', L)}. {db.loc(a, 'desc', L)}")
    st.page_link("pages/3_ArcheoMuseum.py", label=tr("3D музейде қарау →", "Смотреть в 3D-музее →", "View in 3D museum →"))
else:
    st.info(tr("Талдауды бастау үшін сурет жүктеңіз.", "Загрузите изображение, чтобы начать.", "Upload an image to begin."))
