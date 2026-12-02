# -*- coding: utf-8 -*-
"""
ArcheoMap — Folium/Leaflet картасы және интернетсіз жұмыс істейтін Plotly схемасы.
Координаттар әдейі жуықталған (≈0.1°), қорғалатын орындардың нақты орны көрсетілмейді.
"""
from __future__ import annotations

import html as _html

import folium
import plotly.graph_objects as go

import database as db
import vendor
from data.seed_data import REGIONS

TYPE_ICON = {"mausoleum": "🕌", "city": "🏰", "settlement": "🏕️", "kurgan": "⛰️",
             "petroglyph": "🪨", "palace": "🏛️", "necropolis": "🪦"}

_OFFLINE_JS = """
<script>
setTimeout(function(){ if (typeof L === 'undefined') {
  document.body.innerHTML = '<div style="font-family:sans-serif;color:#f0d58c;background:#0f2a22;height:100vh;display:flex;'+
  'align-items:center;justify-content:center;text-align:center;padding:20px">__MSG__</div>'; return; }
  var shown = false;
  for (var k in window) { try { if (window[k] instanceof L.Map) { window[k].eachLayer(function(l){ if (l.on) l.on('tileerror', function(){
      if (shown) return; shown = true; var d = document.createElement('div');
      d.style.cssText = 'position:absolute;z-index:9999;left:50%;top:10px;transform:translateX(-50%);background:#0f2a22;color:#f0d58c;'+
        'border:1px solid #d4af5a;border-radius:8px;padding:6px 12px;font:13px sans-serif';
      d.textContent = '__TILES__'; document.body.appendChild(d); }); }); } } catch(e) {} }
}, 2500);
function openSite(id){ try { var href = window.parent.location.href.split('?')[0].replace(/\\/[^\\/]*$/, '');
  window.open(href + '/Site?id=' + id + '&lang=__LANG__', '_blank'); } catch(e) { window.open('/Site?id=' + id, '_blank'); } }
</script>"""


def _labels(lang: str) -> dict:
    return {
        "kk": {"street": "Қарапайым карта", "sat": "Спутник", "open": "Парақшаны ашу →", "fav": "★ Таңдаулы",
               "off": "Карта жүктелмеді (интернет жоқ). «Офлайн схема» қойындысын пайдаланыңыз.", "coord": "Координаттар жуықталған",
               "tiles": "Карта фоны жүктелмеді (интернет жоқ) — маркерлер көрсетілген"},
        "ru": {"street": "Обычная карта", "sat": "Спутник", "open": "Открыть страницу →", "fav": "★ Избранное",
               "off": "Карта не загрузилась (нет интернета). Используйте вкладку «Офлайн-схема».", "coord": "Координаты приблизительные",
               "tiles": "Подложка карты не загрузилась (нет интернета) — маркеры показаны"},
        "en": {"street": "Street map", "sat": "Satellite", "open": "Open page →", "fav": "★ Favourite",
               "off": "Map failed to load (no internet). Use the 'Offline scheme' tab.", "coord": "Coordinates are approximate",
               "tiles": "Base map tiles failed to load (offline) — markers are shown"},
    }[lang]


