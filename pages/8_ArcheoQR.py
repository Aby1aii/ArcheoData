# -*- coding: utf-8 -*-
"""ArcheoQR — барлық нысандардың QR-кодтары, цифрлық паспорттар (PDF), жаппай жүктеу (ZIP)."""
import io
import zipfile

import streamlit as st

import database as db
import media
import ui
from i18n import lang, tr

ui.setup_page("qr", "ArcheoQR", "📱")
L = lang()
ui.header("ArcheoQR", tr("Әр тарихи нысанның цифрлық паспорты және QR-коды", "Цифровой паспорт и QR-код каждого объекта",
                         "A digital passport and QR code for every site"), "📱")

st.markdown(tr(
    "QR-кодты телефон камерасымен сканерлегенде нысанның **цифрлық паспорты** ашылады: тарихы, фотосуреттері, 3D моделі және аудиогиді. "
    "Кодтарды басып шығарып, мектеп музейіне, стендтерге немесе туристік буклеттерге орналастыруға болады.",
    "При сканировании QR-кода открывается **цифровой паспорт** объекта: история, фото, 3D-модель и аудиогид. Коды можно распечатать для стендов и буклетов.",
    "Scanning a QR code opens the site's **digital passport**: history, photos, 3D model and audio guide. Print codes for displays and booklets."))
url0 = ui.base_url()
st.caption(tr(f"Сайт мекенжайы (APP_BASE_URL): {url0}", f"Адрес сайта (APP_BASE_URL): {url0}", f"Site address (APP_BASE_URL): {url0}"))
if "localhost" in url0 or "127.0.0.1" in url0:
    st.warning(tr("Телефоннан сканерлеу үшін .env файлындағы APP_BASE_URL мәнін компьютердің желілік IP-іне (мысалы, http://192.168.1.10:8501) немесе жария доменге ауыстырыңыз, кейін қосымшаны қайта іске қосыңыз.",
                  "Для сканирования с телефона замените APP_BASE_URL в .env на IP компьютера в сети или домен и перезапустите приложение.",
                  "For phone scanning, set APP_BASE_URL in .env to your LAN IP or public domain and restart the app."))

sites = db.get_sites()
periods = ui.period_names()
c1, c2 = st.columns(2)
zbuf = io.BytesIO()
with zipfile.ZipFile(zbuf, "w", zipfile.ZIP_DEFLATED) as z:
    for s in sites:
        z.writestr(f"qr/{s['id']:02d}_{s['slug']}.png", media.qr_png(ui.site_url(s["id"])))
c1.download_button(tr("⬇️ Барлық QR-кодтар (ZIP)", "⬇️ Все QR-коды (ZIP)", "⬇️ All QR codes (ZIP)"), zbuf.getvalue(), "archeoqr_codes.zip",
                   "application/zip", key="qr_zip", type="primary")
if c2.button(tr("📄 Барлық паспорттарды дайындау (ZIP, PDF)", "📄 Подготовить все паспорта (ZIP, PDF)", "📄 Prepare all passports (ZIP, PDF)"), key="qr_pdf_all"):
    pbuf = io.BytesIO()
    with st.spinner("PDF…"), zipfile.ZipFile(pbuf, "w", zipfile.ZIP_DEFLATED) as z:
        for s in sites:
            per = ", ".join(periods.get(p, p) for p in s["periods"].split(","))
            z.writestr(f"passport_{s['slug']}_{L}.pdf", media.passport_pdf(s, L, ui.site_url(s["id"]), db.region_name(s["region"], L),
                                                                         db.type_name(s["type"], L), per, media.main_image(s, db.get_photos(s["id"]))))
    st.session_state["all_pdf"] = pbuf.getvalue()
if st.session_state.get("all_pdf"):
    c2.download_button(tr("⬇️ Паспорттар (ZIP)", "⬇️ Паспорта (ZIP)", "⬇️ Passports (ZIP)"), st.session_state["all_pdf"],
                       f"archeodata_passports_{L}.zip", "application/zip", key="qr_pdf_dl")

ui.divider()
cols_n = 4
for i in range(0, len(sites), cols_n):
    cols = st.columns(cols_n)
    for col, s in zip(cols, sites[i:i + cols_n]):
        with col:
            with st.container(border=True):
                png = media.qr_png(ui.site_url(s["id"]), box=6)
                st.image(png)
                st.markdown(f"**{db.loc(s, 'name', L)}**  \n<small>{db.region_name(s['region'], L)}</small>", unsafe_allow_html=True)
                b1, b2 = st.columns(2)
                b1.download_button("PNG", png, f"qr_{s['slug']}.png", "image/png", key=f"qrp_{s['id']}")
                if b2.button(tr("Паспорт", "Паспорт", "Passport"), key=f"qro_{s['id']}"):
                    ui.open_site(s["id"])
