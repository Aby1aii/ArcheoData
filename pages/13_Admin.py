# -*- coding: utf-8 -*-
"""
Әкімшілік панелі (қорғалған авторизация):
нысан қосу/өзгерту/жою, картаға маркер, сурет/3D/аудио жүктеу, викторина сұрақтары,
сауалнама мен эксперимент нәтижелері, статистиканы басқару, параметрлер, ZIP экспорт.
"""
import re
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

import database as db
import media
import security
import ui
from data.seed_data import REGIONS, SITE_TYPES
from i18n import lang, tr
from tools.make_zip import build_zip

ui.setup_page("admin", tr("Әкімшілік панелі", "Админ-панель", "Admin panel"), "🔐")
L = lang()
ss = st.session_state
ui.header(tr("Әкімшілік панелі", "Админ-панель", "Admin panel"), tr("Платформа мазмұнын басқару", "Управление содержимым", "Content management"), "🔐")

SESSION_MIN = 30
MAX_TRIES, LOCK_SEC = 5, 300

# ----------------------------------------------------------------------------- Авторизация
if not security.admin_configured():
    st.error(tr("Әкімші панелі өшірулі: .env файлында ADMIN_PASSWORD_HASH (ұсынылады) немесе ADMIN_PASSWORD көрсетілмеген.",
                "Админ-панель отключена: в .env не задан ADMIN_PASSWORD_HASH (рекомендуется) или ADMIN_PASSWORD.",
                "Admin panel disabled: set ADMIN_PASSWORD_HASH (recommended) or ADMIN_PASSWORD in .env."))
    st.code("python tools/hash_password.py   →   ADMIN_PASSWORD_HASH='pbkdf2_sha256$...'", language="bash")
    st.stop()

if ss.get("admin_ok") and time.time() - ss.get("admin_t", 0) > SESSION_MIN * 60:
    ss["admin_ok"] = False
    st.info(tr("Сессия уақыты бітті, қайта кіріңіз.", "Сессия истекла, войдите снова.", "Session expired, please log in again."))

if not ss.get("admin_ok"):
    locked = ss.get("admin_lock", 0) - time.time()
    if locked > 0:
        st.error(tr(f"Тым көп сәтсіз әрекет. {int(locked)} секундтан кейін қайталаңыз.", f"Слишком много попыток. Повторите через {int(locked)} с.",
                    f"Too many attempts. Try again in {int(locked)} s."))
        st.stop()
    with st.form("login"):
        u = st.text_input(tr("Логин", "Логин", "Username"))
        p = st.text_input(tr("Құпиясөз", "Пароль", "Password"), type="password")
        if st.form_submit_button(tr("Кіру", "Войти", "Log in"), type="primary"):
            if security.check_credentials(u, p):
                ss.update(admin_ok=True, admin_t=time.time(), admin_tries=0)
                st.rerun()
            else:
                ss["admin_tries"] = ss.get("admin_tries", 0) + 1
                time.sleep(1)
                if ss["admin_tries"] >= MAX_TRIES:
                    ss["admin_lock"] = time.time() + LOCK_SEC
                    ss["admin_tries"] = 0
                st.error(tr("Логин немесе құпиясөз қате.", "Неверный логин или пароль.", "Wrong username or password."))
    st.stop()

ss["admin_t"] = time.time()
top1, top2 = st.columns([4, 1])
top1.success(tr("✅ Сіз әкімші ретінде кірдіңіз.", "✅ Вы вошли как администратор.", "✅ Logged in as administrator."))
if top2.button(tr("Шығу", "Выйти", "Log out"), key="logout"):
    ss["admin_ok"] = False
    st.rerun()


_TR = dict(zip("абвгғдеёжзийкқлмнңоөпрстуұүфхһцчшщъыіьэюяә",
               ["a", "b", "v", "g", "g", "d", "e", "e", "zh", "z", "i", "i", "k", "q", "l", "m", "n", "n", "o", "o", "p", "r", "s", "t",
                "u", "u", "u", "f", "h", "h", "ts", "ch", "sh", "sh", "", "y", "i", "", "e", "yu", "ya", "a"]))


def slugify(s: str) -> str:
    s = "".join(_TR.get(ch, ch) for ch in s.lower())
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s or f"site_{int(time.time())}"