def site_map(sites: list[dict], lang: str = "kk", satellite: bool = False, favorites: set[int] | None = None,
             center: tuple[float, float] = (48.2, 67.0), zoom: int = 5, route: bool = False) -> str:
    T = _labels(lang)
    favorites = favorites or set()
    periods = {p["key"]: db.loc(p, "name", lang) for p in db.get_periods()}
    m = folium.Map(location=center, zoom_start=zoom, tiles=None, control_scale=True, prefer_canvas=True)
    js, css = vendor.leaflet_urls()
    m.default_js = [("leaflet", js), ("jquery", vendor.jquery_url())]  # жергілікті файлдар — интернетсіз жұмыс үшін
    m.default_css = [("leaflet_css", css)]
    street = folium.TileLayer("OpenStreetMap", name=T["street"])
    sat = folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri World Imagery", name=T["sat"])
    for layer in ((street, sat) if satellite else (sat, street)):  # соңғы қосылған қабат белсенді болады
        layer.add_to(m)
    folium.LayerControl(collapsed=False).add_to(m)
    pts = []
    for s in sites:
        fav = s["id"] in favorites
        color = "#f0d58c" if fav else "#d4af5a"
        icon = folium.DivIcon(html=f"<div style='font-size:20px;width:34px;height:34px;border-radius:50%;background:#0f2a22;"
                                   f"border:2px solid {color};display:flex;align-items:center;justify-content:center;"
                                   f"box-shadow:0 0 {12 if fav else 6}px {color}'>{TYPE_ICON.get(s['type'], '📍')}</div>",
                              icon_size=(34, 34), icon_anchor=(17, 17))
        per = ", ".join(periods.get(p, p) for p in (s["periods"] or "").split(",") if p)
        nm = _html.escape(db.loc(s, 'name', lang))
        popup = (f"<div style='font-family:sans-serif;min-width:220px'><b style='font-size:15px'>{nm}</b>"
                 f"{'<br><span style=color:#b8892c>' + T['fav'] + '</span>' if fav else ''}"
                 f"<br>📍 {db.region_name(s['region'], lang)}<br>🕰 {per}<br>📅 {_html.escape(s['dating'] or '')}"
                 f"<br><small style='color:#888'>{T['coord']}</small>"
                 f"<br><a href='#' onclick='openSite({s['id']});return false;' style='color:#9a7424;font-weight:bold'>{T['open']}</a></div>")
        folium.Marker([s["lat"], s["lon"]], icon=icon, tooltip=_html.escape(db.loc(s, "name", lang)),
                      popup=folium.Popup(popup, max_width=280)).add_to(m)
        pts.append([s["lat"], s["lon"]])
    if route and len(pts) > 1:
        folium.PolyLine(pts, color="#d4af5a", weight=4, dash_array="8 8", opacity=.9).add_to(m)
    if pts and route:
        m.fit_bounds(pts, padding=(30, 30))
    m.get_root().html.add_child(folium.Element(_OFFLINE_JS.replace("__MSG__", T["off"]).replace("__LANG__", lang).replace("__TILES__", T["tiles"])))
    return m.get_root().render()


def offline_figure(sites: list[dict], lang: str = "kk", highlight: set[int] | None = None, route: bool = False,
                   show_regions: bool = True) -> go.Figure:
    """Интернетсіз жұмыс істейтін схема (облыс орталықтары + нысандар)."""
    highlight = highlight or set()
    fig = go.Figure()
    if show_regions:
        fig.add_trace(go.Scatter(
            x=[r[4] for r in REGIONS.values()], y=[r[3] for r in REGIONS.values()], mode="markers+text",
            text=[{"kk": r[0], "ru": r[1], "en": r[2]}[lang].replace(" облысы", "").replace(" область", "").replace(" Region", "")
                  for r in REGIONS.values()],
            textposition="top center", marker=dict(size=7, color="rgba(191,178,148,.5)", symbol="square"),
            textfont=dict(size=9, color="#9b8f74"), hoverinfo="skip", name="", showlegend=False))
    fig.add_trace(go.Scatter(
        x=[s["lon"] for s in sites], y=[s["lat"] for s in sites], mode="markers+text" + ("+lines" if route else ""),
        text=[TYPE_ICON.get(s["type"], "📍") for s in sites], textposition="middle center",
        marker=dict(size=[26 if s["id"] in highlight else 20 for s in sites], color="#0f2a22",
                    line=dict(color=["#f0d58c" if s["id"] in highlight else "#d4af5a" for s in sites], width=2)),
        line=dict(color="#d4af5a", dash="dash"),
        customdata=[[s["id"], db.loc(s, "name", lang), db.region_name(s["region"], lang), s["dating"] or ""] for s in sites],
        hovertemplate="<b>%{customdata[1]}</b><br>%{customdata[2]}<br>%{customdata[3]}<extra></extra>", showlegend=False))
    fig.update_layout(height=460, margin=dict(l=10, r=10, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(15,42,34,.35)",
                      xaxis=dict(range=[46, 88], showgrid=True, gridcolor="rgba(212,175,90,.1)", title="°E", zeroline=False),
                      yaxis=dict(range=[40, 56], showgrid=True, gridcolor="rgba(212,175,90,.1)", title="°N", zeroline=False,
                                 scaleanchor="x", scaleratio=1.45))
    return fig
