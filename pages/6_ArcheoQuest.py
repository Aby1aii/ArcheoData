# -*- coding: utf-8 -*-
"""
ArcheoQuest — 5 танымдық ойын: Виртуалды археолог, Артефакт пазлы, Тарихи викторина, Картаны таны, Уақыт саяхатшысы.
Барлығында: ұпай, деңгейлер, жетістіктер, медальдар, дыбыс эффектілері, нәтижелер кестесі.
"""
import json
import random
import time

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import database as db
import media
import ui
from data.seed_data import REGIONS
from i18n import lang, tr

ui.setup_page("quest", "ArcheoQuest", "🎮")
L = lang()
ss = st.session_state
user = ss["user"]
ui.header("ArcheoQuest", tr("Археологиялық танымдық ойындар — ұпай жина, медаль ал, кестеде көш баста!",
                            "Археологические игры — набирай очки, получай медали, возглавь таблицу!",
                            "Archaeology games — score points, win medals, top the leaderboard!"), "🎮")

GAME_NAMES = {
    "archaeologist": tr("⛏️ Виртуалды археолог", "⛏️ Виртуальный археолог", "⛏️ Virtual archaeologist"),
    "puzzle": tr("🧩 Артефакт пазлы", "🧩 Пазл артефакта", "🧩 Artifact puzzle"),
    "quiz": tr("❓ Тарихи викторина", "❓ Историческая викторина", "❓ History quiz"),
    "mapgame": tr("🗺️ Картаны таны", "🗺️ Узнай карту", "🗺️ Know the map"),
    "timeline": tr("⏳ Уақыт саяхатшысы", "⏳ Путешественник во времени", "⏳ Time traveller"),
}
LEVELS = {1: tr("1 — Бастаушы", "1 — Новичок", "1 — Beginner"), 2: tr("2 — Зерттеуші", "2 — Исследователь", "2 — Explorer"),
          3: tr("3 — Сарапшы", "3 — Эксперт", "3 — Expert")}
EMOJI = {"vase": "🏺", "gold": "👑", "coin": "🪙", "stone": "🪨", "cauldron": "🍲", "stele": "🗿", "tool": "🔺", "mausoleum": "🕌"}
periods = ui.period_names()


def medal(pct: float) -> str:
    return "🥇" if pct >= .9 else "🥈" if pct >= .7 else "🥉" if pct >= .5 else "🎖️"


def finish(game: str, score: int, max_score: int, level: int, extra: dict | None = None) -> None:
    """Ойын нәтижесін бір рет сақтау және хабарлау."""
    flag = f"saved_{game}"
    pct = score / max_score if max_score else 0
    if not ss.get(flag):
        db.add_score(user, game, score, level, json.dumps({"pct": round(pct, 3), **(extra or {})}))
        ss[flag] = True
        media.play_sound("win" if pct >= .5 else "fail")
        if pct >= .9:
            st.balloons()
    st.success(f"{medal(pct)} {tr('Ойын аяқталды!', 'Игра окончена!', 'Game over!')} "
               f"{tr('Ұпай', 'Очки', 'Score')}: **{score}** / {max_score} ({pct:.0%}) · {user}")


def level_picker(game: str) -> int:
    return st.radio(tr("Деңгей", "Уровень", "Level"), [1, 2, 3], format_func=lambda k: LEVELS[k], horizontal=True, key=f"lvl_{game}")


tabs = st.tabs(list(GAME_NAMES.values()) + [tr("🏆 Нәтижелер мен жетістіктер", "🏆 Результаты и достижения", "🏆 Results & achievements")])