def save_upload(up, folder: Path, stem: str) -> str:
    folder.mkdir(parents=True, exist_ok=True)
    ext = Path(up.name).suffix.lower()
    path = folder / f"{stem}_{datetime.now():%Y%m%d%H%M%S}{ext}"
    path.write_bytes(up.getvalue())
    return str(path.relative_to(media.BASE_DIR))


tabs = st.tabs([tr("🏛️ Нысандар / маркерлер", "🏛️ Объекты / маркеры", "🏛️ Sites / markers"), tr("🖼️ Медиа", "🖼️ Медиа", "🖼️ Media"),
                tr("❓ Викторина", "❓ Викторина", "❓ Quiz"), tr("📝 Зерттеу нәтижелері", "📝 Результаты исследования", "📝 Research data"),
                tr("📊 Статистика", "📊 Статистика", "📊 Statistics"), tr("⚙️ Параметрлер", "⚙️ Параметры", "⚙️ Settings")])

periods = ui.period_names()
sites = db.get_sites()

# ----------------------------------------------------------------------------- 1. Нысандар
with tabs[0]:
    NEW = 0
    sid = st.selectbox(tr("Нысан", "Объект", "Site"), [NEW] + [s["id"] for s in sites],
                       format_func=lambda i: tr("➕ Жаңа нысан қосу", "➕ Добавить объект", "➕ Add new site") if i == NEW else db.loc(db.get_site(i), "name", L),
                       key="adm_site")
    S = db.get_site(sid) if sid else {}
    with st.form("site_form"):
        c1, c2, c3 = st.columns(3)
        name_kk = c1.text_input("Атауы (kk) *", S.get("name_kk", ""))
        name_ru = c2.text_input("Название (ru)", S.get("name_ru", ""))
        name_en = c3.text_input("Name (en)", S.get("name_en", ""))
        c1, c2, c3 = st.columns(3)
        stype = c1.selectbox(tr("Түрі", "Тип", "Type"), list(SITE_TYPES), index=list(SITE_TYPES).index(S["type"]) if S else 0,
                             format_func=lambda k: db.type_name(k, L))
        region = c2.selectbox(tr("Облыс", "Область", "Region"), list(REGIONS), index=list(REGIONS).index(S["region"]) if S else 0,
                              format_func=lambda k: db.region_name(k, L))
        district = c3.text_input(tr("Аудан / елді мекен", "Район / населённый пункт", "District / locality"), S.get("district", "") or "")
        c1, c2, c3, c4 = st.columns(4)
        lat = c1.number_input(tr("Ендік (маркер)", "Широта (маркер)", "Latitude (marker)"), 40.0, 56.0, float(S.get("lat") or 48.0), 0.1, format="%.1f")
        lon = c2.number_input(tr("Бойлық (маркер)", "Долгота (маркер)", "Longitude (marker)"), 46.0, 88.0, float(S.get("lon") or 67.0), 0.1, format="%.1f")
        per = c3.multiselect(tr("Кезеңдер *", "Периоды *", "Periods *"), list(periods), default=[p for p in (S.get("periods") or "").split(",") if p],
                             format_func=lambda k: periods[k])
        dating = c4.text_input(tr("Даталау", "Датировка", "Dating"), S.get("dating", "") or "")
        st.caption(tr("🛡️ Қорғау қағидасы: координаттар сақтау кезінде автоматты түрде 0.1°-қа (~10 км) дейін дөңгелектенеді.",
                      "🛡️ Правило охраны: координаты при сохранении округляются до 0.1° (~10 км).",
                      "🛡️ Protection rule: coordinates are rounded to 0.1° (~10 km) on save."))
        desc = {l_: st.text_area(f"{tr('Тарихи сипаттамасы', 'Описание', 'Description')} ({l_})", S.get(f"desc_{l_}", "") or "", height=110) for l_ in ("kk", "ru", "en")}
        sig = {l_: st.text_area(f"{tr('Мәдени маңызы', 'Культурное значение', 'Significance')} ({l_})", S.get(f"significance_{l_}", "") or "", height=80) for l_ in ("kk", "ru", "en")}
        sources = st.text_area(tr("Дереккөздер * (әр жол — бір дереккөз)", "Источники * (по одному в строке)", "Sources * (one per line)"), S.get("sources", "") or "")
        c1, c2 = st.columns([3, 1])
        video = c1.text_input(tr("Бейне сілтемесі (YouTube т.б.)", "Ссылка на видео", "Video URL"), S.get("video_url", "") or "")
        featured = c2.checkbox(tr("Басты бетте көрсету", "Показывать на главной", "Show on home"), bool(S.get("featured", 0)))
        if st.form_submit_button(tr("💾 Сақтау", "💾 Сохранить", "💾 Save"), type="primary"):
            if not name_kk.strip() or not per or not sources.strip():
                st.error(tr("Атауы (kk), кезең және дереккөздер міндетті — ойдан шығарылған ақпарат жарияланбауы үшін.",
                            "Название (kk), период и источники обязательны.", "Name (kk), period and sources are required."))
            elif video and not video.startswith(("http://", "https://")):
                st.error(tr("Бейне сілтемесі http(s):// деп басталуы керек.", "Ссылка должна начинаться с http(s)://", "Video URL must start with http(s)://"))
            else:
                data = dict(name_kk=name_kk.strip(), name_ru=name_ru.strip(), name_en=name_en.strip(), type=stype, region=region, district=district,
                            lat=round(lat, 1), lon=round(lon, 1), periods=",".join(per), dating=dating, featured=int(featured),
                            sources=sources.strip(), video_url=video.strip() or None,
                            **{f"desc_{k}": v for k, v in desc.items()}, **{f"significance_{k}": v for k, v in sig.items()})
                if sid:
                    db.update_site(sid, data)
                    st.success(tr("Өзгерістер сақталды.", "Изменения сохранены.", "Changes saved."))
                else:
                    slug = slugify(name_en or name_kk)
                    if db.get_site_by_slug(slug):
                        slug += f"_{int(time.time())}"
                    data["slug"] = slug
                    new_id = db.add_site(data)
                    media.site_illustration(db.get_site(new_id))
                    st.success(tr(f"Жаңа нысан қосылды (id={new_id}) және картаға маркер орнатылды.", f"Объект добавлен (id={new_id}), маркер на карте.",
                                  f"Site added (id={new_id}) with a map marker."))
                st.cache_data.clear()
    if sid:
        with st.expander(tr("🗑️ Нысанды жою", "🗑️ Удалить объект", "🗑️ Delete site")):
            conf = st.checkbox(tr("Иә, бұл нысанды біржола жойғым келеді", "Да, удалить навсегда", "Yes, delete permanently"), key="del_conf")
            if st.button(tr("Жою", "Удалить", "Delete"), disabled=not conf, key="del_btn"):
                db.delete_site(sid)
                st.success(tr("Жойылды.", "Удалено.", "Deleted."))
                st.rerun()
        if st.button(tr("🎨 Иллюстрацияны қайта жасау", "🎨 Пересоздать иллюстрацию", "🎨 Regenerate illustration"), key="regen"):
            media.site_illustration(db.get_site(sid), force=True)
            media._b64_cached.cache_clear()
            st.success("OK")

