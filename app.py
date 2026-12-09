import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------
# 1. PAGE CONFIG & THEME LOADER (Reads config/theme.json)
# ---------------------------------------------------------
st.set_page_config(
    page_title="NbS Agricultural Compendium — Decision Support Tool",
    layout="wide",
)

THEME_PATH = Path("config/theme.json")
with THEME_PATH.open("r", encoding="utf-8") as f:
    THEME = json.load(f)

st.markdown(
    f"""
    <style>
        .nbs-header {{
            background-color: {THEME['brand']['primary']};
            color: #FFFFFF;
            padding: 1.25rem 1.5rem;
            border-radius: 10px;
            margin-bottom: 1rem;
        }}
        .pill-primary {{
            display: inline-block;
            background-color: {THEME['brand']['secondary']};
            color: #FFFFFF;
            padding: 4px 10px;
            border-radius: 14px;
            font-size: 0.85rem;
            margin: 3px 5px 3px 0;
        }}
        .pill-cobenefit {{
            display: inline-block;
            background-color: {THEME['factsheet_cards']['opex_bg']};
            color: {THEME['brand']['text_dark']};
            padding: 4px 10px;
            border-radius: 14px;
            font-size: 0.85rem;
            margin: 3px 5px 3px 0;
        }}
        .keypoints-card {{
            background-color: {THEME['factsheet_cards']['keypoints_bg']};
            padding: 1rem 1.1rem;
            border-radius: 10px;
            border-left: 5px solid {THEME['brand']['accent']};
            margin: 0.8rem 0;
            color: {THEME['brand']['text_dark']};
        }}
        .cost-box {{
            padding: 0.85rem;
            border-radius: 8px;
            min-height: 115px;
            color: {THEME['brand']['text_dark']};
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 2. STARTER DATA (3 Sample NbS — We will move all 26 to data/ next)
# ---------------------------------------------------------
NBS_DB = {
    "AC": {
        "name": "Alley Cropping",
        "code": "AC",
        "pdf_page": 34,
        "filter_1": "Agroforestry",
        "filter_2": ["Cropland", "Agroforestry", "Livestock (secondary)"],
        "filter_3": ["Rainfed / dryland"],
        "filter_4": ["Temperate", "Tropical", "Gentle slope", "Moderate slope"],
        "filter_5_primary": [
            "Erosion & slope instability",
            "Soil fertility & degradation",
            "Climate stress & emissions",
        ],
        "filter_5_secondary": ["Water scarcity & drought", "Biodiversity loss"],
        "primary_es": ["Biomass and grain yield", "Carbon sequestration"],
        "co_benefits": ["Erosion control", "Cooling", "Pest predators"],
        "time_to_impact": "2–3 Years",
        "suited_to": "Tropical, subtropical and temperate land, on slopes or flat ground.",
        "not_suited_to": "Hyper-arid zones without irrigation, or crops that cannot tolerate shade.",
        "definition": (
            "Strategic planting of rows of trees and/or shrubs to form alleyways within "
            "which agricultural or horticultural crops are cultivated."
        ),
        "sizing_title": "Technical Sizing Reference (Single Component: Alley Width)",
        "sizing_latex": r"W_{\text{alley}} = (N_{\text{passes}} \times W_{\text{implement}}) + 1.5\text{ m}",
        "sizing_scope": (
            "Note: This formula is a reference for a single part of the system: setting the alley "
            "width so farm machinery can pass without damaging tree bark. Tree spacing within rows "
            "(0.5–1.0 m), row direction, species choice, and pruning are covered in the specifications."
        ),
        "costs": {
            "capex": "$300–800 / ha",
            "design": "$100–250 / ha",
            "opex": "$80–150 / ha/yr",
            "revenue": "Fertiliser savings, timber/fodder sales, carbon payments",
        },
        "case_spotlight": (
            "Leguminous alley hedgerows fix 80–120 kg N/ha/yr, cutting synthetic N fertilizer "
            "needs by 30–50% while sustaining yields during drought (FAO & TNC, 2021)."
        ),
    },
    "MT": {
        "name": "Micro-Terracing",
        "code": "MT",
        "pdf_page": 62,
        "filter_1": "Water & Watershed Management",
        "filter_2": ["Cropland", "Agroforestry (secondary)"],
        "filter_3": ["Rainfed / dryland"],
        "filter_4": ["Steep slope", "Moderate slope", "Arid / semi-arid", "Tropical", "Temperate"],
        "filter_5_primary": [
            "Water scarcity & drought",
            "Flooding & runoff",
            "Erosion & slope instability",
        ],
        "filter_5_secondary": [],
        "primary_es": ["Slope Erosion Control", "Localized Surface Water Harvesting"],
        "co_benefits": ["Smallholder Slope Farming Feasibility", "Topsoil Retention"],
        "time_to_impact": "1 Season after construction",
        "suited_to": "Steep smallholder agricultural slopes (10%–35% incline) in monsoonal or tropical regions.",
        "not_suited_to": "Flat floodplains or unstable soils lacking riser reinforcement.",
        "definition": (
            "Small, closely spaced contour steps or benches constructed across agricultural "
            "slopes to break up slope length, slow surface runoff, and capture rainfall in situ."
        ),
        "sizing_title": "Technical Sizing Reference (Bench Geometry)",
        "sizing_latex": r"VI = \frac{S_{\text{slope}} \times W_{\text{step}}}{100 - S_{\text{slope}}} \le 0.5\text{–}1.0\text{ m}",
        "sizing_scope": (
            "Whole-system reference: Sizes vertical riser height (VI) from slope gradient and "
            "step width (0.5–1.5 m) assuming a 1:1 riser batter; verify local soil stability before excavation."
        ),
        "costs": {
            "capex": "$300–800 / ha",
            "design": "$50–150 / ha",
            "opex": "$40–80 / ha/yr",
            "revenue": "High-value crop production on previously uncultivable sloped land",
        },
        "case_spotlight": (
            "Micro-terraces cut topsoil runoff by 70–85% on steep smallholder slopes (>15%), "
            "enabling stable food production without heavy machinery (Lechner et al., 2020)."
        ),
    },
    "FA": {
        "name": "Floating Agriculture",
        "code": "FA",
        "pdf_page": 82,
        "filter_1": "Integrated Polyculture & Livestock",
        "filter_2": ["Cropland", "Aquatic"],
        "filter_3": ["Farm water / ponds", "Flooded deltas & wetlands"],
        "filter_4": ["Lowland / floodplain", "Tropical"],
        "filter_5_primary": [
            "Flooding & runoff",
            "Soil fertility & degradation",
            "Farm economy & land",
        ],
        "filter_5_secondary": [],
        "primary_es": ["Flood-Resilient Crop Food Production", "Invasive Biomass Utilization"],
        "co_benefits": [
            "Organic Aquatic Nutrient Uptake",
            "Landless Smallholder Livelihoods",
            "Climate Adaptation Heritage",
        ],
        "time_to_impact": "3–4 Weeks",
        "suited_to": "Calm, seasonally flooded tropical/subtropical deltas, freshwater wetlands, oxbow lakes, and earthen ponds.",
        "not_suited_to": "High-salinity tidal zones, open wind-swept water bodies with heavy wave action, or busy boat corridors.",
        "definition": (
            "Soilless farming practice where crops and seedlings grow on buoyant organic rafts "
            "woven from water hyacinth and crop residues that rise and fall with floodwaters."
        ),
        "sizing_title": "Technical Reference (Single Check: Organic Raft Buoyancy)",
        "sizing_latex": r"T_{\text{bed}} \ge 0.8\text{ m}; \quad \rho_{\text{bed}} < \rho_{\text{water}}\left(1 - \frac{M_{\text{crop}} + M_{\text{farmer}}}{A_{\text{bed}} \cdot T_{\text{bed}} \cdot \rho_{\text{water}}}\right)",
        "sizing_scope": (
            "Note: This formula is a reference for a single physical check: ensuring an organic "
            "raft stays afloat under the weight of mature crops and the farmer. Raft dimensions "
            "(6–15 m × 1.2–2.0 m) and bamboo anchoring are covered in the specifications."
        ),
        "costs": {
            "capex": "$50–150 / raft",
            "design": "$20–50 / group",
            "opex": "$20–40 / raft/season",
            "revenue": "Monsoon vegetable & compost sales (up to 5.45× conventional cropping)",
        },
        "case_spotlight": (
            "Enables landless smallholders in flood-prone Asian deltas to sustain continuous "
            "vegetable production across 6-month monsoon inundations (FAO & GIAHS, 2021)."
        ),
    },
}

# ---------------------------------------------------------
# 3. HEADER & SIDEBAR 5-FILTER ENGINE
# ---------------------------------------------------------
st.markdown(
    """
    <div class="nbs-header">
        <h2 style="margin:0;">Nature-based Solutions in Agricultural Systems</h2>
        <p style="margin:0.3rem 0 0 0; opacity:0.92;">
            Interactive 5-Filter Decision Support Tool &amp; Factsheet Navigator — PolyUrbanWaters / TH Köln
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

all_f1 = sorted({v["filter_1"] for v in NBS_DB.values()})
all_f2 = sorted({item for v in NBS_DB.values() for item in v["filter_2"]})
all_f3 = sorted({item for v in NBS_DB.values() for item in v["filter_3"]})
all_f4 = sorted({item for v in NBS_DB.values() for item in v["filter_4"]})
all_f5 = sorted({item for v in NBS_DB.values() for item in (v["filter_5_primary"] + v["filter_5_secondary"])})

def reset_filters():
    for key in ["f1", "f2", "f3", "f4", "f5"]:
        st.session_state[key] = []

with st.sidebar:
    st.header("5-Filter Screening")
    entry_mode = st.radio(
        "Navigation Mode",
        ["Problem-First (Filter 5 → 1)", "Site-First (Filter 1 → 5)"],
    )

    if entry_mode.startswith("Problem-First"):
        sel_f5 = st.multiselect("Filter 5: Target Environmental Challenges", all_f5, key="f5")
        sel_f4 = st.multiselect("Filter 4: Climate & Topography Fit", all_f4, key="f4")
        sel_f3 = st.multiselect("Filter 3: Primary Water Source", all_f3, key="f3")
        sel_f2 = st.multiselect("Filter 2: Agricultural System Type", all_f2, key="f2")
        sel_f1 = st.multiselect("Filter 1: Main NbS Category", all_f1, key="f1")
    else:
        sel_f1 = st.multiselect("Filter 1: Main NbS Category", all_f1, key="f1")
        sel_f2 = st.multiselect("Filter 2: Agricultural System Type", all_f2, key="f2")
        sel_f3 = st.multiselect("Filter 3: Primary Water Source", all_f3, key="f3")
        sel_f4 = st.multiselect("Filter 4: Climate & Topography Fit", all_f4, key="f4")
        sel_f5 = st.multiselect("Filter 5: Target Environmental Challenges", all_f5, key="f5")

    st.button("Reset All Filters", on_click=reset_filters, width="stretch")

# Match scoring: Primary = +2, Secondary = +1
scored = []
for code, item in NBS_DB.items():
    score = 0
    if sel_f1 and item["filter_1"] not in sel_f1:
        continue
    if sel_f2 and not any(x in item["filter_2"] for x in sel_f2):
        continue
    if sel_f3 and not any(x in item["filter_3"] for x in sel_f3):
        continue
    if sel_f4 and not any(x in item["filter_4"] for x in sel_f4):
        continue
    if sel_f5:
        p_hits = sum(1 for x in sel_f5 if x in item["filter_5_primary"])
        s_hits = sum(1 for x in sel_f5 if x in item["filter_5_secondary"])
        if p_hits == 0 and s_hits == 0:
            continue
        score = (p_hits * 2) + s_hits
    else:
        score = len(item["filter_5_primary"]) * 2
    scored.append((score, code, item))

scored.sort(key=lambda x: x[0], reverse=True)

# ---------------------------------------------------------
# 4. TABS: SHORTLIST + FACTSHEET | ICICLE | SUNBURST
# ---------------------------------------------------------
tab_results, tab_icicle, tab_sunburst = st.tabs(
    ["Shortlisted Solutions & Factsheet", "Interactive Icicle View", "Interactive Sunburst View"]
)

# Build atomic DataFrame (1 individual NbS per row so every leaf is distinct)
rows = []
for _, code, item in scored:
    label = f"{item['name']} ({code})"
    rows.append(("Filter 1: Main NbS Category", item["filter_1"], label, code))
    for sub in item["filter_2"]:
        rows.append(("Filter 2: Agricultural System Type", sub, label, code))
    for sub in item["filter_3"]:
        rows.append(("Filter 3: Primary Water Source", sub, label, code))
    for sub in item["filter_4"]:
        rows.append(("Filter 4: Climate & Topography Fit", sub, label, code))
    for sub in item["filter_5_primary"]:
        rows.append(("Filter 5: Target Environmental Challenges", sub, label, code))

viz_df = pd.DataFrame(rows, columns=["Filter", "Subcategory", "NbS", "Code"])
if not viz_df.empty:
    viz_df["Framework"] = "NbS Decision Support Framework"

with tab_icicle:
    if viz_df.empty:
        st.info("No solutions match the current filters.")
    else:
        fig_icicle = px.icicle(
            viz_df,
            path=["Framework", "Filter", "Subcategory", "NbS"],
            color="Filter",
            color_discrete_map=THEME["filters"],
            custom_data=["Code"],
        )
        fig_icicle.update_layout(margin=dict(t=20, l=10, r=10, b=10), height=680)
        st.plotly_chart(fig_icicle, width="stretch", theme=None)

with tab_sunburst:
    if viz_df.empty:
        st.info("No solutions match the current filters.")
    else:
        fig_sun = px.sunburst(
            viz_df,
            path=["Framework", "Filter", "Subcategory", "NbS"],
            color="Filter",
            color_discrete_map=THEME["filters"],
            custom_data=["Code"],
        )
        fig_sun.update_traces(insidetextorientation="radial")
        fig_sun.update_layout(margin=dict(t=20, l=10, r=10, b=10), height=680)
        st.plotly_chart(fig_sun, width="stretch", theme=None)

with tab_results:
    if not scored:
        st.warning("No NbS matches all active filters. Click 'Reset All Filters' in the sidebar to broaden your search.")
    else:
        col_list, col_sheet = st.columns([1, 2.3], gap="large")

        with col_list:
            st.subheader(f"Matching NbS ({len(scored)})")
            options = [f"{item['name']} ({code}) — Score: {score}" for score, code, item in scored]
            selected_label = st.radio("Select a practice to inspect its factsheet:", options)
            selected_code = selected_label.split("(")[1].split(")")[0]

        with col_sheet:
            fs = NBS_DB[selected_code]
            st.markdown(
                f"### {fs['name']} ({fs['code']})  \n"
                f"*Compendium Chapter III — p. {fs['pdf_page']} | {fs['filter_1']}*"
            )

            es_html = "".join(f"<span class='pill-primary'>{x}</span>" for x in fs["primary_es"])
            cb_html = "".join(f"<span class='pill-cobenefit'>{x}</span>" for x in fs["co_benefits"])
            st.markdown(f"**Primary Ecosystem Services:**<br>{es_html}", unsafe_allow_html=True)
            st.markdown(f"**Co-Benefits:**<br>{cb_html}", unsafe_allow_html=True)

            st.markdown(
                f"""
                <div class="keypoints-card">
                    <strong>Time to Impact:</strong> {fs['time_to_impact']}<br>
                    <strong>✓ Suited to:</strong> {fs['suited_to']}<br>
                    <strong>✗ Not Suited to:</strong> {fs['not_suited_to']}
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown("#### Definition")
            st.write(fs["definition"])

            st.markdown(f"#### {fs['sizing_title']}")
            st.latex(fs["sizing_latex"])
            st.caption(fs["sizing_scope"])

            st.markdown("#### Costs & Revenues")
            c1, c2, c3, c4 = st.columns(4)
            c1.markdown(
                f"<div class='cost-box' style='background:{THEME['factsheet_cards']['capex_bg']};'>"
                f"<b>Upfront Capital</b><br>{fs['costs']['capex']}</div>",
                unsafe_allow_html=True,
            )
            c2.markdown(
                f"<div class='cost-box' style='background:{THEME['factsheet_cards']['capex_bg']};'>"
                f"<b>Transaction &amp; Design</b><br>{fs['costs']['design']}</div>",
                unsafe_allow_html=True,
            )
            c3.markdown(
                f"<div class='cost-box' style='background:{THEME['factsheet_cards']['opex_bg']};'>"
                f"<b>Operations &amp; Maint.</b><br>{fs['costs']['opex']}</div>",
                unsafe_allow_html=True,
            )
            c4.markdown(
                f"<div class='cost-box' style='background:{THEME['factsheet_cards']['revenue_bg']}; color:#FFFFFF;'>"
                f"<b>Revenues &amp; Co-Financing</b><br>{fs['costs']['revenue']}</div>",
                unsafe_allow_html=True,
            )

            st.markdown("")
            st.info(f"**Case Study Spotlight:** {fs['case_spotlight']}")