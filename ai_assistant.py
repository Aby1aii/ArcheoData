# -*- coding: utf-8 -*-
"""
ArcheoAI — жасанды интеллект экскурсоводы.

* Groq API (OpenAI-үйлесімді) арқылы жұмыс істейді; кілт тек .env / орта айнымалысынан оқылады.
* Кез келген басқа OpenAI-үйлесімді API қолдауға болады: AI_BASE_URL, AI_API_KEY, AI_MODEL.
* API қолжетімсіз болса — жергілікті деректер базасына негізделген ДЕМО-режим (ойдан шығарылған мәлімет жоқ).
* ArcheoScan үшін суретті талдау: көру (vision) моделі бар болса ғана; әйтпесе — тек демо-режим белгісі.

Тексеру: python ai_assistant.py "Есік қорғаны дегеніміз не?"
"""
from __future__ import annotations

import base64
import json
import os
import re
from dataclasses import dataclass, field

import requests
from dotenv import load_dotenv

import database as db

load_dotenv()

DEFAULT_BASE = "https://api.groq.com/openai/v1"
DEFAULT_MODEL = "llama-3.3-70b-versatile"
DEFAULT_VISION = "meta-llama/llama-4-scout-17b-16e-instruct"

AGE_STYLE = {
    "junior": {"kk": "7–10 жастағы балаға қарапайым сөздермен, қысқа сөйлемдермен түсіндір.",
               "ru": "Объясняй простыми словами для ребёнка 7–10 лет, короткими предложениями.",
               "en": "Explain in simple words for a 7–10-year-old, short sentences."},
    "middle": {"kk": "11–14 жастағы оқушыға қызықты мысалдармен түсіндір.",
               "ru": "Объясняй ученику 11–14 лет с интересными примерами.",
               "en": "Explain for an 11–14-year-old with engaging examples."},
    "senior": {"kk": "15–18 жастағы жоғары сынып оқушысына ғылыми терминдерді қолданып, толық түсіндір.",
               "ru": "Объясняй старшекласснику 15–18 лет подробно, с научными терминами.",
               "en": "Explain to a 15–18-year-old in detail, using scientific terms."},
}

LANG_NAME = {"kk": "қазақ тілінде", "ru": "на русском языке", "en": "in English"}


@dataclass
class AIResult:
    text: str
    sources: list[str] = field(default_factory=list)
    mode: str = "demo"          # "api" | "demo"
    error: str | None = None


def config() -> dict:
    return {
        "base": os.getenv("AI_BASE_URL", DEFAULT_BASE).rstrip("/"),
        "key": os.getenv("GROQ_API_KEY") or os.getenv("AI_API_KEY") or "",
        "model": os.getenv("GROQ_MODEL") or os.getenv("AI_MODEL") or DEFAULT_MODEL,
        "vision": os.getenv("GROQ_VISION_MODEL") or os.getenv("AI_VISION_MODEL") or DEFAULT_VISION,
        "timeout": float(os.getenv("AI_TIMEOUT", "25")),
    }


def api_available() -> bool:
    return bool(config()["key"])


# ---------------------------------------------------------------------------
# Жергілікті іздеу (RAG контексті және демо-режим үшін)
# ---------------------------------------------------------------------------
_WORD = re.compile(r"[\wәғқңөұүһі]+", re.IGNORECASE)


def _tokens(s: str) -> set[str]:
    return {w[:5] for w in _WORD.findall((s or "").lower()) if len(w) >= 3}


def search_local(question: str, k: int = 3) -> tuple[list[dict], list[dict]]:
    """Сұраққа ең сәйкес нысандар мен терминдерді табады."""
    q = _tokens(question)
    scored = []
    for s in db.get_sites():
        name_tokens = _tokens(" ".join([s["name_kk"], s["name_ru"], s["name_en"], s["slug"]]))
        body = _tokens(" ".join([s["desc_kk"], s["significance_kk"], s["district"] or "", s["desc_ru"], s["desc_en"]]))
        score = 5 * len(q & name_tokens) + len(q & body)
        if score:
            scored.append((score, s))
    scored.sort(key=lambda x: -x[0])
    if scored:  # тек ең сәйкес нәтижелерді қалдыру
        top = scored[0][0]
        scored = [x for x in scored if x[0] >= max(2, top * 0.5)]
    terms = []
    for g in db.get_glossary():
        t = _tokens(" ".join([g["term_kk"], g["term_ru"], g["term_en"]]))
        if q & t:
            terms.append(g)
    return [s for _, s in scored[:k]], terms[:3]