# ----------------------------------------------------------------------------- 2. Медиа
with tabs[1]:
    if not sites:
        st.info("—")
    else:
        msid = st.selectbox(tr("Нысан", "Объект", "Site"), [s["id"] for s in sites], format_func=lambda i: db.loc(db.get_site(i), "name", L), key="m_site")
        M = db.get_site(msid)
        st.markdown(f"##### 🖼️ {tr('Фотосуреттер', 'Фотографии', 'Photos')}")
        st.caption(tr("Тек авторлық құқығы рұқсат етілген суреттерді жүктеңіз және авторын жазыңыз.", "Загружайте только фото с разрешённым использованием и указывайте автора.",
                      "Upload only properly licensed photos and credit the author."))
        with st.form("photo_form", clear_on_submit=True):
            ph = st.file_uploader("JPG / PNG / WEBP", type=["jpg", "jpeg", "png", "webp"])
            cap = st.text_input(tr("Қолтаңба / автор / лицензия", "Подпись / автор / лицензия", "Caption / author / licence"))
            main = st.checkbox(tr("Негізгі сурет ету", "Сделать основным", "Make main image"))
            if st.form_submit_button(tr("⬆️ Жүктеу", "⬆️ Загрузить", "⬆️ Upload")) and ph is not None:
                rel = save_upload(ph, media.UPLOAD_DIR, M["slug"])
                db.add_photo(msid, rel, cap)
                if main:
                    db.update_site(msid, {"image_path": rel})
                st.success(tr("Сурет жүктелді.", "Фото загружено.", "Photo uploaded."))
        for p in db.get_photos(msid):
            c1, c2, c3 = st.columns([1, 3, 1])
            if (media.BASE_DIR / p["path"]).exists():
                c1.image(str(media.BASE_DIR / p["path"]))
            c2.write(f"{p['caption'] or '—'}  \n`{p['path']}`" + (" ⭐" if M.get("image_path") == p["path"] else ""))
            if c3.button("🗑️", key=f"delph_{p['id']}"):
                db.delete_photo(p["id"])
                if M.get("image_path") == p["path"]:
                    db.update_site(msid, {"image_path": None})
                st.rerun()

        st.markdown(f"##### 🧊 {tr('Нысанның 3D моделі (GLB/GLTF)', '3D-модель объекта (GLB/GLTF)', 'Site 3D model (GLB/GLTF)')}")
        g = st.file_uploader("GLB / GLTF", type=["glb", "gltf"], key="m_glb")
        if g is not None and st.button(tr("Сақтау", "Сохранить", "Save"), key="m_glb_save"):
            if len(g.getvalue()) > 25 * 1024 * 1024:
                st.error("> 25 MB")
            else:
                db.update_site(msid, {"model_path": save_upload(g, media.MODELS_DIR, M["slug"])})
                st.success("OK")
        if M.get("model_path"):
            st.caption(f"✅ {M['model_path']}")
            if st.button(tr("3D модельді алып тастау", "Убрать 3D-модель", "Remove 3D model"), key="m_glb_rm"):
                db.update_site(msid, {"model_path": None})
                st.rerun()

        st.markdown(f"##### 🎧 {tr('Аудиогид (MP3/WAV/OGG)', 'Аудиогид (MP3/WAV/OGG)', 'Audio guide (MP3/WAV/OGG)')}")
        a = st.file_uploader("Audio", type=["mp3", "wav", "ogg", "m4a"], key="m_audio")
        if a is not None and st.button(tr("Сақтау", "Сохранить", "Save"), key="m_audio_save"):
            db.update_site(msid, {"audio_path": save_upload(a, media.UPLOAD_DIR, "audio_" + M["slug"])})
            st.success("OK")
        if M.get("audio_path"):
            st.caption(f"✅ {M['audio_path']}")
            if st.button(tr("Аудионы алып тастау", "Убрать аудио", "Remove audio"), key="m_audio_rm"):
                db.update_site(msid, {"audio_path": None})
                st.rerun()

        st.markdown(f"##### 🏺 {tr('Музей экспонатына нақты 3D модель', 'Реальная 3D-модель для экспоната', 'Real 3D model for an exhibit')}")
        arts = db.get_artifacts()
        aid = st.selectbox(tr("Экспонат", "Экспонат", "Exhibit"), [x["id"] for x in arts], format_func=lambda i: db.loc(next(x for x in arts if x["id"] == i), "name", L), key="m_art")
        ag = st.file_uploader("GLB / GLTF", type=["glb", "gltf"], key="m_art_glb")
        if ag is not None and st.button(tr("Экспонатқа сақтау", "Сохранить для экспоната", "Save to exhibit"), key="m_art_save"):
            db.update_artifact_model(aid, save_upload(ag, media.MODELS_DIR, "artifact_" + next(x for x in arts if x["id"] == aid)["slug"]))
            st.success("OK")

