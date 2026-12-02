# -*- coding: utf-8 -*-
"""Тарихи нысанның жеке парақшасы = ArcheoQR цифрлық паспорты (QR осы бетке апарады: /Site?id=N)."""
from pathlib import Path

import streamlit as st

import database as db
import media
import ui
from i18n import SPEECH_LANG, lang, tr

ui.setup_page("site", tr("Нысан парақшасы", "Страница объекта", "Site page"), "🏛️")
L = lang()
user = st.session_state["user"]
sites = db.get_sites()
ids = [s["id"] for s in sites]

qid = st.query_params.get("id")
if qid and str(qid).isdigit() and int(qid) in ids and not st.session_state.get("_qid_used") == qid:
    st.session_state["site_id"] = int(qid)
    st.session_state["_qid_used"] = qid
current = st.session_state.get("site_id", ids[0] if ids else None)
if current not in ids:
    current = ids[0] if ids else None
if current is None:
    st.error(tr("Деректер базасында нысан жоқ.", "В базе нет объектов.", "No sites in the database."))
    st.stop()

current = st.selectbox(tr("Нысанды таңдаңыз", "Выберите объект", "Choose a site"), ids, index=ids.index(current),
                       format_func=lambda i: db.loc(next(s for s in sites if s["id"] == i), "name", L), key="site_sel")
st.session_state["site_id"] = current
site = db.get_site(current)
photos = db.get_photos(site["id"])
periods = ui.period_names()
per_text = ", ".join(periods.get(p, p) for p in (site["periods"] or "").split(",") if p)

st.markdown(f"<div class='ad-title'>{db.loc(site, 'name', L)}</div>"
            f"<div class='ad-sub'>📍 {db.region_name(site['region'], L)} · {site['district'] or ''}</div>", unsafe_allow_html=True)
ui.divider()

left, right = st.columns([1.35, 1])
with left:
    imgs = [media.BASE_DIR / p["path"] for p in photos if (media.BASE_DIR / p["path"]).exists()]
    main = media.main_image(site, photos)
    gallery = [main] + [p for p in imgs if p != main]
    pick = st.session_state.get(f"g_{current}", 0) % len(gallery)
    st.image(str(gallery[pick]))
    if media.is_illustration(gallery[pick]):
        st.caption(tr("⚠️ Стильдендірілген иллюстрация, фото емес. Нақты фотосуреттерді әкімші панелі арқылы жүктеуге болады.",
                      "⚠️ Стилизованная иллюстрация, не фото. Реальные фото загружаются через админ-панель.",
                      "⚠️ Stylised illustration, not a photo. Real photos can be uploaded via the admin panel."))
    else:
        cap = next((p["caption"] for p in photos if media.BASE_DIR / p["path"] == gallery[pick]), "")
        if cap:
            st.caption(cap)
    if len(gallery) > 1:
        g1, g2, g3 = st.columns([1, 2, 1])
        if g1.button("◀", key="gprev"):
            st.session_state[f"g_{current}"] = pick - 1
            st.rerun()
        g2.caption(f"📷 {pick + 1} / {len(gallery)}")
        if g3.button("▶", key="gnext"):
            st.session_state[f"g_{current}"] = pick + 1
            st.rerun()