# =============================================================================
# 1. Виртуалды археолог
# =============================================================================
with tabs[0]:
    st.markdown(tr("Қазба алаңындағы шаршыларды «қазып», жасырылған жәдігерлерді тап. Тапқан соң оның **атауын** және **тарихи кезеңін** анықта!",
                   "«Копай» клетки раскопа и находи артефакты. Затем определи их **название** и **период**!",
                   "'Dig' the grid to find hidden artifacts, then identify their **name** and **period**!"))
    lvl = level_picker("arch")
    arts = db.get_artifacts()
    if st.button(tr("🆕 Жаңа қазба", "🆕 Новый раскоп", "🆕 New dig"), key="arch_new") or "arch" not in ss or ss["arch"]["level"] != lvl:
        n = 4 + lvl
        k = min(2 + lvl, len(arts))
        cells = random.sample(range(n * n), k)
        ss["arch"] = {"level": lvl, "n": n, "items": {c: a["id"] for c, a in zip(cells, random.sample(arts, k))},
                      "dug": [], "pending": None, "score": 0, "digs": n * n // 2, "found": 0, "log": []}
        ss["saved_archaeologist"] = False
    G = ss["arch"]
    total_items = len(G["items"])
    max_score = total_items * 20 + 10
    done = G["found"] == total_items and G["pending"] is None or (G["digs"] <= 0 and G["pending"] is None)
    m1, m2, m3 = st.columns(3)
    m1.metric(tr("Ұпай", "Очки", "Score"), G["score"])
    m2.metric(tr("Қалған қазу", "Осталось раскопок", "Digs left"), G["digs"])
    m3.metric(tr("Табылды", "Найдено", "Found"), f"{G['found']} / {total_items}")

    if G["pending"] is not None:
        art = next(a for a in arts if a["id"] == G["pending"])
        st.markdown(f"### {EMOJI.get(art['kind'], '❔')} {tr('Жәдігер табылды! Оны анықта:', 'Найден артефакт! Определи его:', 'Artifact found! Identify it:')}")
        opts = [art] + random.Random(art["id"] * 7 + len(G["dug"])).sample([a for a in arts if a["id"] != art["id"]], min(3, len(arts) - 1))
        random.Random(len(G["dug"])).shuffle(opts)
        with st.form("arch_form"):
            name_ans = st.radio(tr("Атауы", "Название", "Name"), [a["id"] for a in opts], format_func=lambda i: db.loc(next(a for a in arts if a["id"] == i), "name", L))
            per_ans = st.selectbox(tr("Тарихи кезеңі", "Период", "Period"), list(periods), format_func=lambda k: periods[k])
            if st.form_submit_button(tr("✅ Жауап беру", "✅ Ответить", "✅ Answer")):
                pts = (10 if name_ans == art["id"] else 0) + (10 if per_ans == art["period"] else 0)
                G["score"] += pts
                G["found"] += 1
                G["log"].append(f"{EMOJI.get(art['kind'])} {db.loc(art, 'name', L)} — {periods[art['period']]}: +{pts}")
                G["pending"] = None
                ss["_arch_snd"] = "ok" if pts == 20 else ("find" if pts else "fail")
                st.rerun()
    elif not done:
        _, field, _ = st.columns([1, 4, 1])
        with field:
            for r in range(G["n"]):
                cols = st.columns(G["n"])
                for c in range(G["n"]):
                    idx = r * G["n"] + c
                    if idx in G["dug"]:
                        label = EMOJI.get(next((a["kind"] for a in arts if a["id"] == G["items"].get(idx)), ""), "·") if idx in G["items"] else "·"
                        cols[c].button(label, key=f"cell_{idx}", disabled=True, width="stretch")
                    elif cols[c].button("🟫", key=f"cell_{idx}", width="stretch"):
                        G["dug"].append(idx)
                        G["digs"] -= 1
                        if idx in G["items"]:
                            G["pending"] = G["items"][idx]
                            ss["_arch_snd"] = "find"
                        else:
                            ss["_arch_snd"] = "dig"
                        st.rerun()
    if ss.get("_arch_snd"):
        media.play_sound(ss.pop("_arch_snd"))
    if done:
        bonus = 10 if G["found"] == total_items else 0
        finish("archaeologist", G["score"] + bonus, max_score, lvl, {"found": G["found"]})
    for line in G["log"]:
        st.caption(line)

# =============================================================================
# 2. Артефакт пазлы
# =============================================================================
with tabs[1]:
    st.markdown(tr("Ежелгі қыш ыдыстың немесе кесененің бөлшектерін дұрыс орнына қой. Екі бөлшекті кезекпен басып, орындарын ауыстыр.",
                   "Собери изображение сосуда или мавзолея. Нажимай на две части по очереди, чтобы поменять их местами.",
                   "Reassemble the vessel or mausoleum. Click two tiles in turn to swap them."))
    lvl = level_picker("puz")
    n = lvl + 1
    kind = "mausoleum" if lvl == 2 else "vessel"
    if st.button(tr("🔀 Жаңа пазл", "🔀 Новый пазл", "🔀 New puzzle"), key="puz_new") or "puz" not in ss or ss["puz"]["n"] != n:
        order = list(range(n * n))
        while order == sorted(order):
            random.shuffle(order)
        ss["puz"] = {"n": n, "order": order, "sel": None, "moves": 0, "kind": kind, "t0": time.time()}
        ss["saved_puzzle"] = False
    P = ss["puz"]
    tiles = media.split_image(media.puzzle_image(P["kind"]), P["n"])
    solved = P["order"] == sorted(P["order"])
    a, b = st.columns([3, 1])
    with b:
        st.image(media.puzzle_image(P["kind"]), caption=tr("Үлгі", "Образец", "Reference"), width=150)
        st.metric(tr("Жүрістер", "Ходы", "Moves"), P["moves"])
    with a:
        for r in range(P["n"]):
            cols = st.columns(P["n"])
            for c in range(P["n"]):
                pos = r * P["n"] + c
                cols[c].image(tiles[P["order"][pos]])
                if not solved:
                    lab = "✔️" if P["sel"] == pos else "↔"
                    if cols[c].button(lab, key=f"pz_{pos}", width="stretch"):
                        if P["sel"] is None:
                            P["sel"] = pos
                        else:
                            i, j = P["sel"], pos
                            P["order"][i], P["order"][j] = P["order"][j], P["order"][i]
                            P["sel"] = None
                            P["moves"] += 1
                            ss["_puz_snd"] = "dig"
                        st.rerun()
    if ss.get("_puz_snd"):
        media.play_sound(ss.pop("_puz_snd"))
    if solved:
        optimal = P["n"] * P["n"] - 1
        mx = 100 * lvl
        score = max(10, mx - max(0, P["moves"] - optimal) * 5)
        finish("puzzle", score, mx, lvl, {"moves": P["moves"], "sec": int(time.time() - P["t0"])})

# =============================================================================
# 3. Тарихи викторина
# =============================================================================
def build_quiz(level: int, k: int = 10) -> list[dict]:
    pool = []
    for q in db.get_questions(L, level):
        pool.append({"q": q["question"], "opts": q["options"], "a": q["answer"], "exp": q["explanation"] or ""})
    sites = db.get_sites()
    rnd = random.Random()
    reg_keys = list({s["region"] for s in sites} | {"karaganda", "kostanay", "mangystau", "pavlodar"})
    for s in sites:
        others = rnd.sample([r for r in reg_keys if r != s["region"]], 3)
        opts = [s["region"]] + others
        rnd.shuffle(opts)
        pool.append({"q": tr(f"«{s['name_kk']}» қай өңірде орналасқан?", f"Где находится «{s['name_ru']}»?", f"Where is '{s['name_en']}' located?"),
                     "opts": [db.region_name(o, L) for o in opts], "a": opts.index(s["region"]), "exp": s["district"] or ""})
        if level >= 2:
            p0 = s["periods"].split(",")[0]
            popts = [p0] + rnd.sample([p for p in periods if p not in s["periods"].split(",")], 3)
            rnd.shuffle(popts)
            pool.append({"q": tr(f"«{s['name_kk']}» қай тарихи кезеңге жатады?", f"К какому периоду относится «{s['name_ru']}»?",
                                 f"Which era does '{s['name_en']}' belong to?"),
                         "opts": [periods[p] for p in popts], "a": popts.index(p0), "exp": s["dating"] or ""})
    rnd.shuffle(pool)
    return pool[:k]


with tabs[2]:
    LIMIT = 20
    st.markdown(tr(f"10 сұрақ. Әр сұраққа **{LIMIT} секунд**. Дұрыс жауап: 10 ұпай + жылдамдық бонусы.",
                   f"10 вопросов. На каждый **{LIMIT} секунд**. Верный ответ: 10 очков + бонус за скорость.",
                   f"10 questions. **{LIMIT} seconds** each. Correct: 10 points + speed bonus."))
    lvl = level_picker("quiz")
    if st.button(tr("▶️ Викторинаны бастау", "▶️ Начать викторину", "▶️ Start quiz"), key="quiz_new", type="primary") or \
            ("quiz" in ss and ss["quiz"]["level"] != lvl):
        ss["quiz"] = {"level": lvl, "qs": build_quiz(lvl), "i": 0, "score": 0, "t0": time.time(), "answered": None, "correct": 0, "lang": L}
        ss["saved_quiz"] = False
    Q = ss.get("quiz")
    if Q and Q.get("lang") != L:
        st.info(tr("Тіл ауыстырылды — викторинаны қайта бастаңыз.", "Язык изменён — начните викторину заново.", "Language changed — restart the quiz."))
    elif Q:
        if Q["i"] < len(Q["qs"]):
            cur = Q["qs"][Q["i"]]
            st.progress(Q["i"] / len(Q["qs"]), text=f"{Q['i'] + 1} / {len(Q['qs'])} · {tr('Ұпай', 'Очки', 'Score')}: {Q['score']}")
            st.markdown(f"### {cur['q']}")
            if Q["answered"] is None:
                remain = max(0, LIMIT - int(time.time() - Q["t0"]))
                ui.embed(f"""<div id=t style="font:600 18px Inter,sans-serif;color:#f0d58c">⏱ <span id=s>{remain}</span> s</div>
                <div style="height:6px;background:#333;border-radius:4px"><div id=b style="height:6px;background:#d4af5a;border-radius:4px;width:{remain / LIMIT * 100}%"></div></div>
                <script>let r={remain};const s=document.getElementById('s'),b=document.getElementById('b');
                const iv=setInterval(()=>{{r--; if(r<=0){{r=0;clearInterval(iv);s.parentNode.style.color='#e7987f';}} s.textContent=r; b.style.width=(r/{LIMIT}*100)+'%';}},1000);</script>""",
                                height=45)
                cols = st.columns(2)
                for j, opt in enumerate(cur["opts"]):
                    if cols[j % 2].button(opt, key=f"qa_{Q['i']}_{j}", width="stretch"):
                        el = time.time() - Q["t0"]
                        ok = j == cur["a"] and el <= LIMIT
                        if ok:
                            Q["score"] += 10 + max(0, int((LIMIT - el) / 2))
                            Q["correct"] += 1
                        Q["answered"] = {"j": j, "ok": ok, "late": el > LIMIT}
                        ss["_quiz_snd"] = "ok" if ok else "fail"
                        st.rerun()
            else:
                A = Q["answered"]
                if A["late"]:
                    st.error(tr("⌛ Уақыт бітті — ұпай берілмеді.", "⌛ Время вышло — очки не начислены.", "⌛ Time's up — no points."))
                elif A["ok"]:
                    st.success(tr("✅ Дұрыс!", "✅ Верно!", "✅ Correct!"))
                else:
                    st.error(tr("❌ Қате.", "❌ Неверно.", "❌ Wrong.") + f" {tr('Дұрыс жауап', 'Правильный ответ', 'Correct answer')}: **{cur['opts'][cur['a']]}**")
                if cur["exp"]:
                    st.info(cur["exp"])
                if st.button(tr("Келесі сұрақ →", "Следующий вопрос →", "Next question →"), key=f"qn_{Q['i']}"):
                    Q["i"] += 1
                    Q["answered"] = None
                    Q["t0"] = time.time()
                    st.rerun()
        else:
            mx = len(Q["qs"]) * 20
            finish("quiz", Q["score"], mx, Q["level"], {"correct": Q["correct"], "n": len(Q["qs"])})
            st.write(tr(f"Дұрыс жауаптар: {Q['correct']} / {len(Q['qs'])}", f"Верных ответов: {Q['correct']} / {len(Q['qs'])}",
                        f"Correct answers: {Q['correct']} / {len(Q['qs'])}"))
        if ss.get("_quiz_snd"):
            media.play_sound(ss.pop("_quiz_snd"))

# =============================================================================
# 4. Картаны таны
# =============================================================================
with tabs[3]:
    st.markdown(tr("Ескерткіштің қай облыста орналасқанын картадан тап: облыс орталығының нүктесін бас (немесе тізімнен таңда). "
                   "3-деңгейде облыс атаулары жасырылады!",
                   "Найди на карте область, где находится памятник: нажми на точку центра области (или выбери из списка). На 3-м уровне подписи скрыты!",
                   "Find the region of the monument on the map: click the region's centre point (or pick from the list). Level 3 hides labels!"))
    lvl = level_picker("map")
    rounds = {1: 5, 2: 7, 3: 10}[lvl]
    sites = db.get_sites()
    if st.button(tr("▶️ Жаңа ойын", "▶️ Новая игра", "▶️ New game"), key="mg_new", type="primary") or ("mg" in ss and ss["mg"]["level"] != lvl):
        ss["mg"] = {"level": lvl, "order": random.sample([s["id"] for s in sites], min(rounds, len(sites))), "i": 0, "score": 0, "last": None}
        ss["saved_mapgame"] = False
    M = ss.get("mg")
    if M:
        if M["i"] < len(M["order"]):
            s = db.get_site(M["order"][M["i"]])
            st.progress(M["i"] / len(M["order"]), text=f"{M['i'] + 1} / {len(M['order'])} · {tr('Ұпай', 'Очки', 'Score')}: {M['score']}")
            st.markdown(f"### 📍 {db.loc(s, 'name', L)}")
            if M["last"]:
                (st.success if M["last"]["ok"] else st.error)(M["last"]["msg"])
            keys = list(REGIONS)
            fig = go.Figure(go.Scatter(
                x=[REGIONS[k][4] for k in keys], y=[REGIONS[k][3] for k in keys],
                mode="markers" + ("" if lvl == 3 else "+text"),
                text=[db.region_name(k, L).replace(" облысы", "").replace(" область", "").replace(" Region", "") for k in keys],
                textposition="top center", customdata=keys, marker=dict(size=18, color="#0f2a22", line=dict(color="#d4af5a", width=2)),
                hovertemplate=("%{text}" if lvl < 3 else "?") + "<extra></extra>"))
            fig.update_layout(height=430, margin=dict(l=5, r=5, t=5, b=5), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,42,34,.35)",
                              xaxis=dict(range=[46, 88], showgrid=False, visible=False), yaxis=dict(range=[40, 56], showgrid=False, visible=False),
                              font=dict(color="#d4af5a", size=10))
            ev = st.plotly_chart(fig, on_select="rerun", selection_mode="points", key=f"mg_fig_{M['i']}")
            choice = None
            try:
                pts = ev.selection.points if ev else []
                if pts:
                    choice = pts[0].get("customdata")
            except AttributeError:
                pass
            c1, c2 = st.columns([3, 1])
            pick = c1.selectbox(tr("…немесе тізімнен таңда", "…или выбери из списка", "…or pick from the list"), ["—"] + keys,
                                format_func=lambda k: k if k == "—" else db.region_name(k, L), key=f"mg_sel_{M['i']}")
            if c2.button(tr("Тексеру", "Проверить", "Check"), key=f"mg_chk_{M['i']}") and pick != "—":
                choice = pick
            if choice:
                ok = choice == s["region"]
                pts_ = 10 * lvl if ok else 0
                M["score"] += pts_
                M["last"] = {"ok": ok, "msg": (tr("✅ Дұрыс! ", "✅ Верно! ", "✅ Correct! ") + f"+{pts_}") if ok else
                             tr("❌ Қате. ", "❌ Неверно. ", "❌ Wrong. ") + f"{db.loc(s, 'name', L)} → {db.region_name(s['region'], L)}"}
                M["i"] += 1
                ss["_mg_snd"] = "ok" if ok else "fail"
                st.rerun()
        else:
            if M["last"]:
                (st.success if M["last"]["ok"] else st.error)(M["last"]["msg"])
            finish("mapgame", M["score"], len(M["order"]) * 10 * M["level"], M["level"])
        if ss.get("_mg_snd"):
            media.play_sound(ss.pop("_mg_snd"))

