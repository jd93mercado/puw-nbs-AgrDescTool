import json
from pathlib import Path
import pandas as pd

MATRIX_PATH = Path("data/nbs_matrix.csv")
EXCEL_PATH = Path("J:/My Drive/PUW_2026/Agricultural Compendium/NbS_Compendium_Control_Table_26NbS_v3.xlsx")
OUT_PATH = Path("data/factsheets.json")

# Rich starter details for verified sample practices (expandable for all 26)
PREFILLED = {
    "AC": {
        "primary_es": ["Biomass and grain yield", "Carbon sequestration"],
        "co_benefits": ["Erosion control", "Cooling", "Pest predators"],
        "time_to_impact": "2–3 Years",
        "suited_to": "Tropical, subtropical and temperate land, on slopes or flat ground.",
        "not_suited_to": "Hyper-arid zones without irrigation, or crops that cannot tolerate shade.",
        "definition": "Strategic planting of rows of trees and/or shrubs to form alleyways within which agricultural or horticultural crops are cultivated.",
        "sizing_title": "Technical Sizing Reference (Single Component: Alley Width)",
        "sizing_formula": r"W_{\text{alley}} = (N_{\text{passes}} \times W_{\text{implement}}) + 1.5\text{ m}",
        "sizing_scope": "Sizes lateral implement clearance to prevent bark damage; in-row tree spacing (0.5–1.0 m), row direction, species choice, and pruning are covered in the specifications.",
        "costs": {
            "capex": "$300–800 / ha",
            "design": "$100–250 / ha",
            "opex": "$80–150 / ha/yr",
            "revenue": "Fertiliser savings, timber/fodder sales, carbon payments",
        },
        "case_spotlight": "Leguminous alley hedgerows fix 80–120 kg N/ha/yr, cutting synthetic N fertilizer needs by 30–50% while sustaining yields during drought (FAO & TNC, 2021).",
    },
    "MT": {
        "primary_es": ["Slope Erosion Control", "Localized Surface Water Harvesting"],
        "co_benefits": ["Smallholder Slope Farming Feasibility", "Topsoil Retention"],
        "time_to_impact": "1 Season after construction",
        "suited_to": "Steep smallholder agricultural slopes (10%–35% incline) in monsoonal or tropical regions.",
        "not_suited_to": "Flat floodplains or unstable soils lacking riser reinforcement.",
        "definition": "Small, closely spaced contour steps or benches constructed across agricultural slopes to break up slope length, slow surface runoff, and capture rainfall in situ.",
        "sizing_title": "Technical Sizing Reference (Bench Geometry)",
        "sizing_formula": r"VI = \frac{S_{\text{slope}} \times W_{\text{step}}}{100 - S_{\text{slope}}} \le 0.5\text{–}1.0\text{ m}",
        "sizing_scope": "Sizes vertical riser height from slope gradient and step width (0.5–1.5 m); verify local soil stability and reinforce risers with vetiver or stone.",
        "costs": {
            "capex": "$300–800 / ha",
            "design": "$50–150 / ha",
            "opex": "$40–80 / ha/yr",
            "revenue": "High-value crop production on previously uncultivable sloped land",
        },
        "case_spotlight": "Micro-terraces cut topsoil runoff by 70–85% on steep smallholder slopes (>15%), enabling stable food production without heavy machinery (Lechner et al., 2020).",
    },
    "FA": {
        "primary_es": ["Flood-Resilient Crop Food Production", "Invasive Biomass Utilization"],
        "co_benefits": ["Organic Aquatic Nutrient Uptake", "Landless Smallholder Livelihoods", "Climate Adaptation Heritage"],
        "time_to_impact": "3–4 Weeks",
        "suited_to": "Calm, seasonally flooded tropical/subtropical deltas, freshwater wetlands, oxbow lakes, and earthen ponds.",
        "not_suited_to": "High-salinity tidal zones, open wind-swept water bodies with heavy wave action, or busy boat corridors.",
        "definition": "Soilless farming practice where crops and seedlings grow on buoyant organic rafts woven from water hyacinth and crop residues that rise and fall with floodwaters.",
        "sizing_title": "Technical Reference (Single Check: Organic Raft Buoyancy)",
        "sizing_formula": r"T_{\text{bed}} \ge 0.8\text{ m}; \quad \rho_{\text{bed}} < \rho_{\text{water}}\left(1 - \frac{M_{\text{crop}} + M_{\text{farmer}}}{A_{\text{bed}} \cdot T_{\text{bed}} \cdot \rho_{\text{water}}}\right)",
        "sizing_scope": "Checks that an organic raft stays afloat under mature crop and farmer weight; raft dimensions (6–15 m × 1.2–2.0 m) and bamboo anchoring are in the specifications.",
        "costs": {
            "capex": "$50–150 / raft",
            "design": "$20–50 / group",
            "opex": "$20–40 / raft/season",
            "revenue": "Monsoon vegetable & compost sales (up to 5.45× conventional cropping)",
        },
        "case_spotlight": "Enables landless smallholders in flood-prone Asian deltas to sustain continuous vegetable production across 6-month monsoon inundations (FAO & GIAHS, 2021).",
    },
}