with right:
    ui.glass(
        f"<b>{tr('Облыс', 'Область', 'Region')}:</b> {db.region_name(site['region'], L)}<br>"
        f"<b>{tr('Орналасуы', 'Расположение', 'Location')}:</b> {site['district'] or '—'}<br>"
        f"<b>{tr('Нысан түрі', 'Тип объекта', 'Site type')}:</b> {db.type_name(site['type'], L)}<br>"
        f"<b>{tr('Тарихи кезеңі', 'Исторический период', 'Period')}:</b> {per_text}<br>"
        f"<b>{tr('Даталау', 'Датировка', 'Dating')}:</b> {site['dating'] or '—'}<br>"
        f"<span style='color:var(--muted);font-size:.85rem'>🛡️ {tr('Нақты координаттар қорғау мақсатында жарияланбайды; картада жуық нүкте көрсетілген.', 'Точные координаты не публикуются в целях охраны.', 'Exact coordinates are withheld for protection.')}</span>")
    st.write("")
    is_fav = site["id"] in db.get_favorites(user)
    if st.button(("★ " if is_fav else "☆ ") + tr("Таңдаулы", "Избранное", "Favourite"), key="site_fav"):
        db.toggle_favorite(user, site["id"])
        st.rerun()
    st.page_link("pages/1_ArcheoMap.py", label=tr("🗺️ Картаға оралу", "🗺️ Вернуться к карте", "🗺️ Back to map"))

tabs = st.tabs([tr("📜 Сипаттама", "📜 Описание", "📜 Description"), tr("🎧 Аудиогид", "🎧 Аудиогид", "🎧 Audio guide"),
                tr("🎬 Бейнематериал", "🎬 Видео", "🎬 Video"), "🧊 3D", tr("📱 QR · Паспорт", "📱 QR · Паспорт", "📱 QR · Passport"),
                tr("📚 Дереккөздер", "📚 Источники", "📚 Sources")])

with tabs[0]:
    st.markdown(f"#### {tr('Тарихи сипаттамасы', 'Историческое описание', 'Historical description')}")
    st.write(db.loc(site, "desc", L))
    st.markdown(f"#### {tr('Мәдени маңызы', 'Культурное значение', 'Cultural significance')}")
    st.write(db.loc(site, "significance", L))
    same = [s for s in sites if s["id"] != site["id"] and set(s["periods"].split(",")) & set(site["periods"].split(","))]
    if same:
        st.markdown(f"#### {tr('Осы кезеңнің басқа нысандары', 'Другие объекты этого периода', 'Other sites of this period')}")
        cols = st.columns(min(4, len(same)))
        for col, s in zip(cols, same[:4]):
            if col.button(db.loc(s, "name", L), key=f"rel_{s['id']}"):
                ui.open_site(s["id"])

with tabs[1]:
    if site.get("audio_path") and (media.BASE_DIR / site["audio_path"]).exists():
        st.markdown(tr("**Жазылған аудиогид:**", "**Записанный аудиогид:**", "**Recorded audio guide:**"))
        st.audio(str(media.BASE_DIR / site["audio_path"]))
    st.markdown(tr("**Синтезделген аудиогид** (браузердің сөйлеу синтезі):", "**Синтезированный аудиогид** (синтез речи браузера):",
                   "**Synthesised audio guide** (browser speech synthesis):"))
    text = f"{db.loc(site, 'name', L)}. {db.loc(site, 'desc', L)} {db.loc(site, 'significance', L)}"
    ui.embed(media.speech_html(text, SPEECH_LANG[L], L), height=70)
    st.caption(tr("Кейбір браузерлерде қазақ дауысы болмауы мүмкін — онда қолжетімді дауыс қолданылады. MP3 аудиогидті әкімші панелі арқылы жүктеуге болады.",
                  "В некоторых браузерах нет казахского голоса — используется доступный. MP3 можно загрузить через админ-панель.",
                  "Some browsers lack a Kazakh voice — an available voice is used. MP3 guides can be uploaded in the admin panel."))

with tabs[2]:
    if site.get("video_url"):
        try:
            st.video(site["video_url"])
        except Exception:
            st.warning(tr("Бейнені жүктеу мүмкін болмады. Сілтеме: ", "Не удалось загрузить видео. Ссылка: ", "Could not load video. Link: ") + site["video_url"])
        st.caption(tr("Бейне сыртқы ресурстан жүктеледі — интернет қажет.", "Видео загружается из внешнего ресурса — нужен интернет.",
                      "Video loads from an external source — internet required."))
    else:
        st.info(tr("Бұл нысанға әлі бейнематериал тіркелмеген. Әкімші панелінде YouTube немесе басқа бейне сілтемесін қосуға болады "
                   "(тек авторлық құқығы сақталған, сенімді дереккөздерден).",
                   "Видео для объекта пока не добавлено. Ссылку можно указать в админ-панели (только из надёжных источников).",
                   "No video yet. A link can be added in the admin panel (reliable, properly licensed sources only)."))