# ----------------------------------------------------------------------------- 3. Викторина
with tabs[2]:
    with st.form("q_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        ql = c1.selectbox(tr("Тіл", "Язык", "Language"), ["kk", "ru", "en"])
        qlev = c2.selectbox(tr("Деңгей", "Уровень", "Level"), [1, 2, 3])
        qq = st.text_input(tr("Сұрақ *", "Вопрос *", "Question *"))
        opts = [st.text_input(f"{tr('Нұсқа', 'Вариант', 'Option')} {i + 1} *", key=f"qo{i}") for i in range(4)]
        qa = st.radio(tr("Дұрыс жауап", "Правильный ответ", "Correct answer"), [0, 1, 2, 3], format_func=lambda i: str(i + 1), horizontal=True)
        qe = st.text_area(tr("Түсіндірме / дереккөз", "Пояснение / источник", "Explanation / source"))
        if st.form_submit_button(tr("➕ Қосу", "➕ Добавить", "➕ Add"), type="primary"):
            if qq.strip() and all(o.strip() for o in opts):
                db.add_question(ql, qlev, qq.strip(), [o.strip() for o in opts], qa, qe.strip())
                st.success(tr("Сұрақ қосылды.", "Вопрос добавлен.", "Question added."))
            else:
                st.error(tr("Сұрақ пен 4 нұсқаны толтырыңыз.", "Заполните вопрос и 4 варианта.", "Fill in the question and 4 options."))
    fl = st.selectbox(tr("Тіл бойынша сүзгі", "Фильтр по языку", "Filter by language"), ["kk", "ru", "en"], key="q_fl")
    for q in db.get_questions(fl):
        c1, c2 = st.columns([6, 1])
        c1.markdown(f"**[{q['level']}] {q['question']}** — ✅ {q['options'][q['answer']]} · _{q['source']}_")
        if c2.button("🗑️", key=f"dq_{q['id']}"):
            db.delete_question(q["id"])
            st.rerun()

# ----------------------------------------------------------------------------- 4. Зерттеу деректері
with tabs[3]:
    sv = pd.DataFrame(db.get_survey())
    ex = pd.DataFrame(db.get_experiment())
    st.markdown(f"##### 📝 {tr('Сауалнама нәтижелері', 'Результаты опроса', 'Survey results')} (n={len(sv)})")
    if sv.empty:
        st.info(tr("Жауап әлі жоқ.", "Ответов пока нет.", "No responses yet."))
    else:
        st.dataframe(sv, hide_index=True)
        st.download_button("⬇️ survey.csv", sv.to_csv(index=False).encode("utf-8-sig"), "survey.csv", "text/csv", key="sv_csv")
        dels = st.multiselect(tr("Жойылатын жазбалар (id)", "Удалить записи (id)", "Delete rows (id)"), sv["id"].tolist(), key="sv_del")
        if dels and st.button(tr("Таңдалғандарды жою", "Удалить выбранные", "Delete selected"), key="sv_del_btn"):
            db.delete_research_rows("survey", dels)
            st.rerun()
    st.markdown(f"##### 🧪 {tr('Эксперимент нәтижелері', 'Результаты эксперимента', 'Experiment results')} (n={len(ex)})")
    if not ex.empty:
        st.dataframe(ex, hide_index=True)
        st.download_button("⬇️ experiment.csv", ex.to_csv(index=False).encode("utf-8-sig"), "experiment.csv", "text/csv", key="ex_csv")
        dels = st.multiselect(tr("Жойылатын жазбалар (id)", "Удалить записи (id)", "Delete rows (id)"), ex["id"].tolist(), key="ex_del")
        if dels and st.button(tr("Таңдалғандарды жою", "Удалить выбранные", "Delete selected"), key="ex_del_btn"):
            db.delete_research_rows("experiment", dels)
            st.rerun()
    st.markdown(f"##### 📥 {tr('Нақты нәтижелерді импорттау (CSV)', 'Импорт реальных результатов (CSV)', 'Import real results (CSV)')}")
    st.caption(tr("Қағаз түрінде өткізілген тест нәтижелерін енгізу үшін. Бағандар: participant, grade, grp (text/platform), score, total, duration_sec",
                  "Для результатов бумажного тестирования. Колонки: participant, grade, grp (text/platform), score, total, duration_sec",
                  "For paper-based results. Columns: participant, grade, grp (text/platform), score, total, duration_sec"))
    st.download_button(tr("⬇️ CSV үлгісі", "⬇️ Шаблон CSV", "⬇️ CSV template"),
                       "participant,grade,grp,score,total,duration_sec\n9A-01,9A,text,5,8,600\n".encode("utf-8"), "experiment_template.csv", key="tpl")
    imp = st.file_uploader("CSV", type=["csv"], key="ex_imp")
    if imp is not None and st.button(tr("Импорттау", "Импортировать", "Import"), key="ex_imp_btn"):
        try:
            df = pd.read_csv(imp)
            need = {"participant", "grade", "grp", "score", "total"}
            if not need <= set(df.columns):
                raise ValueError(f"missing columns: {need - set(df.columns)}")
            df = df[df["grp"].isin(["text", "platform"])]
            for r in df.itertuples():
                db.add_experiment(str(r.participant), str(r.grade), r.grp, int(r.score), int(r.total),
                                  int(getattr(r, "duration_sec", 0) or 0), "import")
            st.success(tr(f"{len(df)} жазба импортталды.", f"Импортировано записей: {len(df)}.", f"Imported {len(df)} rows."))
        except Exception as e:
            st.error(f"CSV: {e}")

# ----------------------------------------------------------------------------- 5. Статистика
with tabs[4]:
    s = db.get_stats()
    ui.stat_tiles([(s["sites"], tr("нысан", "объектов", "sites")), (s["visits"], tr("бет қаралымы", "просмотров", "page views")),
                   (s["games_played"], tr("ойын", "игр", "games")), (s["players"], tr("ойыншы", "игроков", "players")),
                   (s["survey"], tr("сауалнама", "анкет", "surveys")), (s["experiment"], tr("эксперимент", "эксперимент", "experiment"))])
    v = pd.DataFrame(db.visits_by_page())
    if not v.empty:
        st.plotly_chart(px.bar(v, x="page", y="n", color_discrete_sequence=["#d4af5a"], labels={"page": "", "n": tr("Қаралым", "Просмотры", "Views")})
                        .update_layout(height=320, paper_bgcolor="rgba(0,0,0,0)"), key="adm_v")
    lb = pd.DataFrame(db.leaderboard(limit=100))
    if not lb.empty:
        st.download_button("⬇️ leaderboard.csv", lb.to_csv(index=False).encode("utf-8-sig"), "leaderboard.csv", key="lb_csv")
    c1, c2 = st.columns(2)
    with c1:
        ok1 = st.checkbox(tr("Ойын нәтижелерін тазалауды растаймын", "Подтверждаю очистку результатов игр", "Confirm clearing game scores"), key="cs")
        if st.button(tr("🧹 Ұпайларды тазалау", "🧹 Очистить очки", "🧹 Clear scores"), disabled=not ok1, key="cs_b"):
            db.clear_scores()
            st.success("OK")
    with c2:
        ok2 = st.checkbox(tr("Қаралым статистикасын тазалауды растаймын", "Подтверждаю очистку просмотров", "Confirm clearing page views"), key="cv")
        if st.button(tr("🧹 Қаралымдарды тазалау", "🧹 Очистить просмотры", "🧹 Clear views"), disabled=not ok2, key="cv_b"):
            db.clear_visits()
            st.success("OK")

# ----------------------------------------------------------------------------- 6. Параметрлер
with tabs[5]:
    with st.form("settings"):
        sup = st.text_input(tr("Ғылыми жетекші (аты-жөні)", "Научный руководитель (ФИО)", "Supervisor (full name)"), db.get_setting("supervisor"))
        sch = st.text_input(tr("Оқу орны", "Учебное заведение", "School"), db.get_setting("school"))
        if st.form_submit_button(tr("💾 Сақтау", "💾 Сохранить", "💾 Save")):
            db.set_setting("supervisor", sup.strip())
            db.set_setting("school", sch.strip())
            st.success("OK")
    st.markdown(f"##### 📦 {tr('Жобаны ZIP архивіне жинау', 'Собрать проект в ZIP', 'Package the project as ZIP')}")
    with_db = st.checkbox(tr("Деректер базасын қосу", "Включить базу данных", "Include database"), key="zip_db")
    if st.button(tr("ZIP дайындау", "Подготовить ZIP", "Prepare ZIP"), key="zip_b"):
        ss["zip_bytes"] = build_zip(with_db)
    if ss.get("zip_bytes"):
        st.download_button(f"⬇️ ArcheoData.zip ({len(ss['zip_bytes']) // 1024} KB)", ss["zip_bytes"], f"ArcheoData_{datetime.now():%Y%m%d}.zip",
                           "application/zip", key="zip_dl", type="primary")
        st.caption(tr(".env (құпия кілттер) архивке енбейді.", ".env (секреты) не включается в архив.", ".env (secrets) is never included."))
    with st.expander(tr("⚠️ Бастапқы контентті қалпына келтіру", "⚠️ Восстановить исходный контент", "⚠️ Restore original content")):
        st.caption(tr("Нысандар, кезеңдер, жәдігерлер, маршруттар және бастапқы сұрақтар қайта жазылады. Ұпайлар, сауалнама, эксперимент сақталады.",
                      "Объекты, периоды, артефакты, маршруты и исходные вопросы будут перезаписаны. Очки и исследования сохранятся.",
                      "Sites, periods, artifacts, routes and seed questions will be overwritten. Scores and research data are kept."))
        okr = st.checkbox(tr("Растаймын", "Подтверждаю", "I confirm"), key="rs")
        if st.button(tr("Қалпына келтіру", "Восстановить", "Restore"), disabled=not okr, key="rs_b"):
            db.init_db(force_reseed=True)
            st.success("OK")
