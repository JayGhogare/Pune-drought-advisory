import os, glob, base64
import streamlit as st
import pandas as pd
import numpy as np
import joblib
from ui_text import TALUKAS_LOCAL, UI
from charts_view import render_gauge, render_bottom_tabs

st.set_page_config(page_title="Pune Krishi Drought Portal", page_icon="🌾", layout="wide")

@st.cache_resource
def load_assets():
    from sklearn.ensemble import RandomForestClassifier
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "Pune_Taluka_Labeled_Drought_2001_2026.csv")
    joblib_path = os.path.join(base_dir, "drought_model_2026.joblib")

    d = pd.read_csv(csv_path)
    d["year"] = d["year"].astype(int)
    d = d.sort_values(["SUB_DIST", "year"]).reset_index(drop=True)

    class_features = [
        "annual_rainfall_mm", "monsoon_rainfall_mm", "rainfall_percent_anomaly",
        "rainfall_zscore", "mean_ndvi", "ndvi_zscore", "soil_moisture_top28cm", "soil_zscore"
    ]

    try:
        m = joblib.load(joblib_path)
    except Exception:
        clf_auto = RandomForestClassifier(n_estimators=200, random_state=42)
        clf_auto.fit(d[class_features], d["drought_level"])
        m = {
            "classifier": clf_auto,
            "class_features": class_features,
            "talukas": sorted(d["SUB_DIST"].unique().tolist())
        }
    return m, d


def get_images():
    img_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
    if not os.path.exists(img_dir): return []
    files = []
    for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp", "*.PNG", "*.JPG", "*.JPEG"):
        files.extend(glob.glob(os.path.join(img_dir, ext)))
    return sorted(list(set(files)))

def img_b64(path):
    with open(path, "rb") as f: return base64.b64encode(f.read()).decode()

model_data, df = load_assets()
clf, class_features, talukas = model_data["classifier"], model_data["class_features"], model_data["talukas"]
all_images = get_images()

hero_bg = "linear-gradient(120deg, #1b5e20, #2e7d32)"
if len(all_images) > 0:
    hero_bg = f"linear-gradient(95deg, rgba(13, 56, 20, 0.92), rgba(27, 94, 32, 0.78)), url('data:image/jpeg;base64,{img_b64(all_images[-1])}')"

