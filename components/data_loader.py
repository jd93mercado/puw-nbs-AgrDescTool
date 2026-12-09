import json
from pathlib import Path
import pandas as pd
import streamlit as st

FILTER_GROUPS = {
    "filter_2": ["Cropland", "Livestock", "Agroforestry", "Aquatic"],
    "filter_3": ["Rainfed / dryland", "Farm water", "Distant source", "Groundwater"],
    "filter_4": [
        "Lowland / floodplain",
        "Gentle slope",
        "Steep slope",
        "Arid / semi-arid",
        "Tropical",
        "Temperate",
    ],
    "filter_5": [
        "Water scarcity & drought",
        "Flooding & runoff",
        "Erosion & slope instability",
        "Soil fertility & degradation",
        "Water pollution",
        "Pests, diseases & weeds",
        "Climate stress & emissions",
        "Biodiversity loss",
        "Farm economy & land",
    ],
}

@st.cache_data
def load_theme() -> dict:
    with Path("config/theme.json").open("r", encoding="utf-8") as f:
        return json.load(f)

@st.cache_data
def load_matrix() -> pd.DataFrame:
    return pd.read_csv("data/nbs_matrix.csv")

@st.cache_data
def load_factsheets() -> dict:
    with Path("data/factsheets.json").open("r", encoding="utf-8") as f:
        return json.load(f)