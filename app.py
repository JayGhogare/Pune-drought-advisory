import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import glob
from ui_text import UI, TALUKAS_LOCAL
from lang_mr_hi import TEXT_MR_HI
from charts_view import render_gauge, render_bottom_tabs
from datetime import date
from urllib.parse import quote
from rabi import RABI
from voice import listen_button
from contacts import show_contacts
from farmer_view import render_advisory
from drought_level import get_level, get_village_level

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Pune District Agricultural Drought Monitoring & Advisory (2001–2026)",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- LOAD DATA, VILLAGES & MODEL ---
@st.cache_data
def load_data():
    df = pd.read_csv("Pune_Taluka_Labeled_Drought_2001_2026.csv")
    df["SUB_DIST"] = df["SUB_DIST"].astype(str).str.upper().str.strip()
    return df

@st.cache_data
def load_villages():
    if os.path.exists("pune_villages_master.csv"):
        vdf = pd.read_csv("pune_villages_master.csv")
        vdf["SUB_DIST"] = vdf["SUB_DIST"].astype(str).str.upper().str.strip()
        return vdf
    return pd.DataFrame(columns=["SUB_DIST", "village_en", "village_mr", "rain_ratio", "soil_diff", "ndvi_diff"])

@st.cache_resource
def load_model():
    return joblib.load("drought_model.joblib")

df = load_data()
villages_df = load_villages()
bundle = load_model()

clf = bundle["classifier"]
class_features = bundle["class_features"]
label_map = bundle.get("label_map", {})

# --- LANGUAGE SELECTOR ---
lang_choice = st.radio(
    "भाषा / Language",
    ["मराठी (Marathi)", "English", "हिंदी (Hindi)"],
    index=0,
    horizontal=True
)
lc = "mr" if "मराठी" in lang_choice else ("hi" if "हिंदी" in lang_choice else "en")
t = UI[lc]

top_left, top_right = st.columns(2)

# --- 1. TALUKA SELECTOR ---
taluka_list = sorted(df["SUB_DIST"].unique())
selected_taluka = top_left.selectbox(
    {"mr": "📍 तालुका", "hi": "📍 तालुका", "en": "📍 Taluka"}[lc],
    taluka_list,
    format_func=lambda k: TALUKAS_LOCAL.get(k, {}).get(lc, k)
)

# --- VILLAGE CLIMATE DATA (each village compared with its own 2001-2026 record) ---
@st.cache_data
def load_village_climate():
    v = pd.read_csv("Pune_Village_Yearly_2001_2026.csv")
    g = v.groupby("lgd_code")
    for col in ("rain", "ndvi", "soil"):
        v[col + "_base"] = g[col].transform("mean")
    v["rain_pct"] = (v["rain"] / v["rain_base"] - 1) * 100
    v["soil_z"] = (v["soil"] - v["soil_base"]) / g["soil"].transform("std")
    v["level"] = [get_village_level(p, z) for p, z in zip(v["rain_pct"], v["soil_z"])]
    return v

village_climate = load_village_climate()

# --- VILLAGE SELECTOR ---
@st.cache_data
def load_villages():
    v = pd.read_csv("lgd_pune.csv").dropna(subset=["Village Name (In English)", "Hierarchy"])
    v["SUB_DIST"] = v["Hierarchy"].str.split("(").str[0].str.strip().str.upper().replace({"RAJGAD": "VELHE"})
    v["village_en"] = v["Village Name (In English)"].str.strip()
    v["village_mr"] = v["Village Name (In Local language)"].str.strip()
    v["village_mr"] = v["village_mr"].fillna(v["village_en"])
    v["lgd_code"] = v["Village LGD Code"].astype(int)
    return v.drop_duplicates(["SUB_DIST", "village_en"]).sort_values("village_en")

vils = load_villages()
vils = vils[vils["SUB_DIST"] == selected_taluka]
codes = dict(zip(vils["village_en"], vils["lgd_code"]))
names_mr = dict(zip(vils["village_en"], vils["village_mr"]))
all_label = {"mr": "संपूर्ण तालुका", "hi": "पूरा तालुका", "en": "All Taluka"}[lc]
selected_village = top_right.selectbox(
    {"mr": "🏘️ गाव निवडा:", "hi": "🏘️ गांव चुनें:", "en": "🏘️ Select Village:"}[lc],
    ["ALL"] + list(names_mr),
    format_func=lambda v: all_label if v == "ALL" else (f"{names_mr[v]} ({v})" if lc == "mr" else v),
)