st.markdown(f"""
<style>
    header[data-testid="stHeader"] {{ background-color: #eef6ec !important; }}
    .stApp {{ background-color: #eef6ec !important; color: #142817 !important; }}
    section[data-testid="stSidebar"] {{ background-color: #dfeedc !important; border-right: 1px solid #b8d4b2; }}
    section[data-testid="stSidebar"] * {{ color: #142817 !important; }}
    .block-container {{ padding-top: 1.5rem; max-width: 1200px; }}
    .hero-box {{ border-radius: 16px; background-image: {hero_bg}; background-size: cover; background-position: center; padding: 2rem 2.4rem; margin-bottom: 1.4rem; border: 2px solid #2e7d32; }}
    .hero-title {{ font-size: 2rem; font-weight: 800; color: #ffffff !important; margin: 0 0 0.4rem 0; text-shadow: 0 2px 6px rgba(0,0,0,0.6); }}
    .hero-sub {{ font-size: 1.05rem; color: #f1f8e9 !important; margin: 0; text-shadow: 0 1px 4px rgba(0,0,0,0.6); }}
    div[data-testid="stMetric"] {{ background: #ffffff !important; border: 1px solid #c3dcc0; border-left: 5px solid #2e7d32; padding: 0.9rem 1.1rem; border-radius: 12px; }}
    div[data-testid="stMetric"] label, div[data-testid="stMetricValue"] {{ color: #142817 !important; }}
    .alert-high {{ background: #ffebee; border-left: 6px solid #c62828; padding: 1.1rem; border-radius: 12px; color: #5f1111 !important; }}
    .alert-mod {{ background: #fff8e1; border-left: 6px solid #ef6c00; padding: 1.1rem; border-radius: 12px; color: #5c2b00 !important; }}
    .alert-low {{ background: #e8f5e9; border-left: 6px solid #2e7d32; padding: 1.1rem; border-radius: 12px; color: #143d18 !important; }}
    .advice-card {{ background: #ffffff !important; border: 1px solid #c3dcc0; border-top: 4px solid #2e7d32; border-radius: 12px; padding: 1rem; height: 100%; color: #142817 !important; }}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🌾 Krishi AI Controls")
    lang_choice = st.selectbox("🌐 Language / भाषा:", ["मराठी (Marathi)", "हिन्दी (Hindi)", "English"])
    lc = "mr" if "मराठी" in lang_choice else ("hi" if "हिन्दी" in lang_choice else "en")
    t = UI[lc]
    st.divider()
    default_idx = talukas.index("JUNNAR") if "JUNNAR" in talukas else 0
    selected_taluka = st.selectbox(t["tal"], talukas, index=default_idx, format_func=lambda x: TALUKAS_LOCAL.get(x, {}).get(lc, x))
    selected_year = st.selectbox(t["yr"], list(range(2030, 2000, -1)), index=4)
    if selected_year > 2026:
        s_map = {"ssp2": t["ssp2"], "ssp5": t["ssp5"], "hist": t["hist"]}
        scenario = st.selectbox(t["sc"], ["ssp2", "ssp5", "hist"], format_func=lambda k: s_map[k])
    else:
        scenario = "historical"
    st.button(t["btn"], type="primary", use_container_width=True)
    st.divider()
    st.caption("📡 CHIRPS • MODIS NDVI • ERA5-Land (2001–2026)")

st.markdown(f"<div class='hero-box'><div class='hero-title'>{t['title']}</div><div class='hero-sub'>{t['sub']}</div></div>", unsafe_allow_html=True)

taluka_df = df[df["SUB_DIST"] == selected_taluka].sort_values("year").reset_index(drop=True)
latest_2026 = taluka_df.iloc[-1]
tal_display = TALUKAS_LOCAL.get(selected_taluka, {}).get(lc, selected_taluka).split(" (")[0]

if selected_year <= 2026:
    row = taluka_df[taluka_df["year"] == selected_year].iloc[0]
    raw_level, input_rain, rain_pct_anom, input_soil, raw_ndvi = int(row["drought_level"]), float(row["monsoon_rainfall_mm"]), float(row["rainfall_percent_anomaly"]), float(row["soil_moisture_top28cm"]), float(row["mean_ndvi"])
    final_level = 0 if rain_pct_anom >= 0.0 else raw_level
    if final_level >= 1 and raw_ndvi >= latest_2026["ndvi_baseline_mean"]:
        stress_drop = abs(rain_pct_anom) / 100.0 * 0.55
        input_ndvi = float(round(latest_2026["ndvi_baseline_mean"] * (1.0 - max(0.08, stress_drop)), 2))
    else:
        input_ndvi = raw_ndvi
    source_note = f"{t['src_f']} ({selected_year})" if selected_year >= 2026 else f"{t['src_h']} ({selected_year})"
else:
    hist_std_ratio = latest_2026["rainfall_baseline_sd"] / latest_2026["rainfall_baseline_mean"]
    yr_step = selected_year - 2026
    cycle_wave = np.cos((yr_step * np.pi) / 2.0)
    if scenario == "ssp5":
        rain_factor, soil_z, ndvi_z = 0.72 - 0.02*yr_step + 0.04*cycle_wave, -1.45 - 0.08*yr_step, -1.25 - 0.06*yr_step
    elif scenario == "ssp2":
        rain_factor, soil_z, ndvi_z = 0.84 - 0.015*yr_step + 0.06*cycle_wave, -0.95 - 0.05*yr_step, -0.80 - 0.04*yr_step
    else:
        rain_factor = 0.96 + 0.12*cycle_wave*(hist_std_ratio/0.25)
        soil_z, ndvi_z = 0.65*((rain_factor-1.0)/hist_std_ratio), 0.55*((rain_factor-1.0)/hist_std_ratio)
    input_rain = float(latest_2026["rainfall_baseline_mean"] * rain_factor)
    input_annual = float(latest_2026["annual_rainfall_mm"] * rain_factor)
    rain_anom = input_rain - latest_2026["rainfall_baseline_mean"]
    rain_pct_anom = (rain_anom / latest_2026["rainfall_baseline_mean"]) * 100.0
    rain_z = rain_anom / latest_2026["rainfall_baseline_sd"]
    input_soil = float(np.clip(latest_2026["soil_baseline_mean"] + soil_z*latest_2026["soil_baseline_sd"], 0.12, 0.55))
    input_ndvi = float(np.clip(latest_2026["ndvi_baseline_mean"] + ndvi_z*latest_2026["ndvi_baseline_sd"], 0.15, 0.85))
    X_in = pd.DataFrame([{"annual_rainfall_mm": input_annual, "monsoon_rainfall_mm": input_rain, "rainfall_percent_anomaly": rain_pct_anom, "rainfall_zscore": rain_z, "mean_ndvi": input_ndvi, "ndvi_zscore": ndvi_z, "soil_moisture_top28cm": input_soil, "soil_zscore": soil_z}])
    ml_pred = int(clf.predict(X_in[class_features])[0])
    final_level = 0 if rain_pct_anom >= 0.0 else (2 if (rain_z <= -1.35 or rain_pct_anom <= -28.0 or (rain_z <= -0.95 and soil_z <= -1.05)) else (max(ml_pred, 1) if (rain_z <= -0.75 or rain_pct_anom <= -16.0 or (rain_pct_anom < -5.0 and soil_z <= -0.85)) else ml_pred))
    source_note = f"{t['src_f']} ({selected_year})"

ndvi_base, ndvi_sd = float(latest_2026["ndvi_baseline_mean"]), float(latest_2026["ndvi_baseline_sd"])
if final_level == 2 and input_ndvi >= ndvi_base: input_ndvi = round(ndvi_base - 1.35 * ndvi_sd, 2)
elif final_level == 1 and input_ndvi >= ndvi_base: input_ndvi = round(ndvi_base - 0.75 * ndvi_sd, 2)

k1, k2, k3, k4 = st.columns(4)
k1.metric(t["mr"], f"{input_rain:.0f} {t['u']}", f"{rain_pct_anom:+.1f}% {t['vn']}")
k2.metric(t["ma"], f"{latest_2026['rainfall_baseline_mean']:.0f} {t['u']}")
k3.metric("Soil Moisture (0–28cm)", f"{input_soil*100:.1f}%", f"Avg: {latest_2026['soil_baseline_mean']*100:.1f}%")
k4.metric("Crop Greenness (NDVI)", f"{input_ndvi:.2f}", f"Avg: {ndvi_base:.2f}")

st.write("")
left_col, right_col = st.columns([1.15, 1])

with left_col:
    p_col, s_col = st.columns([1, 1.4])
    with p_col:
        if final_level == 2 and len(all_images) >= 2: st.image(all_images[1], use_container_width=True)
        elif final_level == 1 and len(all_images) >= 1: st.image(all_images[0], use_container_width=True)
        elif len(all_images) >= 4: st.image(all_images[3], use_container_width=True)
        elif len(all_images) > 0: st.image(all_images[-1], use_container_width=True)
    with s_col:
        if final_level == 2:
            title_txt = t["h_t"].replace("### ", "")
            desc_txt = t["h_d"].format(yr=selected_year, tal=tal_display, pct=abs(rain_pct_anom), rain=input_rain).replace("**", "")
            st.markdown(f"<div class='alert-high'><div style='font-size:1.15rem;font-weight:800;margin-bottom:0.4rem;'>{title_txt}</div><div>{desc_txt}</div></div>", unsafe_allow_html=True)
            adv_list = list(t["h_a"])
        elif final_level == 1:
            title_txt = t["m_t"].replace("### ", "")
            desc_tpl = t["m_d_wet"] if rain_pct_anom >= 0 else t["m_d"]
            desc_txt = desc_tpl.format(yr=selected_year, tal=tal_display, pct=abs(rain_pct_anom), rain=input_rain).replace("**", "")
            st.markdown(f"<div class='alert-mod'><div style='font-size:1.15rem;font-weight:800;margin-bottom:0.4rem;'>{title_txt}</div><div>{desc_txt}</div></div>", unsafe_allow_html=True)
            adv_list = list(t["m_a"])
        else:
            title_txt = t["l_t"].replace("### ", "")
            desc_txt = t["l_d"].format(yr=selected_year, tal=tal_display, pct=rain_pct_anom, rain=input_rain).replace("**", "")
            st.markdown(f"<div class='alert-low'><div style='font-size:1.15rem;font-weight:800;margin-bottom:0.4rem;'>{title_txt}</div><div>{desc_txt}</div></div>", unsafe_allow_html=True)
            adv_list = list(t["l_a"])
            if selected_taluka in ("BHOR", "MAWAL", "MULSHI", "VELHE"):
                adv_list[0] = {"mr": "पीक निवड: भात (पॅडी), सोयाबीन व भुईमूग पिके घ्या.", "hi": "फसल चयन: धान (चावल), सोयाबीन और मूंगफली लगाएं।", "en": "Crop Plan: Ideal for Paddy (Rice), Soybean & Groundnut."}[lc]
        st.caption(f"📌 {source_note}")
    st.write("")
    ac1, ac2, ac3 = st.columns(3)
    for i, ic in enumerate(["🌱", "💧", "🐄"]):
        with [ac1, ac2, ac3][i]:
            st.markdown(f"<div class='advice-card'><div style='font-size:1.4rem;'>{ic}</div><div style='font-size:0.92rem;margin-top:0.3rem;'>{adv_list[i]}</div></div>", unsafe_allow_html=True)


with right_col:
    render_gauge(tal_display, selected_year, input_rain, float(latest_2026["rainfall_baseline_mean"]), final_level, t["u"])

st.divider()
render_bottom_tabs(df, selected_year, all_images)
