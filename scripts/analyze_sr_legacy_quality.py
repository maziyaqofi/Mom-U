import pandas as pd
from pathlib import Path

base = Path("data/raw/nutrition/sr_legacy")

food = pd.read_csv(base / "food.csv")
food_nutrient = pd.read_csv(base / "food_nutrient.csv")
nutrient = pd.read_csv(base / "nutrient.csv")
category = pd.read_csv(base / "food_category.csv")

# 1. Food data type
print("\n=== FOOD DATA TYPE ===")
print(food["data_type"].value_counts(dropna=False))

# 2. Food category distribution
print("\n=== FOOD CATEGORY ===")
food_category = food.merge(
    category,
    left_on="food_category_id",
    right_on="id",
    how="left"
)

print(
    food_category["description_y"]
    .value_counts(dropna=False)
    .head(20)
)

# 3. Nutrient master
print("\n=== NUTRIENT MASTER ===")
print(
    nutrient[
        ["id", "name", "unit_name", "nutrient_nbr"]
    ].to_string(index=False)
)

# 4. Important nutrients
important_nutrients = [
    "Energy",
    "Protein",
    "Total lipid (fat)",
    "Carbohydrate, by difference",
    "Fiber, total dietary",
    "Calcium, Ca",
    "Iron, Fe",
    "Folate, total",
    "Vitamin C, total ascorbic acid",
    "Vitamin D (D2 + D3)",
]

print("\n=== IMPORTANT NUTRIENT COVERAGE ===")

for name in important_nutrients:
    matched = nutrient[
        nutrient["name"].str.contains(
            name, case=False, regex=False, na=False
        )
    ]

    for _, row in matched.iterrows():
        count = food_nutrient[
            food_nutrient["nutrient_id"] == row["id"]
        ].shape[0]

        print(
            f"{row['name']} | "
            f"Unit: {row['unit_name']} | "
            f"Records: {count}"
        )

# 5. Missing values in important tables
print("\n=== MISSING VALUES ===")
print("Food:")
print(food.isnull().sum())

print("\nFood nutrient:")
print(
    food_nutrient[
        ["fdc_id", "nutrient_id", "amount"]
    ].isnull().sum()
)