# =============================================================================
# 5. Уақыт саяхатшысы
# =============================================================================
with tabs[4]:
    st.markdown(tr("Тарихи оқиғаларды **ең ертесінен бастап** кезекпен таңда (таңдау реті = хронологиялық рет).",
                   "Выбирай события **начиная с самого раннего** (порядок выбора = хронология).",
                   "Pick the events **from the earliest** onwards (selection order = chronology)."))
    lvl = level_picker("tl")
    k = {1: 4, 2: 6, 3: 8}[lvl]
    evs = db.get_events()
    if st.button(tr("🔀 Жаңа тапсырма", "🔀 Новое задание", "🔀 New task"), key="tl_new") or "tl" not in ss or ss["tl"]["level"] != lvl:
        byyear = {}
        for e in random.sample(evs, len(evs)):
            byyear.setdefault(e["year"], e)
        chosen = random.sample(list(byyear.values()), min(k, len(byyear)))
        ss["tl"] = {"level": lvl, "ids": [e["id"] for e in chosen], "done": False, "result": None, "round": ss.get("tl", {}).get("round", 0) + 1}
        ss["saved_timeline"] = False
    T = ss["tl"]
    emap = {e["id"]: e for e in evs}
    picked = st.multiselect(tr("Оқиғаларды хронологиялық ретпен таңда", "Выбери события по порядку", "Select events in order"),
                            T["ids"], format_func=lambda i: db.loc(emap[i], "text", L), key=f"tl_ms_{T['round']}", disabled=T["done"])
    if not T["done"] and st.button(tr("✅ Тексеру", "✅ Проверить", "✅ Check"), key="tl_chk", disabled=len(picked) != len(T["ids"])):
        correct = sorted(T["ids"], key=lambda i: emap[i]["year"])
        right = sum(1 for a, b in zip(picked, correct) if a == b)
        perfect = right == len(correct)
        T["done"], T["result"] = True, {"right": right, "perfect": perfect, "picked": picked}
        ss["_tl_snd"] = "ok" if perfect else "fail"
        st.rerun()
    if len(picked) != len(T["ids"]) and not T["done"]:
        st.caption(tr(f"Таңдалды: {len(picked)} / {len(T['ids'])}", f"Выбрано: {len(picked)} / {len(T['ids'])}", f"Selected: {len(picked)} / {len(T['ids'])}"))
    if T["done"]:
        R = T["result"]
        correct = sorted(T["ids"], key=lambda i: emap[i]["year"])
        score = R["right"] * 10 + (20 if R["perfect"] else 0)
        finish("timeline", score, len(correct) * 10 + 20, lvl, {"perfect": R["perfect"]})
        st.markdown(tr("**Дұрыс рет:**", "**Правильный порядок:**", "**Correct order:**"))
        for n_, i in enumerate(correct):
            e = emap[i]
            y = e["year"]
            ys = ("~" if e["approx"] else "") + (tr(f"б.з.д. {-y}", f"{-y} до н.э.", f"{-y} BC") if y < 0 else str(y))
            mark = "✅" if n_ < len(R["picked"]) and R["picked"][n_] == i else "❌"
            st.markdown(f"{mark} **{ys}** — {db.loc(e, 'text', L)}")
    if ss.get("_tl_snd"):
        media.play_sound(ss.pop("_tl_snd"))

