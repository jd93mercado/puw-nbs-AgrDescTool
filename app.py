from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from components.data_loader import FILTER_GROUPS, load_factsheets, load_matrix, load_theme

# ---------------------------------------------------------
# 1. PAGE CONFIG & THEME
# ---------------------------------------------------------
st.set_page_config(
    page_title="NbS Agricultural Compendium — Decision Support Tool",
    layout="wide",
)

THEME = load_theme()
MATRIX_DF = load_matrix()
FACTSHEETS = load_factsheets()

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
            min-height: 110px;
            color: {THEME['brand']['text_dark']};
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 2. HEADER & SIDEBAR 5-FILTER SCREENING
# ---------------------------------------------------------
st.markdown(
    """
    <div class="nbs-header">
        <h2 style="margin:0;">Nature-based Solutions in Agricultural Systems</h2>
        <p style="margin:0.3rem 0 0 0; opacity:0.92;">
            Interactive 5-Filter Decision Support Tool &amp; Factsheet Navigator — PolyUrbanWaters / TH Köln (26 NbS)
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

all_f1 = sorted(MATRIX_DF["filter_1"].unique().tolist())

def reset_filters():
    for key in ["f1", "f2", "f3", "f4", "f5"]:
        st.session_state[key] = []

with st.sidebar:
    st.header("5-Filter Screening")
    entry_mode = st.radio(
        "Navigation Mode",
        ["Problem-First (Filter 5 → 1)", "Site-First (Filter 1 → 5)"],
    )
    include_secondary = st.checkbox("Include secondary / indirect matches (○)", value=True)

    if entry_mode.startswith("Problem-First"):
        sel_f5 = st.multiselect("Filter 5: Target Environmental Challenges", FILTER_GROUPS["filter_5"], key="f5")
        sel_f4 = st.multiselect("Filter 4: Climate & Topography Fit", FILTER_GROUPS["filter_4"], key="f4")
        sel_f3 = st.multiselect("Filter 3: Primary Water Source", FILTER_GROUPS["filter_3"], key="f3")
        sel_f2 = st.multiselect("Filter 2: Agricultural System Type", FILTER_GROUPS["filter_2"], key="f2")
        sel_f1 = st.multiselect("Filter 1: Main NbS Category", all_f1, key="f1")
    else:
        sel_f1 = st.multiselect("Filter 1: Main NbS Category", all_f1, key="f1")
        sel_f2 = st.multiselect("Filter 2: Agricultural System Type", FILTER_GROUPS["filter_2"], key="f2")
        sel_f3 = st.multiselect("Filter 3: Primary Water Source", FILTER_GROUPS["filter_3"], key="f3")
        sel_f4 = st.multiselect("Filter 4: Climate & Topography Fit", FILTER_GROUPS["filter_4"], key="f4")
        sel_f5 = st.multiselect("Filter 5: Target Environmental Challenges", FILTER_GROUPS["filter_5"], key="f5")

    st.button("Reset All Filters", on_click=reset_filters, width="stretch")

# ---------------------------------------------------------
# 3. FILTER & SCORE ALL 26 NbS (● = 2 pts, ○ = 1 pt)
# ---------------------------------------------------------
min_threshold = 1 if include_secondary else 2
filtered_rows = []

for _, row in MATRIX_DF.iterrows():
    if sel_f1 and row["filter_1"] not in sel_f1:
        continue

    active_groups = [sel_f2, sel_f3, sel_f4, sel_f5]
    keep = True
    score = 0

    for selected_cols in active_groups:
        if selected_cols:
            vals = [int(row[c]) for c in selected_cols]
            if max(vals) < min_threshold:
                keep = False
                break
            score += sum(vals)

    if keep:
        if not any([sel_f1, sel_f2, sel_f3, sel_f4, sel_f5]):
            score = int(sum(row[c] for c in FILTER_GROUPS["filter_5"]))
        row_dict = row.to_dict()
        row_dict["match_score"] = score
        filtered_rows.append(row_dict)

filtered_df = pd.DataFrame(filtered_rows)
if not filtered_df.empty:
    filtered_df = filtered_df.sort_values(by=["match_score", "name"], ascending=[False, True])

# ---------------------------------------------------------
# 4. BUILD ATOMIC TREE DATAFRAME FOR ICICLE & SUNBURST
# ---------------------------------------------------------
tree_rows = []
if not filtered_df.empty:
    for _, row in filtered_df.iterrows():
        label = f"{row['name']} ({row['code']})"
        tree_rows.append(("Filter 1: Main NbS Category", row["filter_1"], label, row["code"]))
        for col in FILTER_GROUPS["filter_2"]:
            if row[col] >= min_threshold:
                tree_rows.append(("Filter 2: Agricultural System Type", col, label, row["code"]))
        for col in FILTER_GROUPS["filter_3"]:
            if row[col] >= min_threshold:
                tree_rows.append(("Filter 3: Primary Water Source", col, label, row["code"]))
        for col in FILTER_GROUPS["filter_4"]:
            if row[col] >= min_threshold:
                tree_rows.append(("Filter 4: Climate & Topography Fit", col, label, row["code"]))
        for col in FILTER_GROUPS["filter_5"]:
            if row[col] >= min_threshold:
                tree_rows.append(("Filter 5: Target Environmental Challenges", col, label, row["code"]))

viz_df = pd.DataFrame(tree_rows, columns=["Filter", "Subcategory", "NbS", "Code"])
if not viz_df.empty:
    viz_df["Framework"] = "NbS<br>Framework"

# Map root node "(?)" to Compendium primary teal (removes default bright cyan)
tree_color_map = {**THEME["filters"], "(?)": THEME["brand"]["primary"]}

# ---------------------------------------------------------
# 5. MAIN TABS
# ---------------------------------------------------------
tab_results, tab_matrix, tab_icicle, tab_sunburst = st.tabs(
    [
        f"Shortlist & Factsheet ({len(filtered_df)}/26)",
        "Interactive Master Matrix",
        "Interactive Icicle View",
        "Interactive Sunburst View",
    ]
)

with tab_results:
    if filtered_df.empty:
        st.warning("No NbS matches all active filters. Try enabling secondary matches (○) or resetting a filter.")
    else:
        col_list, col_sheet = st.columns([1.05, 2.25], gap="large")

        with col_list:
            st.subheader(f"Matching NbS ({len(filtered_df)})")
            options = [
                f"{r['name']} ({r['code']}) — Score: {r['match_score']}"
                for _, r in filtered_df.iterrows()
            ]
            selected_label = st.radio("Select a practice to inspect its factsheet:", options)
            selected_code = selected_label.split("(")[1].split(")")[0]

        with col_sheet:
            row_data = MATRIX_DF[MATRIX_DF["code"] == selected_code].iloc[0]
            fs = FACTSHEETS[selected_code]

            st.markdown(
                f"### {fs['name']} ({fs['code']})  \n"
                f"*Compendium Section {fs['section']} | {fs['filter_1']}*"
            )

            # Auto-display schematic and case photo if files exist in assets/
            img_col1, img_col2 = st.columns(2)
            schematic_path = Path(f"assets/schematics/{selected_code}_schematic.png")
            photo_path = Path(f"assets/photos/{selected_code}_photo.jpg")
            if schematic_path.exists():
                img_col1.image(str(schematic_path), caption="Schematic Design", width="stretch")
            if photo_path.exists():
                img_col2.image(str(photo_path), caption="Field Case Study", width="stretch")

            if fs["primary_es"]:
                es_html = "".join(f"<span class='pill-primary'>{x}</span>" for x in fs["primary_es"])
                st.markdown(f"**Primary Ecosystem Services:**<br>{es_html}", unsafe_allow_html=True)
            if fs["co_benefits"]:
                cb_html = "".join(f"<span class='pill-cobenefit'>{x}</span>" for x in fs["co_benefits"])
                st.markdown(f"**Co-Benefits:**<br>{cb_html}", unsafe_allow_html=True)

            # Live suitability summary pulled directly from data/nbs_matrix.csv
            p_chal = [c for c in FILTER_GROUPS["filter_5"] if row_data[c] == 2]
            s_chal = [c for c in FILTER_GROUPS["filter_5"] if row_data[c] == 1]
            p_site = [c for c in (FILTER_GROUPS["filter_2"] + FILTER_GROUPS["filter_3"] + FILTER_GROUPS["filter_4"]) if row_data[c] == 2]

            st.markdown(
                f"""
                <div class="keypoints-card">
                    <strong>Time to Impact:</strong> {fs['time_to_impact']}<br>
                    <strong>● Primary Site Fit:</strong> {', '.join(p_site) if p_site else 'General / context-dependent'}<br>
                    <strong>● Primary Challenges Solved:</strong> {', '.join(p_chal) if p_chal else 'See specifications'}<br>
                    <strong>○ Secondary Co-Benefits:</strong> {', '.join(s_chal) if s_chal else 'None listed'}<br>
                    <strong>✓ Suited to:</strong> {fs['suited_to']}<br>
                    <strong>✗ Not Suited to:</strong> {fs['not_suited_to']}
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown("#### Definition")
            st.write(fs["definition"])

            if fs["sizing_formula"]:
                st.markdown(f"#### {fs['sizing_title']}")
                if "\\" in fs["sizing_formula"]:
                    st.latex(fs["sizing_formula"])
                else:
                    st.code(fs["sizing_formula"], language="text")
                if fs["sizing_scope"]:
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
            if fs.get("cost_note"):
                st.caption(fs["cost_note"])

            if fs["case_spotlight"]:
                st.markdown("")
                st.info(f"**Case Study Spotlight:** {fs['case_spotlight']}")

with tab_matrix:
    if filtered_df.empty:
        st.info("No solutions match the current filters.")
    else:
        st.caption("Hover any cell to inspect exact suitability. ● = Primary (2), ○ = Secondary (1), blank = Not stated (0).")
        all_cols = (
            FILTER_GROUPS["filter_2"]
            + FILTER_GROUPS["filter_3"]
            + FILTER_GROUPS["filter_4"]
            + FILTER_GROUPS["filter_5"]
        )
        y_labels = [f"[{r['filter_1'].split()[0]}] {r['name']} ({r['code']})" for _, r in filtered_df.iterrows()]
        z_vals = filtered_df[all_cols].values
        symbols = [["●" if v == 2 else ("○" if v == 1 else "") for v in row] for row in z_vals]

        fig_mat = go.Figure(
            data=go.Heatmap(
                z=z_vals,
                x=all_cols,
                y=y_labels,
                text=symbols,
                texttemplate="%{text}",
                textfont={"size": 12},
                colorscale=[
                    [0.0, THEME["matrix_scores"]["blank"]],
                    [0.5, THEME["matrix_scores"]["challenge_secondary"]],
                    [1.0, THEME["matrix_scores"]["challenge_primary"]],
                ],
                showscale=False,
                xgap=2,
                ygap=2,
                hovertemplate="<b>%{y}</b><br>Criterion: %{x}<br>Rating: %{text} (%{z})<extra></extra>",
            )
        )
        fig_mat.update_layout(
            height=max(460, 32 * len(filtered_df) + 280),
            margin=dict(t=135, l=240, r=70, b=20),
            xaxis=dict(side="top", tickangle=-40, automargin=True),
            yaxis=dict(autorange="reversed",automargin=True),
        )
        st.plotly_chart(fig_mat, width="stretch", theme=None)

with tab_icicle:
    if viz_df.empty:
        st.info("No solutions match the current filters.")
    else:
        fig_icicle = px.icicle(
            viz_df,
            path=["Framework", "Filter", "Subcategory", "NbS"],
            color="Filter",
            color_discrete_map=tree_color_map,
            custom_data=["Code"],
        )
        fig_icicle.update_traces(root_color=THEME["brand"]["primary"])
        fig_icicle.update_layout(margin=dict(t=20, l=10, r=10, b=10), height=760)
        st.plotly_chart(fig_icicle, width="stretch", theme=None)

with tab_sunburst:
    if viz_df.empty:
        st.info("No solutions match the current filters.")
    else:
        fig_sun = px.sunburst(
            viz_df,
            path=["Framework", "Filter", "Subcategory", "NbS"],
            color="Filter",
            color_discrete_map=tree_color_map,
            custom_data=["Code"],
        )
        fig_sun.update_traces(insidetextorientation="radial", root_color=THEME["brand"]["primary"])
        fig_sun.update_layout(margin=dict(t=20, l=10, r=10, b=10), height=760)
        st.plotly_chart(fig_sun, width="stretch", theme=None)