# --- 2. YEAR SELECTOR (observed data only) ---
observed_years = sorted(int(y) for y in df["year"].unique())
last_year = observed_years[-1]
year_options = observed_years + list(range(last_year + 1, last_year + 5))
with st.expander({"mr": "📅 दुसरे वर्ष पहा", "hi": "📅 दूसरा वर्ष देखें", "en": "📅 See another year"}[lc]):
    selected_year = st.selectbox({"mr": "वर्ष", "hi": "वर्ष", "en": "Year"}[lc], year_options, index=year_options.index(last_year))

taluka_df = df[df["SUB_DIST"] == selected_taluka].sort_values("year")

village_rows = village_climate[village_climate["lgd_code"] == codes.get(selected_village, -1)]
has_village = not village_rows.empty

# --- 2027-2030 RISK OUTLOOK (historical frequency, not a year-by-year forecast) ---
def show_outlook():
    hist_levels = [get_level(c, p) for c, p in zip(clf.predict(taluka_df[class_features]), taluka_df["rainfall_percent_anomaly"])]
    place = TALUKAS_LOCAL.get(selected_taluka, {}).get(lc, selected_taluka)
    if has_village:
        hist_levels = village_rows["level"].tolist()
        place = names_mr[selected_village] if lc == "mr" else selected_village
    total = len(hist_levels)
    high = hist_levels.count("HIGH")
    moderate = hist_levels.count("MODERATE")
    level_watch = {"mr": "ओल कमी (कमी धोक्यात धरलेले)", "hi": "नमी कम (कम जोखिम में शामिल)", "en": "Dry soil watch (included in Low)"}[lc]
    st.subheader({"mr": "📅 २०२७–२०३० दुष्काळ जोखीम", "hi": "📅 २०२७–२०३० सूखा जोखिम", "en": "📅 Drought Risk, 2027–2030"}[lc])
    r1, r2, r3 = st.columns(3)
    r1.metric({"mr": "तीव्र", "hi": "तीव्र", "en": "High"}[lc], f"{100 * high / total:.0f}%")
    r2.metric({"mr": "मध्यम", "hi": "मध्यम", "en": "Moderate"}[lc], f"{100 * moderate / total:.0f}%")
    if has_village:
        st.caption(f"{level_watch}: {100 * hist_levels.count('WATCH') / total:.0f}%")
    r3.metric({"mr": "कमी धोका", "hi": "कम जोखिम", "en": "Low"}[lc], f"{100 * (total - high - moderate) / total:.0f}%")
    st.caption({
        "mr": f"{place}: मागील {total} वर्षांत प्रत्येक पातळी किती वेळा आली यावर आधारित. हा कोणत्याही विशिष्ट वर्षाचा अंदाज नाही.",
        "hi": f"{place}: पिछले {total} वर्षों में हर स्तर कितनी बार आया, इस पर आधारित। यह किसी खास वर्ष का पूर्वानुमान नहीं है।",
        "en": f"{place}: based on how often each level occurred in the past {total} years. Applies to any one year; it is not a forecast for a specific year.",
    }[lc])
    st.markdown("---")

# --- FUTURE YEARS: risk outlook only, no measured values ---
if selected_year > last_year:
    tal_display = TALUKAS_LOCAL.get(selected_taluka, {}).get(lc, selected_taluka)
    st.title(t["title"])
    if selected_village == "ALL":
        st.subheader(f"📍 {tal_display} — {selected_year}")
    else:
        village_name = names_mr[selected_village] if lc == "mr" else selected_village
        st.subheader(f"📍 {village_name}, {tal_display} — {selected_year}")
        if not has_village:
            st.info({
            "mr": "खालील आकडे संपूर्ण तालुक्याचे आहेत. गावपातळीवरील माहिती अद्याप उपलब्ध नाही.",
            "hi": "नीचे के आंकड़े पूरे तालुका के हैं। गांव-स्तर का डेटा अभी उपलब्ध नहीं है।",
            "en": "Figures below are for the whole taluka. Village-level data is not available yet.",
        }[lc])
    show_outlook()
    show_contacts(selected_taluka, lc)
    render_bottom_tabs(df, last_year, sorted(glob.glob("images/*.*")), clf, class_features)
    st.stop()

