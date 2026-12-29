import pandas as pd
from pathlib import Path

BASE = Path("data/raw/nutrition/sr_legacy")

food = pd.read_csv(BASE / "food.csv")
category = pd.read_csv(BASE / "food_category.csv")

# Gabungkan makanan dengan kategorinya
df = food.merge(
    category,
    left_on="food_category_id",
    right_on="id",
    how="left",
    suffixes=("", "_category")
)

print("=" * 70)
print("FOOD CATALOG AUDIT - USDA SR LEGACY")
print("=" * 70)

print("\n1. TOTAL DATA")
print(f"Total foods: {len(df)}")
print(f"Unique food descriptions: {df['description'].nunique()}")

print("\n2. DUPLICATE FOOD NAMES")
duplicates = df[df.duplicated("description", keep=False)]

print(f"Duplicate records: {len(duplicates)}")

if not duplicates.empty:
    print(
        duplicates[
            ["fdc_id", "description", "food_category_id"]
        ].sort_values("description").to_string(index=False)
    )

print("\n3. FOOD CATEGORY DISTRIBUTION")

category_distribution = (
    df.groupby("description_category")
    .size()
    .sort_values(ascending=False)
)

print(category_distribution.to_string())

print("\n4. FOOD KEYWORD EXPLORATION")

keywords = [
    "egg", "milk", "fish", "chicken", "beef",
    "spinach", "broccoli", "tofu", "tempeh",
    "beans", "lentils", "rice", "banana",
    "orange", "yogurt", "salmon"
]

for keyword in keywords:
    result = df[
        df["description"].str.contains(
            keyword,
            case=False,
            na=False
        )
    ]

    print(f"\n{keyword.upper()} ({len(result)} results)")

    print(
        result["description"]
        .head(10)
        .to_string(index=False)
    )