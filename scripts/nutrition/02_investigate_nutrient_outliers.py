import pandas as pd
from pathlib import Path

BASE = Path("data/raw/nutrition/sr_legacy")

food = pd.read_csv(BASE / "food.csv")
nutrient = pd.read_csv(BASE / "nutrient.csv")
food_nutrient = pd.read_csv(BASE / "food_nutrient.csv")

# Nutrisi yang perlu diperiksa
target_ids = {
    1008: "Energy",
    1087: "Calcium",
    1089: "Iron",
    1093: "Sodium",
    1103: "Selenium",
    1106: "Vitamin A RAE",
    1162: "Vitamin C",
    1177: "Folate",
    1180: "Choline",
}

# Gabungkan data nutrisi dan nama makanan
merged = food_nutrient.merge(
    food[["fdc_id", "description"]],
    on="fdc_id",
    how="left"
)

merged = merged.merge(
    nutrient[["id", "name", "unit_name"]],
    left_on="nutrient_id",
    right_on="id",
    how="left"
)

for nutrient_id, label in target_ids.items():

    subset = merged[
        merged["nutrient_id"] == nutrient_id
    ].copy()

    if subset.empty:
        print(f"\n{label}: No records")
        continue

    print("\n" + "=" * 80)
    print(f"NUTRIENT: {label}")
    print(f"UNIT: {subset['unit_name'].iloc[0]}")

    print("\nTOP 10 HIGHEST VALUES")

    print(
        subset.nlargest(10, "amount")[
            ["description", "amount"]
        ].to_string(index=False)
    )

    print("\nTOP 10 LOWEST VALUES")

    print(
        subset.nsmallest(10, "amount")[
            ["description", "amount"]
        ].to_string(index=False)
    )
