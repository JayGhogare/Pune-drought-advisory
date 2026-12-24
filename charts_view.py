import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from drought_level import get_level

def render_gauge(tal_display, selected_year, input_rain, base_val, final_level, unit_str):
    bar_clr = "#c62828" if final_level == "HIGH" else ("#ef6c00" if final_level == "MODERATE" else "#2e7d32")
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=round(input_rain, 1),
        delta={"reference": round(base_val, 1), "valueformat": ".0f", "suffix": f" {unit_str}", "font": {"size": 15}},
        title={"text": f"<b>{tal_display} ({selected_year})</b>", "font": {"size": 17, "color": "#142817"}},
        number={"suffix": f" {unit_str}", "font": {"size": 24, "color": "#142817"}},
        gauge={
            "axis": {"range": [0, round(base_val * 1.5, -1)], "tickcolor": "#142817", "tickfont": {"color": "#142817"}},
            "bar": {"color": bar_clr},
            "steps": [
                {"range": [0, base_val * 0.72], "color": "rgba(198, 40, 40, 0.18)"},
                {"range": [base_val * 0.72, base_val * 0.85], "color": "rgba(239, 108, 0, 0.18)"},
                {"range": [base_val * 0.85, base_val * 1.5], "color": "rgba(46, 125, 50, 0.18)"}
            ],
            "threshold": {"line": {"color": "#1b5e20", "width": 3}, "thickness": 0.8, "value": base_val}
        }
    ))
    fig_gauge.update_layout(height=310, margin=dict(l=25, r=25, t=55, b=35), paper_bgcolor="#ffffff", font={"color": "#142817"})
    st.plotly_chart(fig_gauge, use_container_width=True)

def render_bottom_tabs(df, selected_year, all_images, clf, class_features):
    tab1, tab2 = st.tabs(["📊 Pune District 14-Taluka Comparison", "🖼️ Field Conditions Visual Guide"])
    with tab1:
        comp_year = min(selected_year, 2026)
        dist_df = df[df["year"] == comp_year].copy()
        # Same rule as the advisory card, so the chart and card always agree
        names = {"HIGH": "High Drought", "MODERATE": "Moderate Drought", "LOW": "Low / No Drought"}
        codes = clf.predict(dist_df[class_features])
        dist_df["drought_label"] = [names[get_level(c, p)] for c, p in zip(codes, dist_df["rainfall_percent_anomaly"])]
        dist_df = dist_df.sort_values("monsoon_rainfall_mm", ascending=True)
        fig_bar = px.bar(
            dist_df, x="monsoon_rainfall_mm", y="SUB_DIST", orientation="h", color="drought_label",
            color_discrete_map={"Low / No Drought": "#2e7d32", "Moderate Drought": "#ef6c00", "High Drought": "#c62828"},
            labels={"monsoon_rainfall_mm": "Monsoon Rainfall (mm)", "SUB_DIST": "Taluka", "drought_label": "Drought Status"},
            title=f"<b>Pune District Taluka Rainfall & Drought Status ({comp_year})</b>"
        )
        fig_bar.update_layout(
            height=450, margin=dict(l=15, r=15, t=50, b=15), paper_bgcolor="#ffffff", plot_bgcolor="#f7fbf5",
            font=dict(color="#142817", size=13), title_font=dict(color="#142817", size=17),
            xaxis=dict(title_font=dict(color="#142817"), tickfont=dict(color="#142817"), gridcolor="#dce8d8"),
            yaxis=dict(title_font=dict(color="#142817"), tickfont=dict(color="#142817")),
            legend=dict(title_font=dict(color="#142817"), font=dict(color="#142817"))
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    with tab2:
        if len(all_images) > 0:
            g_cols = st.columns(len(all_images))
            captions = ["Moderate Moisture Stress", "Severe Drought (Cracked Soil)", "Receding Reservoir", "Normal Crop Vigor", "Healthy Pasture"]
            for i, img_path in enumerate(all_images):
                with g_cols[i]:
                    st.image(img_path, caption=captions[i] if i < len(captions) else f"Field {i+1}", use_container_width=True)