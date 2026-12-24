"""Agriculture helplines with tap-to-call links. Add taluka officers in taluka_officers.csv."""
import pandas as pd
import streamlit as st

COMMON = [
    ({"mr": "किसान कॉल सेंटर (मोफत)", "hi": "किसान कॉल सेंटर (मुफ़्त)", "en": "Kisan Call Centre (free)"}, "1800-180-1551"),
    ({"mr": "कृषी विभाग, जिल्हा परिषद पुणे", "hi": "कृषि विभाग, जिला परिषद पुणे", "en": "Agriculture Dept, Zilla Parishad Pune"}, "020-26133626"),
    ({"mr": "कृषी विज्ञान केंद्र, बारामती", "hi": "कृषि विज्ञान केंद्र, बारामती", "en": "Krishi Vigyan Kendra, Baramati"}, "02112-255227"),
]

def show_contacts(taluka, lc):
    rows = [(names[lc], phone) for names, phone in COMMON]
    try:
        officers = pd.read_csv("taluka_officers.csv", dtype=str).fillna("")
        for _, r in officers[officers["SUB_DIST"] == taluka].iterrows():
            if r["phone"].strip():
                title = {"mr": "तालुका कृषी अधिकारी", "hi": "तालुका कृषि अधिकारी", "en": "Taluka Agriculture Officer"}[lc]
                rows.insert(0, (f"{title} {r['name']}".strip(), r["phone"].strip()))
    except FileNotFoundError:
        pass
    st.subheader({"mr": "📞 कृषी अधिकाऱ्यांशी बोला", "hi": "📞 कृषि अधिकारी से बात करें", "en": "📞 Talk to an agriculture officer"}[lc])
    for label, phone in rows:
        st.link_button(f"📞 {label}: {phone}", "tel:" + phone.replace("-", "").replace(" ", ""), use_container_width=True)