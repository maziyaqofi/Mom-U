import pandas as pd
from pathlib import Path

# ============================================================
# 1. PATH
# ============================================================

INPUT = Path("data/processed/nutrition/audit/candidate_foods.csv")
OUTPUT = Path("data/processed/nutrition/audit")

foods = pd.read_csv(INPUT)
foods["description"] = foods["description"].fillna("")

# ============================================================
# 2. CLASSIFICATION KEYWORDS
# ============================================================

processed_keywords = [
    "canned", "frozen", "dried", "powder",
    "dehydrated", "smoked", "salted", "pickled",
    "fermented", "preserved", "instant",
    "ready-to-eat", "ready-to-heat"
]

restaurant_keywords = [
    "restaurant", "fast food", "mcdonald",
    "burger king", "wendy's", "denny's",
    "subway", "pizza hut", "taco bell"
]

babyfood_keywords = [
    "babyfood", "baby food", "infant formula"
]

snack_keywords = [
    "snack", "chips", "crackers", "candy",
    "cookies", "popcorn", "pretzel"
]

beverage_keywords = [
    "beverage", "juice", "drink", "soda",
    "coffee", "tea", "smoothie"
]

# ============================================================
# 3. HELPER FUNCTIONS
# ============================================================

def contains_keyword(text, keywords):
    text = text.lower()
    return any(keyword in text for keyword in keywords)


def classify_processing(description):

    text = description.lower()

    if contains_keyword(text, ["raw", "uncooked"]):
        return "raw"

    if contains_keyword(text, ["boiled", "cooked", "roasted",
                               "baked", "fried", "steamed",
                               "grilled", "broiled", "sauteed"]):
        return "cooked"

    if contains_keyword(text, ["dried", "dehydrated", "powder"]):
        return "dried"

    if contains_keyword(text, ["canned", "preserved"]):
        return "canned"

    if contains_keyword(text, ["frozen"]):
        return "frozen"

    if contains_keyword(text, ["smoked", "salted", "pickled",
                               "fermented"]):
        return "preserved_or_fermented"

    return "unspecified"


def classify_context(description):

    flags = []

    if contains_keyword(description, restaurant_keywords):
        flags.append("restaurant_food")

    if contains_keyword(description, babyfood_keywords):
        flags.append("baby_food")

    if contains_keyword(description, snack_keywords):
        flags.append("snack_or_confectionery")

    if contains_keyword(description, beverage_keywords):
        flags.append("beverage")

    if not flags:
        flags.append("other_or_whole_food")

    return "; ".join(flags)


def determine_review_status(context):

    excluded_contexts = [
        "restaurant_food",
        "baby_food",
        "snack_or_confectionery",
        "beverage"
    ]

    if any(item in context for item in excluded_contexts):
        return "needs_review"

    return "candidate"


# ============================================================
# 4. APPLY CLASSIFICATION
# ============================================================

foods["processing_state"] = foods["description"].apply(
    classify_processing
)

foods["food_context"] = foods["description"].apply(
    classify_context
)

foods["review_status"] = foods["food_context"].apply(
    determine_review_status
)

# Keep all records; no permanent deletion
foods["is_candidate"] = foods["review_status"].eq("candidate")

# ============================================================
# 5. SUMMARY
# ============================================================

print("=" * 75)
print("MOM-U | FOOD CATALOG REFINEMENT AUDIT")
print("=" * 75)

print("\nPROCESSING STATE")
print(foods["processing_state"].value_counts().to_string())

print("\nFOOD CONTEXT")
print(foods["food_context"].value_counts().to_string())

print("\nREVIEW STATUS")
print(foods["review_status"].value_counts().to_string())

print("\nSAMPLE RECORDS NEEDING REVIEW")

review_samples = foods[
    foods["review_status"] == "needs_review"
]

print(
    review_samples[
        ["description", "candidate_groups", "food_context"]
    ].head(30).to_string(index=False)
)

# ============================================================
# 6. EXPORT
# ============================================================

foods.to_csv(
    OUTPUT / "refined_food_catalog.csv",
    index=False
)

foods[
    foods["review_status"] == "needs_review"
].to_csv(
    OUTPUT / "food_catalog_needs_review.csv",
    index=False
)

foods[
    foods["review_status"] == "candidate"
].to_csv(
    OUTPUT / "food_catalog_candidate.csv",
    index=False
)

print("\nAUDIT COMPLETED")
print(f"Total records: {len(foods)}")
print(f"Output directory: {OUTPUT}")
