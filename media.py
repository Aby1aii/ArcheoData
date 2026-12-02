# -*- coding: utf-8 -*-
"""
ArcheoData — медиа модулі:
  * нысандарға арналған иллюстрациялар (PIL арқылы құрылады, фото емес деп белгіленеді);
  * QR-код, PDF цифрлық паспорт;
  * дыбыс эффектілері (WAV, numpy арқылы синтезделеді — интернет қажет емес);
  * Three.js 3D сахналары, Model Viewer (GLB/GLTF), аудиогид (Web Speech API), Before/After слайдері, Hero баннер.
"""
from __future__ import annotations

import base64
import io
import json
import math
import random
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
import qrcode
from PIL import Image, ImageDraw, ImageFont

import vendor

BASE_DIR = Path(__file__).resolve().parent
GEN_DIR = BASE_DIR / "assets" / "generated"
UPLOAD_DIR = BASE_DIR / "assets" / "uploads"
MODELS_DIR = BASE_DIR / "models"
FONT = BASE_DIR / "assets" / "fonts" / "DejaVuSans.ttf"
FONT_B = BASE_DIR / "assets" / "fonts" / "DejaVuSans-Bold.ttf"
for d in (GEN_DIR, UPLOAD_DIR, MODELS_DIR):
    d.mkdir(parents=True, exist_ok=True)

TYPE_TO_KIND = {"mausoleum": "mausoleum", "city": "city", "settlement": "settlement", "kurgan": "kurgan",
                "petroglyph": "petroglyph", "palace": "palace", "necropolis": "necropolis"}

GOLD = (212, 175, 90)


def _font(size: int, bold: bool = False):
    try:
        return ImageFont.truetype(str(FONT_B if bold else FONT), size)
    except OSError:
        return ImageFont.load_default()


# ---------------------------------------------------------------------------
# Иллюстрациялар
# ---------------------------------------------------------------------------
def _gradient(w, h, top, bottom):
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for i in range(3):
        arr[:, :, i] = np.linspace(top[i], bottom[i], h)[:, None]
    return Image.fromarray(arr)


def _draw_ornament_band(d: ImageDraw.ImageDraw, w: int, y: int, color=GOLD):
    step = 28
    for x in range(0, w + step, step):
        d.arc([x - 10, y - 10, x + 2, y + 2], 180, 360, fill=color, width=2)
        d.arc([x + 2, y - 10, x + 14, y + 2], 180, 360, fill=color, width=2)
        d.line([x + 2, y - 4, x + 2, y + 6], fill=color, width=2)


def site_illustration(site: dict, force: bool = False) -> Path:
    """Нысан түріне қарай стильдендірілген иллюстрация жасайды (бір рет, кэшке сақталады)."""
    path = GEN_DIR / f"{site['slug']}.jpg"
    if path.exists() and not force:
        return path
    rnd = random.Random(site["slug"])
    W, H = 640, 400
    img = _gradient(W, H, (14, 40, 33), (176, 128, 64))
    d = ImageDraw.Draw(img, "RGBA")
    # күн мен жұлдыздар
    sx = rnd.randint(380, 560)
    d.ellipse([sx - 46, 70, sx + 46, 162], fill=(240, 213, 140, 230))
    for _ in range(40):
        x, y = rnd.randint(0, W), rnd.randint(0, 150)
        d.point((x, y), fill=(255, 240, 200, 160))
    # таулар
    pts = [(0, 270)] + [(x, 230 - rnd.randint(0, 70)) for x in range(0, W + 80, 80)] + [(W, 270)]
    d.polygon(pts + [(W, H), (0, H)], fill=(40, 62, 50, 200))
    ground_y = 300
    d.rectangle([0, ground_y, W, H], fill=(196, 162, 108))
    for _ in range(60):
        x, y = rnd.randint(0, W), rnd.randint(ground_y, H)
        d.line([x, y, x + rnd.randint(4, 14), y], fill=(160, 126, 78, 120), width=1)
    dark = (58, 38, 24)
    brick = (150, 98, 58)
    t = site["type"]
    cx = W // 2 - 40
    if t == "mausoleum":
        d.rectangle([cx - 90, 190, cx + 90, ground_y], fill=brick)
        d.rectangle([cx - 110, 170, cx - 40, ground_y], fill=(170, 112, 66))
        d.polygon([(cx - 95, ground_y), (cx - 95, 225), (cx - 75, 200), (cx - 55, 225), (cx - 55, ground_y)], fill=dark)
        d.rectangle([cx - 10, 160, cx + 80, 192], fill=(160, 104, 60))
        if site["slug"] == "abat_baitak":
            d.polygon([(cx - 5, 162), (cx + 35, 90), (cx + 75, 162)], fill=(120, 80, 48))
        else:
            d.pieslice([cx - 12, 100, cx + 82, 222], 180, 360, fill=(64, 150, 160))
        for yy in range(200, ground_y, 14):
            d.line([cx - 90, yy, cx + 90, yy], fill=(120, 76, 44, 120))
    elif t == "city":
        d.polygon([(40, ground_y), (120, 230), (520, 225), (600, ground_y)], fill=(170, 130, 80))
        for x in range(120, 520, 26):
            d.rectangle([x, 212, x + 14, 232], fill=(150, 110, 66))
        for x in (120, 250, 380, 505):
            d.rectangle([x - 12, 195, x + 14, 240], fill=(140, 100, 60))
        d.rectangle([300, 240, 330, ground_y], fill=dark)
    elif t == "settlement":
        for i in range(6):
            x = 90 + i * 85
            d.pieslice([x - 40, ground_y - 32, x + 40, ground_y + 32], 180, 360, fill=(120, 90, 56))
            d.line([x, ground_y - 32, x, ground_y - 60], fill=dark, width=3)
        for i in range(3):  # жылқы сұлбасы
            x = 160 + i * 140
            d.ellipse([x, 318, x + 46, 340], fill=dark)
            d.line([x + 40, 322, x + 56, 304], fill=dark, width=6)
            for lx in (x + 6, x + 14, x + 32, x + 40):
                d.line([lx, 336, lx, 360], fill=dark, width=3)
    elif t == "kurgan":
        for i, (x, r) in enumerate([(140, 70), (320, 110), (500, 60)]):
            d.pieslice([x - r, ground_y - r * 0.6, x + r, ground_y + r * 0.6], 180, 360, fill=(140, 120, 70))
            for a in range(0, 180, 18):
                rx = x + math.cos(math.radians(180 + a)) * (r + 8)
                ry = ground_y + math.sin(math.radians(180 + a)) * (r * 0.6 + 6)
                d.ellipse([rx - 4, ry - 3, rx + 4, ry + 3], fill=(110, 100, 90))
    elif t == "petroglyph":
        d.polygon([(70, ground_y), (120, 150), (300, 120), (480, 160), (560, ground_y)], fill=(92, 60, 42))
        col = (230, 200, 150)
        for x, y in [(200, 200), (320, 185), (430, 215)]:
            d.ellipse([x - 16, y - 16, x + 16, y + 16], outline=col, width=3)
            for a in range(0, 360, 30):
                d.line([x + math.cos(math.radians(a)) * 18, y + math.sin(math.radians(a)) * 18,
                        x + math.cos(math.radians(a)) * 28, y + math.sin(math.radians(a)) * 28], fill=col, width=2)
            d.line([x, y + 16, x, y + 55], fill=col, width=3)
            d.line([x - 18, y + 30, x + 18, y + 30], fill=col, width=3)
            d.line([x, y + 55, x - 12, y + 78], fill=col, width=3)
            d.line([x, y + 55, x + 12, y + 78], fill=col, width=3)
    elif t == "palace":
        for row in range(4):
            for col in range(9):
                x0 = 130 + col * 42 + (row % 2) * 12
                y0 = 300 - (row + 1) * 26
                d.rectangle([x0, y0, x0 + 40, y0 + 24], fill=(150 + rnd.randint(-15, 15), 70, 50), outline=(90, 40, 30))
        d.rectangle([300, 222, 336, 300], fill=dark)
    else:  # necropolis
        for i in range(5):
            x = 100 + i * 100
            hgt = rnd.randint(40, 80)
            d.rectangle([x - 22, ground_y - hgt, x + 22, ground_y], fill=(210, 200, 185) if i == 2 else brick)
            if i % 2 == 0:
                d.pieslice([x - 24, ground_y - hgt - 24, x + 24, ground_y - hgt + 24], 180, 360, fill=(230, 225, 210) if i == 2 else (130, 90, 54))
            d.rectangle([x + 32, ground_y - 30, x + 38, ground_y], fill=dark)
    _draw_ornament_band(d, W, 18)
    _draw_ornament_band(d, W, H - 8)
    d.rectangle([0, H - 40, W, H - 18], fill=(10, 30, 24, 170))
    d.text((12, H - 38), "ArcheoData · ИЛЛЮСТРАЦИЯ (фото емес) / ILLUSTRATION (not a photo)", fill=(240, 213, 140), font=_font(13))
    img.save(path, "JPEG", quality=84)
    return path


