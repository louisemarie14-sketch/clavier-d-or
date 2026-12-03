"""Clavier d'Or — application web éditoriale.

L'interface HTML/CSS/JavaScript est dans index.html.
Ce fichier héberge simplement l'interface via Streamlit.
"""
from pathlib import Path
import streamlit as st

st.set_page_config(
    page_title="Clavier d'Or — Faites parler votre tête",
    page_icon="⌨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.html("""
<style>
    [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background: #F4F1EA !important;
    }
    [data-testid="stHeader"], [data-testid="stToolbar"], #MainMenu, footer {
        display: none !important;
    }
    [data-testid="stAppViewContainer"] .block-container {
        max-width: 100% !important;
        padding: 0 !important;
        margin: 0 !important;
    }
    [data-testid="stVerticalBlock"] { gap: 0 !important; }
    [data-testid="stElementContainer"], .stElementContainer {
        width: 100% !important;
    }
</style>
""")

# st.iframe accepte un fichier HTML local et adapte sa hauteur au contenu.
# Conserver cette bibliothèque à jour via requirements.txt.
st.iframe(Path(__file__).parent / "index.html", height="content")