# --- COMPUTE CLIMATE INPUTS ---
taluka_df = df[df["SUB_DIST"] == selected_taluka].sort_values("year")
latest_2026 = taluka_df.iloc[-1]

base_val = float(latest_2026["rainfall_baseline_mean"])
rain_sd = float(latest_2026["rainfall_baseline_sd"]) or 1.0
soil_base = float(latest_2026["soil_baseline_mean"])
soil_sd = float(latest_2026["soil_baseline_sd"]) or 0.01
ndvi_base = float(latest_2026["ndvi_baseline_mean"])
ndvi_sd = float(latest_2026["ndvi_baseline_sd"]) or 0.01

yr_row = taluka_df[taluka_df["year"] == selected_year].iloc[0]
input_rain = float(yr_row["monsoon_rainfall_mm"])
input_annual = float(yr_row["annual_rainfall_mm"])
input_soil = float(yr_row["soil_moisture_top28cm"])
input_ndvi = float(yr_row["mean_ndvi"])
src_note = t["src_h"]

if has_village:
    v_now = village_rows[village_rows["year"] == selected_year].iloc[0]
    input_rain, base_val = float(v_now["rain"]), float(v_now["rain_base"])
    input_soil, soil_base = float(v_now["soil"]), float(v_now["soil_base"])
    input_ndvi, ndvi_base = float(v_now["ndvi"]), float(v_now["ndvi_base"])

# Compute Anomalies & Z-Scores matching exact classifier features
rain_anom = input_rain - base_val
rain_pct_anom = (rain_anom / base_val) * 100.0
rain_z = rain_anom / rain_sd

soil_anom = input_soil - soil_base
soil_z = soil_anom / soil_sd

ndvi_anom = input_ndvi - ndvi_base
ndvi_z = ndvi_anom / ndvi_sd

# --- RUN MODEL PREDICTION ---
X_in = pd.DataFrame([{
    "annual_rainfall_mm": input_annual,
    "monsoon_rainfall_mm": input_rain,
    "rainfall_percent_anomaly": rain_pct_anom,
    "rainfall_zscore": rain_z,
    "mean_ndvi": input_ndvi,
    "ndvi_zscore": ndvi_z,
    "soil_moisture_top28cm": input_soil,
    "soil_zscore": soil_z
}])

pred_code = clf.predict(X_in[class_features])[0]
final_level = get_level(pred_code, rain_pct_anom)

if final_level == "HIGH":
    card_title, card_desc, card_adv = t["h_t"], t["h_d"], t["h_a"]
elif final_level == "MODERATE":
    card_title, card_adv = t["m_t"], t["m_a"]
    card_desc = t["m_d"] if rain_pct_anom < 0 else t["l_d"]
else:
    card_title, card_desc, card_adv = t["l_t"], t["l_d"], t["l_a"]

taluka_level = final_level
if has_village:
    final_level = v_now["level"]
    soil_z = float(v_now["soil_z"])
    watch_title = {"mr": "🟡 ओल कमी, लक्ष ठेवा", "hi": "🟡 नमी कम, नज़र रखें", "en": "🟡 Dry soil watch"}[lc]
    watch_adv = {
        "mr": ["पाणी देण्याआधी जमिनीतील ओल तपासा.", "आच्छादन करून ओल टिकवा.", "चाऱ्याचा साठा तपासा."],
        "hi": ["सिंचाई से पहले मिट्टी की नमी जांचें।", "मल्चिंग से नमी बचाएं।", "चारे का भंडार जांचें।"],
        "en": ["Check soil moisture before watering.", "Mulch to keep moisture in.", "Check your fodder stock."],
    }[lc]
    card_title, card_adv = {"WATCH": (watch_title, watch_adv), "HIGH": (t["h_t"], t["h_a"]), "MODERATE": (t["m_t"], t["m_a"]), "LOW": (t["l_t"], t["l_a"])}[final_level]