def main():
    df = pd.read_csv(MATRIX_PATH)
    factsheets = {}

    for _, row in df.iterrows():
        code = str(row["code"]).strip()
        base = {
            "code": code,
            "name": str(row["name"]).strip(),
            "section": str(row["section"]).strip(),
            "filter_1": str(row["filter_1"]).strip(),
            "primary_es": [],
            "co_benefits": [],
            "time_to_impact": "See Compendium Section " + str(row["section"]).strip(),
            "suited_to": "Derived from Filters 2–4 suitability profile above.",
            "not_suited_to": "Refer to Chapter III specifications for site exclusion limits.",
            "definition": f"Refer to Compendium Section {row['section']} ({row['name']}) for the full technical definition and field protocol.",
            "sizing_title": "Technical Sizing / Reference Formula",
            "sizing_formula": "",
            "sizing_scope": "",
            "costs": {
                "capex": "See Section " + str(row["section"]).strip(),
                "design": "See Section " + str(row["section"]).strip(),
                "opex": "See Section " + str(row["section"]).strip(),
                "revenue": "See Section " + str(row["section"]).strip(),
            },
            "cost_note": "",
            "case_spotlight": "",
        }
        if code in PREFILLED:
            base.update(PREFILLED[code])
        factsheets[code] = base

    # Optional enrichment if NbS_Compendium_Control_Table_26NbS_v3.xlsx is in raw_local/
    if EXCEL_PATH.exists():
        import openpyxl
        wb = openpyxl.load_workbook(EXCEL_PATH, data_only=True)

        if "Design_Formula_Audit" in wb.sheetnames:
            ws = wb["Design_Formula_Audit"]
            for r in range(5, ws.max_row + 1):
                code = str(ws.cell(r, 2).value or "").strip()
                if code in factsheets:
                    formula_val = ws.cell(r, 4).value
                    scope_val = ws.cell(r, 12).value  # Col L in v3
                    if formula_val and not factsheets[code]["sizing_formula"]:
                        factsheets[code]["sizing_formula"] = str(formula_val).strip()
                    if scope_val and not factsheets[code]["sizing_scope"]:
                        factsheets[code]["sizing_scope"] = str(scope_val).strip()

        if "Cost_Geography_Audit" in wb.sheetnames:
            ws = wb["Cost_Geography_Audit"]
            for r in range(5, ws.max_row + 1):
                code = str(ws.cell(r, 2).value or "").strip()
                if code in factsheets:
                    cost_note = ws.cell(r, 10).value  # Col J in v3
                    if cost_note:
                        factsheets[code]["cost_note"] = str(cost_note).strip()

        print(f"Enriched factsheets from {EXCEL_PATH.name}!")
    else:
        print("Excel v3 not found in raw_local/ — generated base 26-NbS template.")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", encoding="utf-8") as f:
        json.dump(factsheets, f, indent=2, ensure_ascii=False)
    print(f"Successfully wrote {len(factsheets)} NbS entries to {OUT_PATH}")

if __name__ == "__main__":
    main()