"""Reads the advisory aloud. Uses Google's text-to-speech through gTTS, so it needs internet."""
import io
import re
import streamlit as st
from gtts import gTTS

@st.cache_data(show_spinner=False)
def make_audio(text, lang):
    buf = io.BytesIO()
    gTTS(text=text, lang=lang).write_to_fp(buf)
    return buf.getvalue()

def speakable(parts):
    text = ". ".join(p for p in parts if p)
    text = re.sub(r"[*#👉]|[\U0001F300-\U0001FAFF]", "", text)
    return re.sub(r"\.(\s*\.)+", ".", text).strip()

def listen_button(parts, lc):
    label = {"mr": "🔊 सल्ला ऐका", "hi": "🔊 सलाह सुनें", "en": "🔊 Listen to advice"}[lc]
    text = speakable(parts)
    if st.button(label, use_container_width=True):
        try:
            st.audio(make_audio(text, lc), format="audio/mp3", autoplay=True)
        except Exception:
            st.warning({"mr": "आवाज सुरू झाला नाही. इंटरनेट तपासा.", "hi": "आवाज़ शुरू नहीं हुई। इंटरनेट जांचें।",
                        "en": "Could not play audio. Check your internet connection."}[lc])