with tabs[3]:
    mp = site.get("model_path")
    if mp and (media.BASE_DIR / mp).exists():
        ui.embed(media.model_viewer_html((media.BASE_DIR / mp).read_bytes(), Path(mp).name, L), height=450)
    else:
        st.markdown(ui.reconstruction_badge(), unsafe_allow_html=True)
        ui.embed(media.three_html(media.TYPE_TO_KIND.get(site["type"], "mausoleum"), L), height=430)
        st.caption(tr("Нысанның нақты 3D сканері жоқ — схемалық демонстрациялық модель көрсетілген. GLB/GLTF модельді әкімші панелі арқылы жүктеңіз.",
                      "Нет 3D-скана — показана схематическая демо-модель. GLB/GLTF можно загрузить в админ-панели.",
                      "No 3D scan available — a schematic demo model is shown. Upload GLB/GLTF in the admin panel."))

with tabs[4]:
    url = ui.site_url(site["id"])
    q1, q2 = st.columns([1, 2])
    png = media.qr_png(url)
    q1.image(png, caption="ArcheoQR")
    q1.download_button(tr("⬇️ QR (PNG)", "⬇️ QR (PNG)", "⬇️ QR (PNG)"), png, f"archeoqr_{site['slug']}.png", "image/png", key="qrdl")
    with q2:
        st.markdown(tr("**Цифрлық паспорт.** QR-кодты телефонмен сканерлегенде осы бет ашылады: тарих, фото, 3D модель, аудиогид.",
                       "**Цифровой паспорт.** При сканировании QR открывается эта страница: история, фото, 3D, аудиогид.",
                       "**Digital passport.** Scanning the QR opens this page: history, photos, 3D model, audio guide."))
        st.code(url, language=None)
        if "localhost" in url:
            st.warning(tr("QR қазір localhost-қа апарады. Телефоннан ашу үшін .env файлында APP_BASE_URL мәнін компьютердің желілік IP мекенжайына "
                          "(мысалы, http://192.168.1.10:8501) немесе жария доменге өзгертіңіз.",
                          "QR ведёт на localhost. Для телефона укажите в .env APP_BASE_URL = IP компьютера в сети или домен.",
                          "The QR points to localhost. For phones, set APP_BASE_URL in .env to your LAN IP or public domain."))
        pdf = media.passport_pdf(site, L, url, db.region_name(site["region"], L), db.type_name(site["type"], L), per_text,
                                 media.main_image(site, photos))
        st.download_button(tr("📄 Цифрлық паспорт (PDF) — сақтау/басып шығару", "📄 Цифровой паспорт (PDF) — сохранить/печать",
                              "📄 Digital passport (PDF) — save/print"), pdf, f"passport_{site['slug']}_{L}.pdf", "application/pdf",
                           key="pdfdl", type="primary")
        st.caption(tr("PDF файлын ашып, Ctrl+P арқылы басып шығарыңыз.", "Откройте PDF и распечатайте через Ctrl+P.",
                      "Open the PDF and print with Ctrl+P."))

with tabs[5]:
    for line in (site["sources"] or "").splitlines():
        if line.strip():
            st.markdown(f"- {line.strip()}")
    st.caption(tr("Мәтіндер көрсетілген дереккөздер негізінде жобаның авторлары дайындаған қысқаша мазмұн.",
                  "Тексты — краткое изложение авторов проекта на основе указанных источников.",
                  "Texts are the project authors' summaries based on the listed sources."))