# --- DISPLAY LOCATION HEADER ---
tal_display = TALUKAS_LOCAL.get(selected_taluka, {}).get(lc, selected_taluka)
subtitle = {
    "mr": "तालुकानिहाय दुष्काळ निरीक्षण व पीक सल्ला (२००१ – २०२६)",
    "hi": "तालुका-वार सूखा निगरानी और फसल सलाह (२००१ – २०२६)",
    "en": "Taluka-level drought monitoring and crop advisory (2001 – 2026)",
}[lc]
st.title(t["title"])
st.caption(f"{subtitle} | {src_note}")
if selected_village == "ALL":
    st.subheader(f"📍 {tal_display} — {selected_year}")
else:
    village_name = names_mr[selected_village] if lc == "mr" else selected_village
    st.subheader(f"📍 {village_name}, {tal_display} — {selected_year}")
    if not has_village:
        st.info({
        "mr": "खालील आकडे संपूर्ण तालुक्याचे आहेत. गावपातळीवरील माहिती अद्याप उपलब्ध नाही.",
        "hi": "नीचे के आंकड़े पूरे तालुका के हैं। गांव-स्तर का डेटा अभी उपलब्ध नहीं है।",
        "en": "Figures below are for the whole taluka. Village-level data is not available yet.",
    }[lc])

# --- FARMER-FRIENDLY ADVISORY ---
# l_d shows a signed percentage; the deficit messages say "below normal"
pct = rain_pct_anom if card_desc == t["l_d"] else abs(rain_pct_anom)
desc = card_desc.format(yr=selected_year, tal=tal_display, rain=input_rain, pct=pct)
title = card_title.replace("### ", "")
if has_village:
    desc = {
        "mr": f"**{selected_year}** मध्ये **{village_name}** गावात पाऊस **{input_rain:.0f} मिमी** (गावाच्या सरासरीपेक्षा **{rain_pct_anom:+.0f}%**).",
        "hi": f"**{selected_year}** में **{village_name}** गांव में बारिश **{input_rain:.0f} मिमी** (गांव के औसत से **{rain_pct_anom:+.0f}%**)।",
        "en": f"In **{selected_year}**, **{village_name}** had **{input_rain:.0f} mm** of monsoon rain (**{rain_pct_anom:+.0f}%** vs its own average).",
    }[lc]
if not has_village and final_level == "MODERATE" and rain_pct_anom > -10.0 and soil_z <= -0.85:
    desc += "\n\n" + {
        "mr": "**कारण:** पावसाळ्यातील जमिनीचा ओलावा या तालुक्याच्या सरासरीपेक्षा बराच कमी होता.",
        "hi": "**कारण:** मानसून में मिट्टी की नमी इस तालुका के औसत से काफी कम रही।",
        "en": "**Why:** monsoon soil moisture was well below this taluka's average.",
    }[lc]
if has_village and soil_z <= -0.85:
    desc += "\n\n" + {
        "mr": "**जमिनीतील ओलावा** गावाच्या सरासरीपेक्षा बराच कमी होता.",
        "hi": "**मिट्टी की नमी** गांव के औसत से काफी कम रही।",
        "en": "**Soil moisture** was well below this village's average.",
    }[lc]
# Between November and February, the latest season shows rabi tips instead of monsoon tips
if selected_year == last_year and date.today().month in (11, 12, 1, 2):
    card_adv = RABI[lc][final_level]
st.info({
    "mr": f"ही माहिती {selected_year} च्या पावसाळ्याची आहे, आजच्या दिवसाची नाही. सल्ल्यासाठी कृषी सहाय्यकांशीही बोला.",
    "hi": f"यह जानकारी {selected_year} के मानसून की है, आज की नहीं। कृषि सहायक से भी सलाह लें।",
    "en": f"This data is from the {selected_year} monsoon, not today. Please also check with your agriculture assistant.",
}[lc])
render_advisory(final_level, lc, title, desc, card_adv, rain_pct_anom, soil_z, ndvi_anom)

listen_button([title, desc, *card_adv], lc)