def _site_sources(site: dict) -> list[str]:
    return [line.strip() for line in (site.get("sources") or "").splitlines() if line.strip()]


def demo_answer(question: str, lang: str = "kk", age: str = "middle") -> AIResult:
    sites, terms = search_local(question)
    parts, sources = [], []
    head = {"kk": "🔸 Демо-режим: жауап ArcheoData деректер базасынан алынды (ЖИ API қосылмаған).",
            "ru": "🔸 Демо-режим: ответ взят из базы данных ArcheoData (API ИИ не подключён).",
            "en": "🔸 Demo mode: answer taken from the ArcheoData database (AI API not connected)."}[lang]
    for t in terms:
        parts.append(f"**{db.loc(t, 'term', lang)}** — {db.loc(t, 'def', lang)}")
        sources.append("ArcheoData: " + {"kk": "археологиялық терминдер сөздігі", "ru": "словарь археологических терминов",
                                          "en": "archaeological glossary"}[lang])
    for s in sites:
        desc = db.loc(s, "desc", lang)
        if age == "junior":
            desc = desc.split(". ")[0] + "."
        parts.append(f"### {db.loc(s, 'name', lang)}\n{desc}\n\n*{db.loc(s, 'significance', lang)}*")
        sources.extend(_site_sources(s))
    if not parts:
        msg = {"kk": "Бұл сұрақ бойынша жергілікті базада мәлімет табылмады. Нысан атауын (мысалы, «Отырар», «Есік», «Ботай») "
                     "немесе терминді (мысалы, «қорған», «петроглиф») жазып көріңіз. Толық жауаптар үшін .env файлына GROQ_API_KEY қосыңыз.",
               "ru": "В локальной базе нет сведений по этому вопросу. Укажите название объекта («Отрар», «Иссык», «Ботай») или термин "
                     "(«курган», «петроглиф»). Для полных ответов добавьте GROQ_API_KEY в .env.",
               "en": "No local data found. Try a site name ('Otrar', 'Issyk', 'Botai') or a term ('kurgan', 'petroglyph'). "
                     "Add GROQ_API_KEY to .env for full answers."}[lang]
        return AIResult(f"{head}\n\n{msg}", [], "demo")
    return AIResult(head + "\n\n" + "\n\n".join(parts), list(dict.fromkeys(sources)), "demo")


# ---------------------------------------------------------------------------
# API шақыру
# ---------------------------------------------------------------------------
def _system_prompt(lang: str, age: str, context: str) -> str:
    return (
        "You are ArcheoAI, a friendly virtual museum guide of the ArcheoData platform about the history and archaeology of Kazakhstan. "
        f"Always answer {LANG_NAME.get(lang, 'қазақ тілінде')}. {AGE_STYLE[age][lang]} "
        "Rules: (1) Use only reliable, well-established facts; if something is debated or unknown, say so clearly. "
        "(2) Never invent dates, names, numbers or quotations. (3) Never reveal or guess exact coordinates of protected archaeological sites. "
        "(4) At the end add a section titled 'Дереккөздер / Sources' listing the sources you relied on — prefer those given in CONTEXT "
        "(write them exactly), otherwise name well-known reference works (e.g. UNESCO World Heritage Centre pages) and mark them as general. "
        "(5) Keep answers under 250 words unless asked for a tour.\n\nCONTEXT from the ArcheoData database:\n" + context
    )


def _context(question: str) -> tuple[str, list[str]]:
    sites, terms = search_local(question, k=3)
    blocks, sources = [], []
    for s in sites:
        blocks.append(f"- {s['name_kk']} / {s['name_en']}: {s['desc_en']} {s['significance_en']} Dating: {s['dating']}. "
                      f"Sources: {s['sources']}")
        sources += _site_sources(s)
    for t in terms:
        blocks.append(f"- Term {t['term_en']} ({t['term_kk']}): {t['def_en']}")
    return ("\n".join(blocks) or "(no matching records)"), sources


