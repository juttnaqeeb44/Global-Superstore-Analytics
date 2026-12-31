import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Global Superstore | Analytics",
    page_icon="🌎",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# CUSTOM CSS
# ==========================================


st.markdown("""
<style>

.stApp {
    background-color: #0E1525;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #151F33;
}

/* MAIN TITLE */

</style>
""", unsafe_allow_html=True)

