import pandas as pd
from pathlib import Path

# ==========================================
# 1. PATH
# ==========================================

BASE_DIR = Path("data/raw/nutrition/sr_legacy")

FOOD_PATH = BASE_DIR / "food.csv"
NUTRIENT_PATH = BASE_DIR / "nutrient.csv"
FOOD_NUTRIENT_PATH = BASE_DIR / "food_nutrient.csv"

# ==========================================
# 2. LOAD DATA
# ==========================================

food = pd.read_csv(FOOD_PATH)
nutrient = pd.read_csv(NUTRIENT_PATH)
food_nutrient = pd.read_csv(FOOD_NUTRIENT_PATH)

total_foods = food["fdc_id"].nunique()

print("=" * 75)
print("MOM-U | SR LEGACY PRIORITY NUTRIENT AUDIT")
print("=" * 75)

print(f"Total foods          : {total_foods:,}")
print(f"Total nutrient types : {nutrient['id'].nunique():,}")
print(f"Total nutrient records: {len(food_nutrient):,}")

# ==========================================
# 3. PRIORITY NUTRIENT MAPPING
# ==========================================

priority_nutrients = {
    "Energy": 1008,
    "Protein": 1003,
    "Total lipid (fat)": 1004,
    "Carbohydrate": 1005,
    "Fiber": 1079,

    "Calcium": 1087,
    "Iron": 1089,
    "Zinc": 1095,
    "Magnesium": 1090,
    "Iodine": 1100,
    "Selenium": 1103,
    "Potassium": 1092,
    "Phosphorus": 1091,
    "Sodium": 1093,

    "Folate": 1177,
    "Vitamin A RAE": 1106,
    "Vitamin B1": 1165,
    "Vitamin B2": 1166,
    "Vitamin B3": 1167,
    "Vitamin B6": 1175,
    "Vitamin B12": 1178,
    "Vitamin C": 1162,
    "Vitamin D": 1114,
    "Vitamin E": 1109,
    "Vitamin K": 1185,

    "Choline": 1180,
}

# ==========================================
# 4. AUDIT EACH NUTRIENT
# ==========================================

results = []

for label, nutrient_id in priority_nutrients.items():

    nutrient_info = nutrient[
        nutrient["id"] == nutrient_id
    ]

    if nutrient_info.empty:
        print(f"WARNING: {label} ID {nutrient_id} not found")
        continue

    info = nutrient_info.iloc[0]

    records = food_nutrient[
        food_nutrient["nutrient_id"] == nutrient_id
    ].copy()

    available_foods = records["fdc_id"].nunique()

    coverage = (
        available_foods / total_foods * 100
        if total_foods else 0
    )

    results.append({
        "priority_name": label,
        "nutrient_id": nutrient_id,
        "official_name": info["name"],
        "unit": info["unit_name"],
        "available_foods": available_foods,
        "coverage_percent": round(coverage, 2),
        "min_amount": records["amount"].min(),
        "max_amount": records["amount"].max(),
        "zero_values": (records["amount"] == 0).sum(),
        "negative_values": (records["amount"] < 0).sum(),
    })

# ==========================================
# 5. DISPLAY RESULTS
# ==========================================

result_df = pd.DataFrame(results)

print("\n" + "=" * 75)
print("PRIORITY NUTRIENT COVERAGE")
print("=" * 75)

print(
    result_df.to_string(
        index=False,
        max_rows=None
    )
)

# ==========================================
# 6. DATA INTEGRITY CHECK
# ==========================================

print("\n" + "=" * 75)
print("DATA INTEGRITY CHECK")
print("=" * 75)

print(
    "Duplicate food-nutrient pairs:",
    food_nutrient.duplicated(
        subset=["fdc_id", "nutrient_id"]
    ).sum()
)

print(
    "Missing food IDs:",
    food_nutrient["fdc_id"].isna().sum()
)

print(
    "Missing nutrient IDs:",
    food_nutrient["nutrient_id"].isna().sum()
)

print(
    "Missing nutrient amounts:",
    food_nutrient["amount"].isna().sum()
)

print(
    "Unknown food references:",
    (~food_nutrient["fdc_id"].isin(food["fdc_id"])).sum()
)

print(
    "Unknown nutrient references:",
    (~food_nutrient["nutrient_id"].isin(nutrient["id"])).sum()
)

# ==========================================
# 7. EXPORT AUDIT
# ==========================================

output_path = Path(
    "data/processed/nutrition/priority_nutrient_audit.csv"
)

result_df.to_csv(output_path, index=False)

print("\nAudit saved to:", output_path)
