import pandas as pd
from pathlib import Path

# ============================================================
# 1. PATH CONFIGURATION
# ============================================================

BASE = Path("data/raw/nutrition/sr_legacy")
OUTPUT = Path("data/processed/nutrition/audit")
OUTPUT.mkdir(parents=True, exist_ok=True)

# ============================================================
# 2. LOAD USDA SR LEGACY DATA
# ============================================================

food = pd.read_csv(BASE / "food.csv")
food_nutrient = pd.read_csv(BASE / "food_nutrient.csv")
food_category = pd.read_csv(BASE / "food_category.csv")
nutrient = pd.read_csv(BASE / "nutrient.csv")

print("=" * 75)
print("MOM-U | RECOMMENDED FOOD CANDIDATE AUDIT")
print("=" * 75)

print(f"Total foods: {len(food):,}")
print(f"Total nutrient records: {len(food_nutrient):,}")

# ============================================================
# 3. DEFINE FOOD GROUPS AND KEYWORDS
# ============================================================

food_groups = {
    "animal_protein": [
        "egg", "chicken", "beef", "fish", "salmon",
        "tuna", "shrimp", "prawn", "turkey", "duck",
        "pork", "lamb", "mutton", "crab", "sardine"
    ],

    "plant_protein": [
        "tofu", "tempeh", "soybean", "soy",
        "beans", "lentils", "peas", "chickpea",
        "peanut", "almond", "cashew", "walnut"
    ],

    "vegetables": [
        "spinach", "broccoli", "carrot", "kale",
        "cabbage", "lettuce", "pumpkin", "tomato",
        "sweet potato", "asparagus", "cauliflower"
    ],

    "fruits": [
        "banana", "orange", "apple", "avocado",
        "mango", "papaya", "berries", "strawberry",
        "blueberry", "guava", "melon", "pear"
    ],

    "dairy": [
        "milk", "yogurt", "cheese", "cottage cheese",
        "whey"
    ],

    "grains": [
        "rice", "oats", "oatmeal", "wheat",
        "quinoa", "barley", "whole grain"
    ],

    "healthy_fats": [
        "olive oil", "canola oil", "avocado oil",
        "almond", "walnut", "chia seed",
        "flaxseed", "sunflower seed", "pumpkin seed"
    ]
}

# ============================================================
# 4. IDENTIFY FOOD CANDIDATES
# ============================================================

food["description"] = food["description"].fillna("")

candidate_records = []

for _, row in food.iterrows():

    description = row["description"].lower()

    matched_groups = []

    for group, keywords in food_groups.items():

        if any(keyword in description for keyword in keywords):
            matched_groups.append(group)

    if matched_groups:

        candidate_records.append({
            "fdc_id": row["fdc_id"],
            "description": row["description"],
            "data_type": row["data_type"],
            "food_category_id": row["food_category_id"],
            "candidate_groups": "; ".join(matched_groups)
        })

candidates = pd.DataFrame(candidate_records)

# Add food category descriptions
candidates = candidates.merge(
    food_category[["id", "description"]],
    left_on="food_category_id",
    right_on="id",
    how="left",
    suffixes=("", "_category")
)

candidates = candidates.rename(
    columns={"description_category": "food_category"}
)

candidates = candidates.drop(columns=["id"], errors="ignore")

# ============================================================
# 5. SELECT PRIORITY NUTRIENTS
# ============================================================

priority_nutrients = {
    1008: "energy_kcal",
    1003: "protein_g",
    1004: "total_fat_g",
    1005: "carbohydrate_g",
    1079: "fiber_g",
    1087: "calcium_mg",
    1089: "iron_mg",
    1090: "magnesium_mg",
    1092: "potassium_mg",
    1093: "sodium_mg",
    1177: "folate_ug",
    1106: "vitamin_a_rae_ug",
    1162: "vitamin_c_mg",
    1114: "vitamin_d_ug",
    1178: "vitamin_b12_ug",
    1180: "choline_mg"
}

# ============================================================
# 6. FILTER AND PIVOT NUTRIENT DATA
# ============================================================

selected_nutrients = food_nutrient[
    food_nutrient["nutrient_id"].isin(priority_nutrients)
].copy()

nutrient_pivot = selected_nutrients.pivot(
    index="fdc_id",
    columns="nutrient_id",
    values="amount"
)

nutrient_pivot = nutrient_pivot.rename(
    columns=priority_nutrients
)

nutrient_pivot = nutrient_pivot.reset_index()

# Attach nutrient profiles to candidate foods
candidate_profile = candidates.merge(
    nutrient_pivot,
    on="fdc_id",
    how="left"
)

# ============================================================
# 7. AUDIT NUTRIENT COMPLETENESS
# ============================================================

nutrient_columns = list(priority_nutrients.values())

coverage_records = []

for group in food_groups:

    group_data = candidate_profile[
        candidate_profile["candidate_groups"].str.contains(
            group,
            regex=False,
            na=False
        )
    ]

    for nutrient_name in nutrient_columns:

        available = group_data[nutrient_name].notna().sum()
        total = len(group_data)

        coverage_records.append({
            "food_group": group,
            "nutrient": nutrient_name,
            "total_foods": total,
            "available_records": available,
            "missing_records": total - available,
            "coverage_percent": (
                round(available / total * 100, 2)
                if total > 0 else 0
            )
        })

coverage = pd.DataFrame(coverage_records)

# ============================================================
# 8. GENERATE SUMMARY
# ============================================================

print("\n" + "=" * 75)
print("FOOD CANDIDATE SUMMARY")
print("=" * 75)

print(f"Total candidate foods: {len(candidates):,}")

for group in food_groups:

    count = candidate_profile[
        candidate_profile["candidate_groups"].str.contains(
            group,
            regex=False,
            na=False
        )
    ].shape[0]

    print(f"{group:20s}: {count:,}")

print("\n" + "=" * 75)
print("NUTRIENT COVERAGE BY FOOD GROUP")
print("=" * 75)

for group in food_groups:

    print(f"\n[{group.upper()}]")

    group_coverage = coverage[
        coverage["food_group"] == group
    ]

    print(
        group_coverage[
            ["nutrient", "available_records", "coverage_percent"]
        ].to_string(index=False)
    )

# ============================================================
# 9. EXPORT AUDIT RESULTS
# ============================================================

candidates.to_csv(
    OUTPUT / "candidate_foods.csv",
    index=False
)

candidate_profile.to_csv(
    OUTPUT / "candidate_food_nutrient_profile.csv",
    index=False
)

coverage.to_csv(
    OUTPUT / "candidate_nutrient_coverage.csv",
    index=False
)

print("\n" + "=" * 75)
print("AUDIT COMPLETED")
print("=" * 75)

print(f"Candidate foods: {OUTPUT / 'candidate_foods.csv'}")
print(f"Nutrient profiles: {OUTPUT / 'candidate_food_nutrient_profile.csv'}")
print(f"Nutrient coverage: {OUTPUT / 'candidate_nutrient_coverage.csv'}")