@lru_cache(maxsize=256)
def _b64_cached(path: str, mtime: float, max_w: int) -> str:
    im = Image.open(path).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80)
    return base64.b64encode(buf.getvalue()).decode()


def image_b64(path: str | Path, max_w: int = 480) -> str:
    p = Path(path)
    return _b64_cached(str(p), p.stat().st_mtime, max_w)


def main_image(site: dict, photos: list[dict] | None = None) -> Path:
    """Бірінші жүктелген фото, әйтпесе иллюстрация."""
    if site.get("image_path") and (BASE_DIR / site["image_path"]).exists():
        return BASE_DIR / site["image_path"]
    for ph in photos or []:
        if (BASE_DIR / ph["path"]).exists():
            return BASE_DIR / ph["path"]
    return site_illustration(site)


def is_illustration(path: Path) -> bool:
    return GEN_DIR in Path(path).parents


# ---------------------------------------------------------------------------
# QR және PDF
# ---------------------------------------------------------------------------
def qr_png(data: str, box: int = 8) -> bytes:
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=box, border=2)
    q.add_data(data)
    q.make(fit=True)
    img = q.make_image(fill_color="#0f2a22", back_color="#fbf5e6").convert("RGB")
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def passport_pdf(site: dict, lang: str, url: str, region: str, type_name: str, periods: str, image: Path) -> bytes:
    from fpdf import FPDF

    L = {
        "kk": ("ЦИФРЛЫҚ ПАСПОРТ", "Облыс / орналасуы", "Нысан түрі", "Тарихи кезең", "Даталау", "Тарихи сипаттамасы",
               "Мәдени маңызы", "Пайдаланылған дереккөздер", "QR-кодты сканерлеп, онлайн паспортты ашыңыз",
               "Координаттар жарияланбайды (қорғау мақсатында).", "Иллюстрация, фото емес"),
        "ru": ("ЦИФРОВОЙ ПАСПОРТ", "Область / расположение", "Тип объекта", "Исторический период", "Датировка", "Историческое описание",
               "Культурное значение", "Источники", "Отсканируйте QR-код, чтобы открыть онлайн-паспорт",
               "Координаты не публикуются (в целях охраны).", "Иллюстрация, не фото"),
        "en": ("DIGITAL PASSPORT", "Region / location", "Site type", "Historical period", "Dating", "Historical description",
               "Cultural significance", "Sources", "Scan the QR code to open the online passport",
               "Coordinates are not published (for protection).", "Illustration, not a photo"),
    }[lang if lang in ("kk", "ru", "en") else "kk"]

    def loc(f):
        return site.get(f"{f}_{lang}") or site.get(f"{f}_kk") or ""

    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(True, margin=16)
    pdf.add_font("DejaVu", "", str(FONT))
    pdf.add_font("DejaVu", "B", str(FONT_B))
    pdf.add_page()
    pdf.set_fill_color(15, 42, 34)
    pdf.rect(0, 0, 210, 34, "F")
    pdf.set_text_color(240, 213, 140)
    pdf.set_font("DejaVu", "B", 20)
    pdf.set_xy(12, 8)
    pdf.cell(0, 10, "ArcheoData")
    pdf.set_font("DejaVu", "", 10)
    pdf.set_xy(12, 19)
    pdf.cell(0, 6, L[0] + " · «Өткенді таны. Болашаққа сақта!»")
    pdf.set_text_color(30, 30, 30)
    pdf.set_xy(12, 40)
    pdf.set_font("DejaVu", "B", 17)
    pdf.multi_cell(130, 8, loc("name"))
    y_top = 40
    qr_buf = io.BytesIO(qr_png(url, box=6))
    pdf.image(qr_buf, x=160, y=y_top, w=38)
    pdf.set_font("DejaVu", "", 7)
    pdf.set_xy(152, y_top + 39)
    pdf.multi_cell(54, 3.5, L[8], align="C")
    pdf.set_y(max(pdf.get_y(), 62) + 2)
    try:
        pdf.image(str(image), x=12, w=120)
        if is_illustration(image):
            pdf.set_font("DejaVu", "", 7)
            pdf.cell(0, 4, L[10], new_x="LMARGIN", new_y="NEXT")
    except Exception:
        pass
    pdf.ln(2)
    pdf.set_font("DejaVu", "", 10)
    for label, val in ((L[1], f"{region}; {site.get('district') or ''}"), (L[2], type_name), (L[3], periods), (L[4], site.get("dating") or "")):
        pdf.set_font("DejaVu", "B", 10)
        pdf.cell(48, 6, label + ":")
        pdf.set_font("DejaVu", "", 10)
        pdf.multi_cell(0, 6, val, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("DejaVu", "", 8)
    pdf.set_text_color(120, 60, 40)
    pdf.multi_cell(0, 5, L[9], new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(30, 30, 30)
    for title, text in ((L[5], loc("desc")), (L[6], loc("significance")), (L[7], site.get("sources") or "")):
        pdf.ln(2)
        pdf.set_font("DejaVu", "B", 12)
        pdf.set_text_color(120, 90, 30)
        pdf.cell(0, 7, title, new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(30, 30, 30)
        pdf.set_font("DejaVu", "", 9.5 if title != L[7] else 8)
        pdf.multi_cell(0, 5, text, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.set_font("DejaVu", "", 7)
    pdf.set_text_color(110, 110, 110)
    pdf.multi_cell(0, 4, f"URL: {url}\nArcheoData · Сарабек Берік, Жалғасбай Мади · Ақтөбе облыстық мамандандырылған лицей-интернаты")
    return bytes(pdf.output())


# ---------------------------------------------------------------------------
# Дыбыс эффектілері (синтез)
# ---------------------------------------------------------------------------
@lru_cache(maxsize=16)
def sound_wav(kind: str) -> bytes:
    sr = 22050

    def tone(freq, dur, vol=0.35):
        t = np.linspace(0, dur, int(sr * dur), False)
        env = np.minimum(1, np.linspace(0, 12, t.size)) * np.exp(-3 * t / dur)
        return vol * env * np.sin(2 * np.pi * freq * t)

    if kind == "ok":
        sig = np.concatenate([tone(660, .12), tone(880, .18)])
    elif kind == "fail":
        sig = np.concatenate([tone(300, .15), tone(220, .25)])
    elif kind == "dig":
        n = int(sr * .18)
        sig = 0.3 * np.random.default_rng(1).uniform(-1, 1, n) * np.exp(-np.linspace(0, 6, n))
    elif kind == "find":
        sig = np.concatenate([tone(523, .1), tone(659, .1), tone(784, .2)])
    else:  # win
        sig = np.concatenate([tone(f, .13) for f in (523, 659, 784, 1046)] + [tone(1046, .35)])
    pcm = (np.clip(sig, -1, 1) * 32767).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return buf.getvalue()


def play_sound(kind: str) -> None:
    """Дыбысты бүйір панелінде (жасырын) ойнатады — басты беттің пайдаланушы әрекетіне байланысты autoplay жұмыс істейді."""
    import streamlit as st
    if not st.session_state.get("sound", True):
        return
    st.markdown("<style>[data-testid='stSidebar'] [data-testid='stAudio']{height:0;overflow:hidden;opacity:0}</style>",
                unsafe_allow_html=True)
    st.sidebar.audio(sound_wav(kind), format="audio/wav", autoplay=True)


# ---------------------------------------------------------------------------
# Пазл суреті
# ---------------------------------------------------------------------------
@lru_cache(maxsize=4)
def puzzle_image(kind: str = "vessel", size: int = 360) -> Image.Image:
    img = _gradient(size, size, (20, 52, 42), (120, 88, 50))
    d = ImageDraw.Draw(img, "RGBA")
    c = size // 2
    if kind == "vessel":
        prof = [(0.10, 0.12), (0.14, 0.18), (0.11, 0.30), (0.26, 0.45), (0.33, 0.60), (0.28, 0.80), (0.15, 0.90)]
        left = [(c - p[0] * size, p[1] * size) for p in prof]
        right = [(c + p[0] * size, p[1] * size) for p in reversed(prof)]
        d.polygon(left + right, fill=(176, 106, 60))
        for k, yy in enumerate((0.48, 0.56, 0.66)):
            y = yy * size
            w = 0.30 * size
            pts = [(c - w + i * (2 * w / 12), y + (8 if i % 2 else -8)) for i in range(13)]
            d.line(pts, fill=(60, 30, 18), width=4)
        d.arc([c + 0.20 * size, 0.28 * size, c + 0.40 * size, 0.55 * size], 280, 80, fill=(150, 90, 50), width=10)
    else:  # кесене
        d.rectangle([c - 110, 170, c + 110, 320], fill=(150, 98, 58))
        d.pieslice([c - 70, 80, c + 70, 230], 180, 360, fill=(64, 150, 160))
        d.rectangle([c - 30, 230, c + 30, 320], fill=(58, 38, 24))
    for x in range(0, size, size // 6):
        d.line([x, 0, x, 6], fill=GOLD)
    d.text((10, size - 22), "ArcheoData", fill=(240, 213, 140), font=_font(14, True))
    return img


def split_image(img: Image.Image, n: int) -> list[bytes]:
    w = img.width // n
    out = []
    for r in range(n):
        for c in range(n):
            tile = img.crop((c * w, r * w, (c + 1) * w, (r + 1) * w))
            buf = io.BytesIO()
            tile.save(buf, "PNG")
            out.append(buf.getvalue())
    return out


# ---------------------------------------------------------------------------
# Three.js 3D сахнасы
# ---------------------------------------------------------------------------
_THREE_TEMPLATE = r"""
<div id="wrap" style="position:relative;width:100%;height:__H__px;border-radius:16px;overflow:hidden;
     background:radial-gradient(circle at 50% 30%, #1d4a3d, #07140f);font-family:Inter,sans-serif">
  <div id="msg" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:#f0d58c;text-align:center;padding:20px">__LOADING__</div>
  <div style="position:absolute;left:12px;top:10px;padding:4px 10px;border-radius:8px;background:rgba(180,60,40,.25);
       color:#f3b39f;border:1px solid rgba(231,152,127,.5);font-size:12px;z-index:3">__BADGE__</div>
  <div style="position:absolute;right:10px;bottom:10px;z-index:3;display:flex;gap:6px">
    <button id="rot" style="background:rgba(212,175,90,.2);color:#f0d58c;border:1px solid #d4af5a;border-radius:8px;padding:4px 10px;cursor:pointer">⟳ 360°</button>
    <button id="rst" style="background:rgba(212,175,90,.2);color:#f0d58c;border:1px solid #d4af5a;border-radius:8px;padding:4px 10px;cursor:pointer">⌂</button>
  </div>
  <div style="position:absolute;left:12px;bottom:10px;color:#bfb294;font-size:11px;z-index:3">__HINT__</div>
</div>
<script type="importmap">{"imports":{"three":"__THREE_URL__","three/addons/":"__ADDONS_URL__"}}</script>
<script>setTimeout(()=>{ if(!window.__threeOK){ document.getElementById('msg').innerHTML='__OFFLINE__'; } }, 9000);</script>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
window.__threeOK = true;
const KIND = '__KIND__';
const wrap = document.getElementById('wrap'); document.getElementById('msg').style.display='none';
const W = wrap.clientWidth, H = __H__;
const renderer = new THREE.WebGLRenderer({antialias:true, alpha:true});
renderer.setPixelRatio(Math.min(2, window.devicePixelRatio)); renderer.setSize(W, H);
renderer.shadowMap.enabled = true; wrap.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(45, W/H, 0.1, 200); camera.position.set(4.2, 3, 5.2);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true; controls.autoRotate = true; controls.autoRotateSpeed = 1.6; controls.target.set(0, 1, 0);
controls.minDistance = 1.5; controls.maxDistance = 18;
scene.add(new THREE.HemisphereLight(0xfff4d6, 0x1a2f28, 0.9));
const sun = new THREE.DirectionalLight(0xffe2a8, 1.6); sun.position.set(5, 8, 4); sun.castShadow = true; scene.add(sun);
const ground = new THREE.Mesh(new THREE.CircleGeometry(7, 64), new THREE.MeshStandardMaterial({color:0x8c6a42, roughness:1}));
ground.rotation.x = -Math.PI/2; ground.receiveShadow = true; scene.add(ground);
const ring = new THREE.Mesh(new THREE.RingGeometry(6.6, 7, 64), new THREE.MeshBasicMaterial({color:0xd4af5a, side:THREE.DoubleSide}));
ring.rotation.x = -Math.PI/2; ring.position.y = 0.01; scene.add(ring);

function canvasTex(draw, w=512, h=512){ const c=document.createElement('canvas'); c.width=w; c.height=h; const g=c.getContext('2d'); draw(g,w,h);
  const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; return t; }
function mat(color, opts={}){ return new THREE.MeshStandardMaterial(Object.assign({color, roughness:.75, metalness:0}, opts)); }
function add(m, x=0,y=0,z=0){ m.position.set(x,y,z); m.castShadow=true; m.receiveShadow=true; scene.add(m); return m; }
function lathe(profile, material){ return new THREE.Mesh(new THREE.LatheGeometry(profile.map(p=>new THREE.Vector2(p[0],p[1])), 64), material); }
const ornament = canvasTex((g,w,h)=>{ g.fillStyle='#b06a3c'; g.fillRect(0,0,w,h); g.strokeStyle='#3c1e12'; g.lineWidth=10;
  for(const y of [190,250,320]){ g.beginPath(); for(let i=0;i<=16;i++){ g.lineTo(i*w/16, y+(i%2?18:-18)); } g.stroke(); }
  g.lineWidth=6; for(let i=0;i<8;i++){ const x=i*w/8+32; g.beginPath(); g.arc(x,400,18,Math.PI,0); g.stroke(); } });

function build(kind){
  if(kind==='vase'){ add(lathe([[0,0],[.45,0],[.55,.15],[.85,.7],[.95,1.2],[.75,1.8],[.38,2.2],[.32,2.55],[.42,2.7],[.38,2.75]], mat(0xffffff,{map:ornament, side:THREE.DoubleSide})));
    const h=new THREE.Mesh(new THREE.TorusGeometry(.38,.07,16,40,Math.PI*1.2), mat(0xa8603a)); h.rotation.z=-1.2; add(h,.72,2.0,0); }
  else if(kind==='cauldron'){ const b=mat(0xb07a3a,{metalness:.8, roughness:.35});
    add(lathe([[0,1.0],[.9,1.05],[1.25,1.5],[1.35,2.1],[1.3,2.4],[1.38,2.45]], new THREE.MeshStandardMaterial({color:0xb07a3a,metalness:.8,roughness:.35,side:THREE.DoubleSide})));
    add(new THREE.Mesh(new THREE.CylinderGeometry(.35,.75,1.05,32,1,true), b),0,.52,0);
    for(const s of [-1,1]){ const h=new THREE.Mesh(new THREE.TorusGeometry(.28,.06,12,30), b); h.rotation.y=Math.PI/2; add(h,s*1.38,2.62,0); } }
  else if(kind==='gold'){ const g=mat(0xd4a017,{metalness:1, roughness:.22});
    const t=new THREE.Mesh(new THREE.TorusGeometry(1.2,.13,24,120,Math.PI*1.7), g); t.rotation.x=Math.PI/2; t.rotation.z=Math.PI*0.65; add(t,0,1.3,0);
    for(const a of [Math.PI*0.65, Math.PI*0.65+Math.PI*1.7]){ const hd=new THREE.Mesh(new THREE.ConeGeometry(.2,.5,16), g);
      hd.rotation.z=Math.PI/2; add(hd, Math.cos(a)*1.2, 1.3, -Math.sin(a)*1.2); }
    for(let i=0;i<9;i++){ const a=Math.PI*0.8+i*0.17; const p=new THREE.Mesh(new THREE.OctahedronGeometry(.12), g); add(p, Math.cos(a)*1.45, 1.3, -Math.sin(a)*1.45); } }
  else if(kind==='coin'){ const face=canvasTex((g,w,h)=>{ g.fillStyle='#b8733d'; g.fillRect(0,0,w,h); g.strokeStyle='#5a3218'; g.lineWidth=14;
      g.beginPath(); g.arc(w/2,h/2,220,0,7); g.stroke(); g.lineWidth=8; g.beginPath(); g.arc(w/2,h/2,150,0,7); g.stroke();
      g.fillStyle='#5a3218'; g.font='bold 54px serif'; g.textAlign='center'; g.fillText('✦ ✦ ✦',w/2,h/2+18);
      for(let i=0;i<24;i++){ const a=i/24*6.283; g.fillRect(w/2+Math.cos(a)*185-5,h/2+Math.sin(a)*185-5,10,10);} });
    const c=new THREE.Mesh(new THREE.CylinderGeometry(1.1,1.1,.14,64), [mat(0x9a5f30,{metalness:.7,roughness:.4}), mat(0xffffff,{map:face,metalness:.5,roughness:.45}), mat(0xffffff,{map:face,metalness:.5,roughness:.45})]);
    c.rotation.x=Math.PI/2; add(c,0,1.3,0); }
  else if(kind==='stone' || kind==='petroglyph'){ const pt=canvasTex((g,w,h)=>{ g.fillStyle='#6e4a34'; g.fillRect(0,0,w,h);
      for(let i=0;i<900;i++){ g.fillStyle='rgba(0,0,0,'+Math.random()*.2+')'; g.fillRect(Math.random()*w,Math.random()*h,3,3);}
      g.strokeStyle='#e8d0a0'; g.lineWidth=7; const x=w/2,y=170; g.beginPath(); g.arc(x,y,40,0,7); g.stroke();
      for(let a=0;a<12;a++){ const r=a/12*6.283; g.beginPath(); g.moveTo(x+Math.cos(r)*48,y+Math.sin(r)*48); g.lineTo(x+Math.cos(r)*70,y+Math.sin(r)*70); g.stroke(); }
      g.beginPath(); g.moveTo(x,y+40); g.lineTo(x,y+170); g.moveTo(x-55,y+90); g.lineTo(x+55,y+90); g.moveTo(x,y+170); g.lineTo(x-35,y+240); g.moveTo(x,y+170); g.lineTo(x+35,y+240); g.stroke(); });
    const n = kind==='stone'?1:4;
    for(let i=0;i<n;i++){ const geo=new THREE.BoxGeometry(2.2,2.4,.6,6,6,2); const p=geo.attributes.position;
      for(let k=0;k<p.count;k++){ if(p.getZ(k)<0) p.setZ(k,p.getZ(k)-Math.random()*.3); p.setX(k,p.getX(k)*(1+Math.random()*.04)); }
      geo.computeVertexNormals(); const m=new THREE.Mesh(geo, mat(0xffffff,{map:pt})); m.rotation.y = (i-1.5)*0.5; add(m,(i-(n-1)/2)*2.4,1.2,-Math.abs(i-(n-1)/2)*.8); } }
  else if(kind==='stele'){ const face=canvasTex((g,w,h)=>{ g.fillStyle='#8c8478'; g.fillRect(0,0,w,h); g.strokeStyle='#3d3a35'; g.lineWidth=8;
      g.beginPath(); g.ellipse(w/2,150,90,110,0,0,7); g.stroke(); g.beginPath(); g.moveTo(w/2-45,130); g.lineTo(w/2-15,135); g.moveTo(w/2+15,135); g.lineTo(w/2+45,130);
      g.moveTo(w/2,140); g.lineTo(w/2,190); g.moveTo(w/2-50,215); g.quadraticCurveTo(w/2,240,w/2+50,215); g.stroke();
      g.beginPath(); g.moveTo(w/2-120,330); g.lineTo(w/2+40,360); g.lineTo(w/2+40,440); g.stroke(); });
    const s=new THREE.Mesh(new THREE.BoxGeometry(1,3,.45), [mat(0x8c8478),mat(0x8c8478),mat(0x8c8478),mat(0x8c8478),mat(0xffffff,{map:face}),mat(0x8c8478)]); add(s,0,1.5,0);
    const top=new THREE.Mesh(new THREE.SphereGeometry(.5,32,16,0,Math.PI*2,0,Math.PI/2), mat(0x8c8478)); top.scale.z=.45; add(top,0,3,0); }
  else if(kind==='tool'){ const g=new THREE.OctahedronGeometry(1,1); g.scale(.55,1.4,.18); const p=g.attributes.position;
    for(let k=0;k<p.count;k++){ p.setZ(k,p.getZ(k)+(Math.random()-.5)*.06); } g.computeVertexNormals();
    const m=new THREE.Mesh(g, mat(0x7d8a8c,{roughness:.4, flatShading:true})); m.rotation.z=.3; add(m,0,1.5,0); }
  else if(kind==='mausoleum'){ const brick=canvasTex((g,w,h)=>{ g.fillStyle='#a8703f'; g.fillRect(0,0,w,h); g.strokeStyle='#6e4526'; g.lineWidth=3;
      for(let y=0;y<h;y+=24){ g.beginPath(); g.moveTo(0,y); g.lineTo(w,y); g.stroke(); for(let x=(y/24%2)*24;x<w;x+=48){ g.beginPath(); g.moveTo(x,y); g.lineTo(x,y+24); g.stroke(); } }
      g.strokeStyle='#2f7f8a'; g.lineWidth=10; g.strokeRect(20,20,w-40,h-40); });
    add(new THREE.Mesh(new THREE.BoxGeometry(2.6,2,2.6), mat(0xffffff,{map:brick})),0,1,0);
    add(new THREE.Mesh(new THREE.BoxGeometry(2.0,3,0.6), mat(0xffffff,{map:brick})),0,1.5,1.5);
    const arch=new THREE.Mesh(new THREE.BoxGeometry(0.9,1.8,0.2), mat(0x2b1b10)); add(arch,0,.9,1.81);
    add(new THREE.Mesh(new THREE.CylinderGeometry(1.0,1.1,.5,32), mat(0xffffff,{map:brick})),0,2.25,0);
    add(new THREE.Mesh(new THREE.SphereGeometry(1.0,48,24,0,Math.PI*2,0,Math.PI/2), mat(0x3aa0a8,{metalness:.25, roughness:.35})),0,2.5,0);
    for(const s of [-1,1]){ add(new THREE.Mesh(new THREE.CylinderGeometry(.18,.22,3.2,16), mat(0xffffff,{map:brick})), s*1.1,1.6,1.65); } }
  else if(kind==='city'){ const wall=mat(0xb48a58);
    for(let i=0;i<4;i++){ const w=new THREE.Mesh(new THREE.BoxGeometry(6,1,.4), wall); w.rotation.y=i*Math.PI/2; add(w, [0,3,0,-3][i],.5,[3,0,-3,0][i]); }
    for(const x of [-3,3]) for(const z of [-3,3]) add(new THREE.Mesh(new THREE.CylinderGeometry(.45,.55,1.6,16), mat(0xa07a48)),x,.8,z);
    for(let i=0;i<10;i++){ add(new THREE.Mesh(new THREE.BoxGeometry(.7+Math.random()*.6,.4+Math.random()*.6,.7+Math.random()*.6), mat(0x9b7650)),(Math.random()-.5)*4.5,.3,(Math.random()-.5)*4.5); }
    add(new THREE.Mesh(new THREE.ConeGeometry(1.2,1.4,24), mat(0x8f6c44)),0,.7,0); }
  else if(kind==='kurgan'){ [[0,0,2.2],[3,-1.5,1.2],[-3,1,1.0]].forEach(([x,z,r])=>{ const k=new THREE.Mesh(new THREE.SphereGeometry(r,40,20,0,Math.PI*2,0,Math.PI/2), mat(0x8a7a48)); k.scale.y=.45; add(k,x,0,z);
      for(let a=0;a<20;a++){ const t=a/20*6.283; add(new THREE.Mesh(new THREE.DodecahedronGeometry(.12), mat(0x777066)), x+Math.cos(t)*(r+.3),.08,z+Math.sin(t)*(r+.3)); } }); }
  else if(kind==='settlement'){ for(let i=0;i<7;i++){ const a=i/7*6.283; const h=new THREE.Mesh(new THREE.SphereGeometry(.8,24,12,0,Math.PI*2,0,Math.PI/2), mat(0x7a5a38)); h.scale.y=.6;
      add(h,Math.cos(a)*3,0,Math.sin(a)*3); add(new THREE.Mesh(new THREE.CylinderGeometry(.05,.05,1.2), mat(0x3a2616)),Math.cos(a)*3,.9,Math.sin(a)*3); }
    add(new THREE.Mesh(new THREE.CylinderGeometry(.6,.6,.15,24), mat(0x40302a)),0,.08,0); }
  else if(kind==='palace'){ const st=mat(0x9a4a36,{roughness:.9});
    for(let r=0;r<4;r++) for(let c=0;c<4;c++){ if(r>0&&r<3&&c>0&&c<3) continue; const b=new THREE.Mesh(new THREE.BoxGeometry(1.2,1.4,1.2), st); add(b,(c-1.5)*1.3,.7,(r-1.5)*1.3); }
    for(let i=0;i<30;i++){ add(new THREE.Mesh(new THREE.BoxGeometry(.5,.3,.35), st),(Math.random()-.5)*6,.15,(Math.random()-.5)*6); } }
  else { for(let i=0;i<6;i++){ const x=(i%3-1)*1.8, z=(Math.floor(i/3)-.5)*2.2; const h=.6+Math.random()*1.2;
      add(new THREE.Mesh(new THREE.BoxGeometry(.9,h,.9), mat(i==1?0xeae4d6:0xa8703f)),x,h/2,z);
      if(i%2==0) add(new THREE.Mesh(new THREE.SphereGeometry(.45,24,12,0,Math.PI*2,0,Math.PI/2), mat(i==1?0xffffff:0x8a5a34)),x,h,z);
      add(new THREE.Mesh(new THREE.BoxGeometry(.12,.7,.08), mat(0x5a5048)),x+.7,.35,z); } }
}
build(KIND);
document.getElementById('rot').onclick=()=>{ controls.autoRotate=!controls.autoRotate; };
document.getElementById('rst').onclick=()=>{ camera.position.set(4.2,3,5.2); controls.target.set(0,1,0); };
(function loop(){ requestAnimationFrame(loop); controls.update(); renderer.render(scene,camera); })();
</script>
"""


def three_html(kind: str, lang: str = "kk", height: int = 420) -> str:
    T = {
        "kk": ("3D модель жүктелуде…", "Демонстрациялық 3D реконструкция · тарихи түпнұсқа емес",
               "Тінтуірмен айналдыру · дөңгелекпен үлкейту", "3D кітапханасы (Three.js) жүктелмеді. static/vendor папкасын немесе интернет байланысын тексеріңіз."),
        "ru": ("Загрузка 3D-модели…", "Демонстрационная 3D-реконструкция · не исторический оригинал",
               "Вращение мышью · колесо — масштаб", "Библиотека Three.js не загрузилась. Проверьте папку static/vendor или интернет."),
        "en": ("Loading 3D model…", "Demo 3D reconstruction · not a historical original",
               "Drag to rotate · scroll to zoom", "Three.js could not be loaded. Check the static/vendor folder or your internet connection."),
    }[lang]
    core, addons = vendor.three_urls()
    return (_THREE_TEMPLATE.replace("__THREE_URL__", core).replace("__ADDONS_URL__", addons).replace("__H__", str(height)).replace("__KIND__", kind).replace("__LOADING__", T[0])
            .replace("__BADGE__", T[1]).replace("__HINT__", T[2]).replace("__OFFLINE__", T[3]))


def model_viewer_html(model_bytes: bytes, name: str, lang: str = "kk", height: int = 440) -> str:
    mime = "model/gltf+json" if name.lower().endswith(".gltf") else "model/gltf-binary"
    b64 = base64.b64encode(model_bytes).decode()
    off = {"kk": "Model Viewer жүктелмеді — static/vendor немесе интернетті тексеріңіз.", "ru": "Model Viewer не загрузился — проверьте интернет.",
           "en": "Model Viewer failed to load — check your internet."}[lang]
    hint = {"kk": "Жүктелген 3D модель", "ru": "Загруженная 3D-модель", "en": "Uploaded 3D model"}[lang]
    return f"""
<script type="module" src="{vendor.model_viewer_url()}"></script>
<div style="position:relative;height:{height}px;border-radius:16px;overflow:hidden;background:radial-gradient(circle,#1d4a3d,#07140f)">
<model-viewer id="mv" src="data:{mime};base64,{b64}" camera-controls auto-rotate shadow-intensity="1" exposure="1.1"
  style="width:100%;height:100%" alt="{name}"></model-viewer>
<div style="position:absolute;left:12px;top:10px;color:#f0d58c;font:12px Inter,sans-serif">{hint}: {name}</div>
<div id="off" style="display:none;position:absolute;inset:0;align-items:center;justify-content:center;color:#f0d58c">{off}</div>
</div>
<script>setTimeout(()=>{{ if(!customElements.get('model-viewer')){{ const o=document.getElementById('off'); o.style.display='flex'; }} }}, 9000);</script>
"""


# ---------------------------------------------------------------------------
# Аудиогид (браузердің Web Speech API — офлайн да жұмыс істей алады)
# ---------------------------------------------------------------------------
def speech_html(text: str, lang_code: str, ui_lang: str = "kk", height: int = 70) -> str:
    T = {"kk": ("▶ Аудиогид", "⏸ Кідірту", "⏹ Тоқтату", "Браузеріңіз сөйлеу синтезін қолдамайды.",
                "Қазақ дауысы табылмады — қолжетімді дауыс қолданылды."),
         "ru": ("▶ Аудиогид", "⏸ Пауза", "⏹ Стоп", "Браузер не поддерживает синтез речи.", "Голос для языка не найден — использован доступный."),
         "en": ("▶ Audio guide", "⏸ Pause", "⏹ Stop", "Your browser does not support speech synthesis.", "No voice for this language — using an available one.")}[ui_lang]
    safe_text = json.dumps(text).replace("</", "<\\/")
    btn = "background:rgba(212,175,90,.18);color:#f0d58c;border:1px solid #d4af5a;border-radius:10px;padding:7px 14px;margin-right:6px;cursor:pointer;font:14px Inter,sans-serif"
    return f"""
<div style="font-family:Inter,sans-serif">
<button id="p" style="{btn}">{T[0]}</button><button id="z" style="{btn}">{T[1]}</button><button id="s" style="{btn}">{T[2]}</button>
<span id="n" style="color:#bfb294;font-size:12px"></span></div>
<script>
const TEXT = {safe_text}; const LANG = {json.dumps(lang_code)}; const n=document.getElementById('n');
const S = window.speechSynthesis;
if(!S){{ n.textContent = {json.dumps(T[3])}; }}
function speak(){{ if(!S) return; if(S.paused){{ S.resume(); return; }} S.cancel();
  const u = new SpeechSynthesisUtterance(TEXT); u.lang = LANG; u.rate = 0.95;
  const vs = S.getVoices(); let v = vs.find(x=>x.lang && x.lang.toLowerCase().startsWith(LANG.slice(0,2)));
  if(!v && LANG.startsWith('kk')){{ v = vs.find(x=>x.lang && x.lang.toLowerCase().startsWith('ru')); n.textContent={json.dumps(T[4])}; }}
  if(v) u.voice = v; S.speak(u); }}
document.getElementById('p').onclick = speak;
document.getElementById('z').onclick = ()=>{{ if(S) S.pause(); }};
document.getElementById('s').onclick = ()=>{{ if(S) S.cancel(); }};
</script>"""


# ---------------------------------------------------------------------------
# Before / After слайдері (схемалық SVG)
# ---------------------------------------------------------------------------
def _ba_svgs(kind: str) -> tuple[str, str]:
    sky_now = "<rect width='800' height='420' fill='#c9b48a'/><rect y='300' width='800' height='120' fill='#a88a5c'/>"
    sky_old = "<rect width='800' height='420' fill='#7fb3c9'/><rect y='300' width='800' height='120' fill='#c8a46a'/>"
    if kind == "city":
        now = sky_now + "<path d='M60 300 Q200 240 400 250 T740 300 Z' fill='#9c7d52'/><path d='M140 300 L170 262 L210 300Z M520 300 L560 270 L600 300Z' fill='#8a6c44'/>"
        old = sky_old + "".join(f"<rect x='{x}' y='210' width='22' height='90' fill='#b0844e'/>" for x in range(110, 700, 120)) + \
            "<rect x='110' y='230' width='600' height='70' fill='#c29660'/><rect x='380' y='250' width='50' height='50' fill='#4a2e1a'/>" + \
            "".join(f"<rect x='{x}' y='222' width='14' height='10' fill='#c29660'/>" for x in range(110, 710, 24)) + \
            "<circle cx='300' cy='200' r='22' fill='#3aa0a8'/><rect x='278' y='200' width='44' height='30' fill='#c29660'/>"
    elif kind == "palace":
        now = sky_now + "".join(f"<rect x='{x}' y='{y}' width='46' height='26' fill='#8e4a36'/>" for x, y in
                                [(200, 274), (250, 274), (300, 274), (420, 274), (520, 274), (250, 248), (470, 274), (560, 248)])
        old = sky_old + "".join(f"<rect x='{180 + c * 48}' y='{300 - (r + 1) * 28}' width='46' height='26' fill='#9a4a36' stroke='#6a2e22'/>"
                                for r in range(5) for c in range(9) if not (r < 3 and c == 4)) + \
            "<rect x='370' y='160' width='70' height='20' fill='#7a3a2a'/>"
    else:  # mausoleum
        now = sky_now + "<rect x='300' y='210' width='200' height='90' fill='#a07048'/><path d='M300 210 L320 190 L360 205 L420 185 L470 200 L500 210Z' fill='#8d6240'/>" + \
              "<rect x='370' y='240' width='50' height='60' fill='#3a2616'/>"
        old = sky_old + "<rect x='300' y='180' width='200' height='120' fill='#b0784a'/><rect x='280' y='150' width='80' height='150' fill='#c08452'/>" + \
              "<path d='M300 300 V230 Q320 200 340 230 V300Z' fill='#3a2616'/><rect x='370' y='160' width='110' height='22' fill='#a96f43'/>" + \
              "<path d='M365 162 A60 60 0 0 1 485 162Z' fill='#3aa0a8'/><circle cx='425' cy='96' r='5' fill='#f0d58c'/>"
    wrap = lambda body: f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 800 420' preserveAspectRatio='xMidYMid slice'>{body}</svg>"
    return wrap(now), wrap(old)


def before_after_html(kind: str, lang: str = "kk", height: int = 380) -> str:
    now_svg, old_svg = _ba_svgs(kind)
    L = {"kk": ("Қазіргі көрінісі", "Болжамды реконструкция", "Схемалық иллюстрация · ғылыми реконструкция емес"),
         "ru": ("Современный вид", "Предполагаемая реконструкция", "Схематическая иллюстрация · не научная реконструкция"),
         "en": ("Today", "Hypothetical reconstruction", "Schematic illustration · not a scientific reconstruction")}[lang]
    b = lambda s: base64.b64encode(s.encode()).decode()
    return f"""
<div id="ba" style="position:relative;height:{height}px;border-radius:16px;overflow:hidden;user-select:none;font-family:Inter,sans-serif">
 <img src="data:image/svg+xml;base64,{b(now_svg)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"/>
 <div id="clip" style="position:absolute;inset:0;clip-path:inset(0 50% 0 0)">
   <img src="data:image/svg+xml;base64,{b(old_svg)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"/></div>
 <div id="bar" style="position:absolute;top:0;bottom:0;left:50%;width:3px;background:#f0d58c;box-shadow:0 0 12px #f0d58c"></div>
 <div style="position:absolute;left:10px;top:10px;background:rgba(15,42,34,.8);color:#f0d58c;padding:3px 10px;border-radius:8px;font-size:12px">◀ {L[1]}</div>
 <div style="position:absolute;right:10px;top:10px;background:rgba(15,42,34,.8);color:#f0d58c;padding:3px 10px;border-radius:8px;font-size:12px">{L[0]} ▶</div>
 <div style="position:absolute;left:10px;bottom:8px;color:#2a2016;font-size:11px;background:rgba(255,250,238,.7);padding:2px 8px;border-radius:6px">{L[2]}</div>
 <input id="r" type="range" min="0" max="100" value="50" style="position:absolute;bottom:34px;left:5%;width:90%;accent-color:#d4af5a"/>
</div>
<script>const r=document.getElementById('r'),c=document.getElementById('clip'),bar=document.getElementById('bar');
r.oninput=()=>{{ c.style.clipPath='inset(0 '+(100-r.value)+'% 0 0)'; bar.style.left=r.value+'%'; }};</script>"""


# ---------------------------------------------------------------------------
# Hero баннер (параллакс, анимация)
# ---------------------------------------------------------------------------
def hero_html(title: str, slogan: str, subtitle: str, height: int = 440) -> str:
    return f"""
<div id="hero" style="position:relative;height:{height}px;border-radius:22px;overflow:hidden;font-family:Inter,sans-serif;
  background:linear-gradient(180deg,#07140f 0%,#123a2f 45%,#a8763a 100%);border:1px solid rgba(212,175,90,.4)">
 <style>
  @keyframes tw{{0%,100%{{opacity:.2}}50%{{opacity:1}}}} @keyframes rise{{from{{transform:translateY(30px);opacity:0}}to{{transform:none;opacity:1}}}}
  @keyframes glow{{0%,100%{{filter:drop-shadow(0 0 6px #f0d58c)}}50%{{filter:drop-shadow(0 0 22px #f0d58c)}}}}
  .L{{position:absolute;left:-5%;width:110%;bottom:0;transition:transform .25s ease-out}}
  .st{{position:absolute;width:2px;height:2px;background:#fff6dc;border-radius:50%;animation:tw 3s infinite}}
 </style>
 <div id="stars"></div>
 <svg class="L" data-d="8" viewBox="0 0 1200 440" style="height:100%"><circle cx="880" cy="150" r="70" fill="#f0d58c" style="animation:glow 5s infinite"/></svg>
 <svg class="L" data-d="14" viewBox="0 0 1200 440" style="height:100%"><path d="M0 330 L120 250 L240 300 L380 220 L520 290 L660 210 L820 280 L980 230 L1200 300 V440 H0Z" fill="#1d3b31"/></svg>
 <svg class="L" data-d="24" viewBox="0 0 1200 440" style="height:100%">
   <g fill="#3a2717">
    <ellipse cx="170" cy="380" rx="120" ry="45"/><ellipse cx="320" cy="390" rx="80" ry="30"/>
    <rect x="740" y="270" width="190" height="130"/><rect x="720" y="230" width="70" height="170"/><path d="M775 272 A60 60 0 0 1 905 272Z"/>
    <rect x="836" y="198" width="6" height="18"/><rect x="560" y="300" width="22" height="100"/><circle cx="571" cy="292" r="16"/>
    <path d="M980 400 L1000 300 L1030 300 L1050 400Z"/>
   </g>
   <g stroke="#d4af5a" stroke-width="3" fill="none" opacity=".8"><circle cx="1015" cy="330" r="9"/><path d="M1015 339 V365 M1004 350 H1026"/></g>
 </svg>
 <svg class="L" data-d="36" viewBox="0 0 1200 440" style="height:100%"><path d="M0 410 Q300 380 600 405 T1200 400 V440 H0Z" fill="#c8a46a"/></svg>
 <div style="position:absolute;left:5%;top:16%;max-width:62%;animation:rise 1.2s ease-out">
  <div style="font-family:'Cormorant Garamond',Georgia,serif;font-size:clamp(2.2rem,5vw,4rem);font-weight:700;line-height:1;
       background:linear-gradient(90deg,#fff1c4,#d4af5a,#a8763a);-webkit-background-clip:text;background-clip:text;color:transparent">{title}</div>
  <div style="color:#f0d58c;font-size:clamp(1rem,2vw,1.35rem);margin:10px 0 8px;letter-spacing:.5px">« {slogan} »</div>
  <div style="color:#e9dcc0;font-size:clamp(.85rem,1.4vw,1rem);opacity:.9;max-width:560px">{subtitle}</div>
 </div>
</div>
<script>
const s=document.getElementById('stars'); for(let i=0;i<70;i++){{ const d=document.createElement('div'); d.className='st';
 d.style.left=Math.random()*100+'%'; d.style.top=Math.random()*45+'%'; d.style.animationDelay=Math.random()*3+'s'; s.appendChild(d); }}
const h=document.getElementById('hero'); h.addEventListener('mousemove',e=>{{ const r=h.getBoundingClientRect();
 const x=(e.clientX-r.left)/r.width-.5, y=(e.clientY-r.top)/r.height-.5;
 document.querySelectorAll('.L').forEach(l=>{{ const d=+l.dataset.d; l.style.transform='translate('+(-x*d)+'px,'+(-y*d*.4)+'px)'; }}); }});
</script>"""
