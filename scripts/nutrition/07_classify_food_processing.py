import pandas as pd
from pathlib import Path

# ============================================================
# 1. PATH
# ============================================================

BASE = Path("data/processed/nutrition/audit")

INPUT = BASE / "refined_food_catalog.csv"
OUTPUT = BASE / "classified_food_catalog.csv"

df = pd.read_csv(INPUT)
df["description"] = df["description"].fillna("")
df["description_lower"] = df["description"].str.lower()

# ============================================================
# 2. KEYWORD RULES
# ============================================================

RESTAURANT_TERMS = [
    "restaurant,", "school lunch,", "fast food",
    "mcdonald", "burger king", "wendy's",
    "denny's", "subway,", "t.g.i. friday"
]

BABY_TERMS = [
    "babyfood", "baby food", "infant formula"
]

ULTRA_PROCESSED_TERMS = [
    "candy", "candies", "soft drink",
    "soda", "carbonated", "instant pudding",
    "confectionery", "snack food",
    "flavored drink", "breakfast biscuit"
]

PROCESSED_MEAT_TERMS = [
    "cured", "luncheon meat", "frankfurter",
    "hot dog", "bologna", "salami",
    "bacon", "ham, cured", "smoked sausage"
]

PRESERVATION_TERMS = [
    "canned", "pickled", "preserved",
    "fermented", "smoked", "salted"
]

DRIED_TERMS = [
    "dried", "dehydrated", "powder"
]

FROZEN_TERMS = [
    "frozen"
]

COOKING_TERMS = [
    "boiled", "roasted", "baked", "fried",
    "steamed", "grilled", "broiled",
    "pan-fried", "sauteed", "microwaved"
]

# ============================================================
# 3. HELPER
# ============================================================

def has_term(text, terms):
    return any(term in text for term in terms)


# ============================================================
# 4. FOOD CONTEXT
# ============================================================

def classify_context(text):

    if has_term(text, RESTAURANT_TERMS):
        return "restaurant_food"

    if has_term(text, BABY_TERMS):
        return "baby_food"

    if has_term(text, ULTRA_PROCESSED_TERMS):
        return "processed_product"

    if has_term(text, PROCESSED_MEAT_TERMS):
        return "processed_meat"

    return "whole_food_or_basic_ingredient"


# ============================================================
# 5. FOOD FORM
# ============================================================

def classify_form(text):

    if has_term(text, DRIED_TERMS):
        return "dried"

    if has_term(text, FROZEN_TERMS):
        return "frozen"

    if has_term(text, ["canned"]):
        return "canned"

    if has_term(text, ["raw", "fresh"]):
        return "fresh_or_raw"

    return "unspecified"


# ============================================================
# 6. PROCESSING METHOD
# ============================================================

def classify_method(text):

    if has_term(text, PRESERVATION_TERMS):
        return "preserved_or_fermented"

    if has_term(text, COOKING_TERMS):
        return "cooked"

    return "not_specified"


# ============================================================
# 7. PROCESSING LEVEL
# ============================================================

def classify_processing_level(context, form):

    if context in [
        "restaurant_food",
        "baby_food",
        "processed_product"
    ]:
        return "ultra_processed_or_composite"

    if context == "processed_meat":
        return "processed"

    if form in ["dried", "frozen", "canned"]:
        return "processed"

    if context == "whole_food_or_basic_ingredient":
        return "minimally_processed"

    return "unknown"


# ============================================================
# 8. REVIEW STATUS
# ============================================================

def classify_review_status(context, form):

    if context in [
        "restaurant_food",
        "baby_food",
        "processed_product",
        "processed_meat"
    ]:
        return "needs_review"

    if form == "unspecified":
        return "needs_review"

    return "candidate"


# ============================================================
# 9. APPLY CLASSIFICATION
# ============================================================

df["food_context"] = df["description_lower"].apply(
    classify_context
)

df["food_form"] = df["description_lower"].apply(
    classify_form
)

df["processing_method"] = df["description_lower"].apply(
    classify_method
)

df["processing_level"] = df.apply(
    lambda row: classify_processing_level(
        row["food_context"],
        row["food_form"]
    ),
    axis=1
)

df["review_status_v2"] = df.apply(
    lambda row: classify_review_status(
        row["food_context"],
        row["food_form"]
    ),
    axis=1
)

# ============================================================
# 10. SUMMARY
# ============================================================

print("=" * 75)
print("MOM-U | FOOD PROCESSING CLASSIFICATION")
print("=" * 75)

print("\nFOOD CONTEXT")
print(df["food_context"].value_counts().to_string())

print("\nFOOD FORM")
print(df["food_form"].value_counts().to_string())

print("\nPROCESSING METHOD")
print(df["processing_method"].value_counts().to_string())

print("\nPROCESSING LEVEL")
print(df["processing_level"].value_counts().to_string())

print("\nREVIEW STATUS")
print(df["review_status_v2"].value_counts().to_string())

print("\nSAMPLE NEEDS REVIEW")

print(
    df[df["review_status_v2"] == "needs_review"][
        [
            "description",
            "food_context",
            "food_form",
            "processing_level"
        ]
    ].head(30).to_string(index=False)
)

# ============================================================
# 11. EXPORT
# ============================================================

df.drop(columns=["description_lower"]).to_csv(
    OUTPUT,
    index=False
)

print("\nCLASSIFICATION COMPLETED")
print(f"Output: {OUTPUT}")
print(f"Total records: {len(df)}")
