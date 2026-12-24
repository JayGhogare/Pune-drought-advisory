"""Picture-first advisory for farmers: a field scene, three plain-word tiles and advice cards."""
import base64
import html
import re
import streamlit as st

COLORS = {"HIGH": "#a8321f", "MODERATE": "#b86e00", "WATCH": "#7a6a12", "LOW": "#2f6b2a"}

def field_picture(level):
    sky, soil = {"HIGH": ("#f8d9a0", "#b98255"), "MODERATE": ("#dcebf2", "#a5764b"), "WATCH": ("#d5ecf8", "#b08a5e"), "LOW": ("#bfe0f5", "#6f4a2c")}[level]
    leaf = {"HIGH": "#9a8438", "MODERATE": "#8aa23a", "WATCH": "#5f9a38", "LOW": "#2f8a3a"}[level]
    top = {"HIGH": 205, "MODERATE": 190, "WATCH": 180, "LOW": 170}[level]
    weather = ('<circle cx="680" cy="70" r="42" fill="#f08a1d"/>' if level != "LOW" else
               '<g fill="#fff"><circle cx="640" cy="70" r="30"/><circle cx="675" cy="55" r="38"/><circle cx="712" cy="72" r="28"/></g>'
               '<path d="M645 115l-8 22M678 115l-8 22M711 115l-8 22" stroke="#2b7bbd" stroke-width="6" stroke-linecap="round"/>')
    plants = "".join(
        f'<path d="M{x} 232V{top}M{x} {top + 22}q-28-4-30-26q26 0 30 26M{x} {top + 12}q28-4 30-26q-26 0-30 26" '
        f'stroke="{leaf}" stroke-width="7" fill="{leaf}" stroke-linecap="round"/>' for x in range(70, 800, 95))
    cracks = ('<path d="M90 250l30 20-12 30M300 240l-20 28 26 32M520 252l28 18-8 30M700 242l-24 30 18 28" '
              'stroke="#5a3418" stroke-width="4" fill="none"/>') if level == "HIGH" else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 300"><rect width="800" height="300" fill="{sky}"/>'
           f'{weather}<rect y="228" width="800" height="72" fill="{soil}"/>{plants}{cracks}</svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()

def _word(change, small, lc):
    words = {"mr": ("कमी", "नेहमीसारखे", "जास्त"), "hi": ("कम", "सामान्य", "ज़्यादा"), "en": ("Less", "Normal", "More")}[lc]
    return words[0 if change <= -small else 2 if change >= small else 1]

def _rich(text):
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(text))
    return "<br>".join(line for line in text.split("\n") if line)

def render_advisory(level, lc, title, desc, advice, rain_pct, soil_z, ndvi_change):
    color = COLORS[level]
    names = {"mr": ("पाऊस", "जमिनीतील ओल", "पिकांची हिरवळ", "आधी हे करा"),
             "hi": ("बारिश", "मिट्टी की नमी", "फसल की हरियाली", "पहले यह करें"),
             "en": ("Rain", "Soil moisture", "Crop greenness", "Do this first")}[lc]
    tiles = "".join(
        f'<div class="fv-tile"><span>{icon}</span>{name}<b>{word}</b></div>'
        for icon, name, word in (("🌧️", names[0], _word(rain_pct, 10, lc)),
                                 ("💧", names[1], _word(soil_z, 0.85, lc)),
                                 ("🌱", names[2], _word(ndvi_change, 0.05, lc))))
    icons = ("🌾", "💧", "🐄")
    cards = "".join(f'<div class="fv-card"><span>{icons[i % 3]}</span><p>{_rich(a)}</p></div>' for i, a in enumerate(advice))
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;700&display=swap');
.fv{{font-family:'Baloo 2',sans-serif;color:#2b2118;font-size:1.15rem}}
.fv img{{width:100%;max-height:260px;object-fit:cover;border-radius:18px 18px 0 0;display:block}}
.fv-head{{background:{color};color:#fff;padding:14px 20px;border-radius:0 0 18px 18px}}
.fv-head h2{{color:#fff;margin:0;padding:0;font-family:inherit}}
.fv-row{{display:flex;flex-wrap:wrap;gap:12px;margin:14px 0}}
.fv-tile,.fv-card{{flex:1 1 180px;background:#fff8e8;border:2px solid #e3cf9f;border-radius:14px;padding:12px;text-align:center}}
.fv-card:first-child{{flex-basis:100%;border-color:{color};border-width:4px;font-size:1.35rem}}
.fv-tile span,.fv-card span{{display:block;font-size:2.4rem}}
.fv-tile b{{display:block;font-size:1.7rem}}
</style><div class="fv">
<img src="{field_picture(level)}" alt="">
<div class="fv-head"><h2>{html.escape(title)}</h2>{_rich(desc)}</div>
<div class="fv-row">{tiles}</div>
<h3>{names[3]}</h3><div class="fv-row">{cards}</div></div>""", unsafe_allow_html=True)