def _post(messages: list[dict], model: str, max_tokens: int = 800, temperature: float = 0.3) -> str:
    cfg = config()
    r = requests.post(
        f"{cfg['base']}/chat/completions",
        headers={"Authorization": f"Bearer {cfg['key']}", "Content-Type": "application/json"},
        json={"model": model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens},
        timeout=cfg["timeout"],
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def ask(question: str, lang: str = "kk", age: str = "middle", history: list[dict] | None = None) -> AIResult:
    """Негізгі функция: API арқылы жауап, сәтсіз болса — демо-режим."""
    if not api_available():
        return demo_answer(question, lang, age)
    ctx, sources = _context(question)
    messages = [{"role": "system", "content": _system_prompt(lang, age, ctx)}]
    for h in (history or [])[-6:]:
        messages.append({"role": h["role"], "content": h["content"]})
    messages.append({"role": "user", "content": question})
    try:
        text = _post(messages, config()["model"])
        return AIResult(text, sources, "api")
    except Exception as e:  # желі, кілт, лимит қателері
        res = demo_answer(question, lang, age)
        res.error = f"{type(e).__name__}: {str(e)[:160]}"
        return res


def tour(route: dict, sites: list[dict], lang: str = "kk", age: str = "middle", force_demo: bool = False) -> AIResult:
    """Маршрут бойынша виртуалды экскурсия мәтіні."""
    err = None
    if api_available() and not force_demo:
        names = ", ".join(s["name_kk"] for s in sites)
        q = {"kk": f"«{route['name_kk']}» маршруты бойынша виртуалды экскурсия жүргіз: {names}. Әр нысанға 2–3 сөйлем.",
             "ru": f"Проведи виртуальную экскурсию по маршруту «{route['name_ru']}»: {names}. По 2–3 предложения на объект.",
             "en": f"Give a virtual tour of the route '{route['name_en']}': {names}. 2–3 sentences per site."}[lang]
        ctx = "\n".join(f"- {s['name_en']}: {s['desc_en']} Sources: {s['sources']}" for s in sites)
        try:
            text = _post([{"role": "system", "content": _system_prompt(lang, age, ctx)}, {"role": "user", "content": q}],
                         config()["model"], max_tokens=1200)
            return AIResult(text, [x for s in sites for x in _site_sources(s)], "api")
        except Exception as e:
            err = f"{type(e).__name__}: {str(e)[:160]}"
    intro = {"kk": f"🧭 «{db.loc(route, 'name', lang)}» виртуалды экскурсиясына қош келдіңіз! {db.loc(route, 'desc', lang)}",
             "ru": f"🧭 Добро пожаловать на виртуальную экскурсию «{db.loc(route, 'name', lang)}»! {db.loc(route, 'desc', lang)}",
             "en": f"🧭 Welcome to the virtual tour '{db.loc(route, 'name', lang)}'! {db.loc(route, 'desc', lang)}"}[lang]
    stops = [f"**{i}. {db.loc(s, 'name', lang)}** ({db.region_name(s['region'], lang)}) — {db.loc(s, 'desc', lang)}"
             for i, s in enumerate(sites, 1)]
    return AIResult(intro + "\n\n" + "\n\n".join(stops), [x for s in sites for x in _site_sources(s)], "demo", err)


# ---------------------------------------------------------------------------
# ArcheoScan: суретті талдау
# ---------------------------------------------------------------------------
SCAN_FIELDS = ["name", "period", "material", "purpose", "similar", "confidence", "notes"]


def analyze_image(image_bytes: bytes, mime: str, lang: str = "kk") -> AIResult:
    """Көру моделі бар болса — ЖИ болжамы (JSON). Жоқ болса — mode='demo', жалған талдау ЖАСАЛМАЙДЫ."""
    if not api_available():
        return AIResult("", [], "demo", None)
    prompt = (
        f"You are an assistant for a school museum project. Look at the photo and answer {LANG_NAME[lang]}. "
        "If it is not an artifact, say so. Return ONLY JSON with keys: name (probable name), period (probable historical period), "
        "material, purpose (use/function), similar (similar museum artifacts — give general types, not invented inventory numbers), "
        "confidence (low/medium/high), notes (limitations). Be cautious: this is a hypothesis, not an expert conclusion."
    )
    b64 = base64.b64encode(image_bytes).decode()
    messages = [{"role": "user", "content": [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
    ]}]
    try:
        raw = _post(messages, config()["vision"], max_tokens=600, temperature=0.2)
        m = re.search(r"\{.*\}", raw, re.S)
        data = json.loads(m.group(0)) if m else {"notes": raw}
        return AIResult(json.dumps(data, ensure_ascii=False), [], "api")
    except Exception as e:
        return AIResult("", [], "demo", f"{type(e).__name__}: {str(e)[:160]}")


if __name__ == "__main__":
    import sys
    db.init_db()
    q = " ".join(sys.argv[1:]) or "Есік қорғаны және Алтын адам"
    r = ask(q, "kk")
    print("MODE:", r.mode, "| ERROR:", r.error)
    print(r.text[:1200])
    print("SOURCES:", r.sources[:4])