place = f"{village_name}, {tal_display}" if has_village else tal_display
message = "\n".join([f"{place} ({selected_year})", title, f"👉 {card_adv[0]}"])
st.link_button(
    {"mr": "📲 WhatsApp वर पाठवा", "hi": "📲 WhatsApp पर भेजें", "en": "📲 Share on WhatsApp"}[lc],
    "https://wa.me/?text=" + quote(message),
    use_container_width=True,
)

show_contacts(selected_taluka, lc)

with st.expander({"mr": "आकडे पहा", "hi": "आंकड़े देखें", "en": "See the numbers"}[lc]):
    c1, c2, c3 = st.columns(3)
    c1.metric(t["mr"], f"{input_rain:.0f} {t['u']}", f"{rain_pct_anom:+.0f}%")
    c2.metric({"mr": "जमिनीतील ओलावा", "hi": "मिट्टी की नमी", "en": "Soil moisture"}[lc], f"{input_soil * 100:.1f}%", f"{soil_anom * 100:+.1f}%")
    c3.metric("NDVI", f"{input_ndvi:.2f}", f"{ndvi_anom:+.2f}")
    render_gauge(village_name if has_village else tal_display, selected_year, input_rain, base_val, final_level, t["u"])

st.markdown("---")

# --- VILLAGES IN DROUGHT ---
year_rows = village_climate[(village_climate["year"] == selected_year) & village_climate["lgd_code"].isin(vils["lgd_code"])]
affected = year_rows[year_rows["level"] != "LOW"].sort_values(["level", "rain_pct"])
in_drought = int(affected["level"].isin(["HIGH", "MODERATE"]).sum())
on_watch = len(affected) - in_drought
level_names = {
    "mr": {"HIGH": "तीव्र", "MODERATE": "मध्यम", "WATCH": "ओल कमी", "LOW": "कमी धोका"},
    "hi": {"HIGH": "तीव्र", "MODERATE": "मध्यम", "WATCH": "नमी कम", "LOW": "कम जोखिम"},
    "en": {"HIGH": "High", "MODERATE": "Moderate", "WATCH": "Dry soil watch", "LOW": "Low"},
}[lc]
st.subheader({"mr": "🏘️ लक्ष देण्याची गावे", "hi": "🏘️ ध्यान देने वाले गांव", "en": "🏘️ Villages to watch"}[lc])
if year_rows.empty:
    st.info({"mr": "या तालुक्यासाठी गावपातळीवरील माहिती उपलब्ध नाही.", "hi": "इस तालुका के लिए गांव-स्तर का डेटा उपलब्ध नहीं है।", "en": "No village-level data for this taluka."}[lc])
else:
    st.write({
        "mr": f"तालुका पातळी: **{level_names[taluka_level]}** | माहिती असलेल्या {len(year_rows)} पैकी **{in_drought}** गावे दुष्काळात, **{on_watch}** गावांत ओल कमी",
        "hi": f"तालुका स्तर: **{level_names[taluka_level]}** | डेटा वाले {len(year_rows)} में से **{in_drought}** गांव सूखे में, **{on_watch}** में नमी कम",
        "en": f"Taluka level: **{level_names[taluka_level]}** | of {len(year_rows)} villages with data: **{in_drought}** in drought, **{on_watch}** on dry soil watch",
    }[lc])
    mr_by_code = dict(zip(vils["lgd_code"], vils["village_mr"]))
    en_by_code = dict(zip(vils["lgd_code"], vils["village_en"]))
    if not affected.empty:
        st.dataframe(pd.DataFrame({
            {"mr": "गाव", "hi": "गांव", "en": "Village"}[lc]: affected["lgd_code"].map(mr_by_code if lc == "mr" else en_by_code),
            {"mr": "पातळी", "hi": "स्तर", "en": "Level"}[lc]: affected["level"].map(level_names),
            {"mr": "पाऊस (सरासरीपेक्षा %)", "hi": "वर्षा (औसत से %)", "en": "Rain vs average (%)"}[lc]: affected["rain_pct"].round(0),
        }), hide_index=True)

st.markdown("---")

# --- BOTTOM CHARTS & IMAGES ---
all_images = sorted(glob.glob("images/*.*"))
render_bottom_tabs(df, selected_year, all_images, clf, class_features)