# =============================================================================
# 6. Нәтижелер, жетістіктер, медальдар
# =============================================================================
with tabs[5]:
    mine = db.user_scores(user)
    best = {}
    for r in mine:
        pct = json.loads(r["details"] or "{}").get("pct", 0)
        best[r["game"]] = max(best.get(r["game"], 0), pct)
    total = sum(max((r["score"] for r in mine if r["game"] == g), default=0) for g in GAME_NAMES)
    ranks = [(0, tr("🌱 Жас археолог", "🌱 Юный археолог", "🌱 Young archaeologist")),
             (150, tr("🔎 Зерттеуші", "🔎 Исследователь", "🔎 Explorer")),
             (350, tr("🧭 Экспедиция жетекшісі", "🧭 Руководитель экспедиции", "🧭 Expedition leader")),
             (600, tr("🎓 Академик", "🎓 Академик", "🎓 Academician"))]
    rank = [n for t_, n in ranks if total >= t_][-1]
    nxt = next((t_ for t_, _ in ranks if t_ > total), None)
    c1, c2, c3 = st.columns(3)
    c1.metric(tr("Ойыншы", "Игрок", "Player"), user)
    c2.metric(tr("Жалпы ұпай (үздік нәтижелер)", "Сумма лучших очков", "Total (best results)"), total)
    c3.metric(tr("Атақ / деңгей", "Звание / уровень", "Rank / level"), rank)
    if nxt:
        st.progress(min(1.0, total / nxt), text=tr(f"Келесі деңгейге дейін: {nxt - total} ұпай", f"До следующего уровня: {nxt - total}",
                                                     f"To next level: {nxt - total} points"))

    st.markdown(f"#### 🏅 {tr('Медальдар', 'Медали', 'Medals')}")
    mc = st.columns(len(GAME_NAMES))
    for col, (g, name) in zip(mc, GAME_NAMES.items()):
        col.markdown(f"<div class='ad-stat'><div class='n'>{medal(best[g]) if g in best else '—'}</div><div class='l'>{name}</div></div>",
                     unsafe_allow_html=True)

    st.markdown(f"#### 🎯 {tr('Жетістіктер', 'Достижения', 'Achievements')}")
    games_played = {r["game"] for r in mine}
    ach = [
        (bool(mine), "👣", tr("Алғашқы қадам — кез келген ойынды ойна", "Первый шаг — сыграй любую игру", "First step — play any game")),
        (games_played >= set(GAME_NAMES), "🧭", tr("Жан-жақты зерттеуші — 5 ойынның бәрін ойна", "Разносторонний — сыграй все 5 игр", "All-rounder — play all 5 games")),
        (any(v >= .9 for v in best.values()), "🥇", tr("Алтын медаль — кез келген ойында 90%+", "Золото — 90%+ в любой игре", "Gold — 90%+ in any game")),
        (best.get("quiz", 0) >= .9, "📚", tr("Викторина шебері — викторинада алтын", "Мастер викторины — золото", "Quiz master — gold in quiz")),
        (best.get("mapgame", 0) >= .9, "🗺️", tr("Картограф — «Картаны таны» ойынында алтын", "Картограф — золото в «Узнай карту»", "Cartographer — gold in map game")),
        (any(json.loads(r["details"] or "{}").get("perfect") for r in mine if r["game"] == "timeline"), "⏳",
         tr("Хронолог — оқиғаларды қатесіз реттеу", "Хронолог — без ошибок", "Chronologist — flawless order")),
        (any(r["level"] == 3 for r in mine), "💎", tr("Сарапшы — 3-деңгейде ойна", "Эксперт — сыграй на 3-м уровне", "Expert — play level 3")),
        (len(db.get_favorites(user)) >= 3, "⭐", tr("Саяхатшы — картада 3 таңдаулы нысан сақта", "Путешественник — 3 избранных объекта", "Traveller — save 3 favourites")),
    ]
    ac = st.columns(4)
    for i, (ok, icon, text) in enumerate(ach):
        ac[i % 4].markdown(f"<div class='ad-feature' style='opacity:{1 if ok else .45};margin-bottom:10px'><div class='i'>{icon if ok else '🔒'}</div>{text}</div>",
                           unsafe_allow_html=True)

    st.markdown(f"#### 🏆 {tr('Нәтижелер кестесі', 'Таблица результатов', 'Leaderboard')}")
    which = st.selectbox(tr("Кесте", "Таблица", "Table"), ["all"] + list(GAME_NAMES),
                         format_func=lambda g: tr("Жалпы рейтинг", "Общий рейтинг", "Overall") if g == "all" else GAME_NAMES[g], key="lb_sel")
    rows = db.leaderboard(None if which == "all" else which)
    if rows:
        df = pd.DataFrame(rows)
        df.index = [f"{'🥇🥈🥉'[i] if i < 3 else i + 1}" for i in range(len(df))]
        df = df.rename(columns={"user": tr("Ойыншы", "Игрок", "Player"), "total": tr("Ұпай", "Очки", "Score"),
                                "best": tr("Үздік ұпай", "Лучший", "Best"), "plays": tr("Ойын саны", "Игр", "Plays")})
        st.dataframe(df)
    else:
        st.info(tr("Әзірге нәтиже жоқ — бірінші болыңыз!", "Пока нет результатов — будьте первым!", "No results yet — be the first!"))
