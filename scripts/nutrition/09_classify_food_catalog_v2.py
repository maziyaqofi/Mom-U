import pandas as pd
from pathlib import Path

# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE = Path("data/processed/nutrition/audit")

INPUT = BASE / "refined_food_catalog.csv"
OUTPUT = BASE / "classified_food_catalog_v2.csv"

df = pd.read_csv(INPUT)
df["description"] = df["description"].fillna("")
df["text"] = df["description"].str.lower()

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

COMPOSITE_TERMS = [
    "pie,", "pastry", "sandwich", "pizza",
    "burger", "casserole", "lasagna",
    "macaroni and cheese", "granola bar",
    "breakfast bar", "quesadilla",
    "empanada", "pupusa", "prepared meal"
]

PROCESSED_TERMS = [
    "bread", "bagel", "cracker", "cookie",
    "sausage", "bacon", "luncheon meat",
    "jerky", "candy", "candies", "chocolate",
    "pudding", "ice cream", "sherbet",
    "chips", "pretzel", "biscuit",
    "waffle", "nugget", "breaded",
    "smoked", "cured", "frankfurter",
    "bologna", "salami"
]

WHOLE_FOOD_TERMS = [
    "fruit", "vegetable", "spinach",
    "broccoli", "carrot", "banana",
    "orange", "apple", "avocado",
    "beef,", "chicken,", "pork, fresh",
    "fish,", "salmon", "egg,",
    "tofu", "tempeh", "beans",
    "lentils", "rice,", "oats",
    "nuts,", "seeds,"
]

DRIED_TERMS = [
    "dried", "dehydrated", "powder"
]

FROZEN_TERMS = [
    "frozen"
]

CANNED_TERMS = [
    "canned"
]

PRESERVED_TERMS = [
    "cured", "smoked", "pickled",
    "fermented", "salted"
]

COOKED_TERMS = [
    "boiled", "roasted", "baked",
    "fried", "steamed", "grilled",
    "broiled", "pan-fried", "sauteed",
    "microwaved", "cooked"
]

RAW_TERMS = [
    "raw", "fresh", "uncooked"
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

    if has_term(text, COMPOSITE_TERMS):
        return "composite_dish"

    if has_term(text, PROCESSED_TERMS):
        return "processed_product"

    if has_term(text, WHOLE_FOOD_TERMS):
        return "whole_food"

    return "unknown"


# ============================================================
# 5. FOOD FORM
# ============================================================

def classify_form(text):

    if has_term(text, DRIED_TERMS):
        return "dried"

    if has_term(text, FROZEN_TERMS):
        return "frozen"

    if has_term(text, CANNED_TERMS):
        return "canned"

    if has_term(text, PRESERVED_TERMS):
        return "preserved"

    if has_term(text, RAW_TERMS):
        return "fresh_raw"

    if has_term(text, COOKED_TERMS):
        return "cooked"

    return "unspecified"


# ============================================================
# 6. PROCESSING LEVEL
# ============================================================

def classify_processing(context, form):

    if context in [
        "restaurant_food",
        "baby_food",
        "composite_dish"
    ]:
        return "unknown"

    if context == "processed_product":
        return "processed"

    if context == "whole_food":
        if form in ["dried", "frozen", "canned", "preserved"]:
            return "processed"

        return "minimally_processed"

    return "unknown"


# ============================================================
# 7. CONFIDENCE
# ============================================================

def classify_confidence(context, form):

    if context == "unknown":
        return "low"

    if context in [
        "restaurant_food",
        "baby_food",
        "composite_dish"
    ]:
        return "medium"

    if form == "unspecified":
        return "medium"

    return "high"


# ============================================================
# 8. REVIEW STATUS
# ============================================================

def classify_review(context, confidence):

    if context == "unknown":
        return "needs_review"

    if confidence == "low":
        return "needs_review"

    if context in [
        "restaurant_food",
        "baby_food",
        "composite_dish"
    ]:
        return "needs_review"

    return "candidate"


# ============================================================
# 9. APPLY CLASSIFICATION
# ============================================================

df["food_context_v2"] = df["text"].apply(
    classify_context
)

df["food_form_v2"] = df["text"].apply(
    classify_form
)

df["processing_level_v2"] = df.apply(
    lambda row: classify_processing(
        row["food_context_v2"],
        row["food_form_v2"]
    ),
    axis=1
)

df["classification_confidence"] = df.apply(
    lambda row: classify_confidence(
        row["food_context_v2"],
        row["food_form_v2"]
    ),
    axis=1
)

df["review_status_v2"] = df.apply(
    lambda row: classify_review(
        row["food_context_v2"],
        row["classification_confidence"]
    ),
    axis=1
)

# ============================================================
# 10. SUMMARY
# ============================================================

print("=" * 75)
print("MOM-U | FOOD CATALOG CLASSIFICATION V2")
print("=" * 75)

for column in [
    "food_context_v2",
    "food_form_v2",
    "processing_level_v2",
    "classification_confidence",
    "review_status_v2"
]:
    print(f"\n{column.upper()}")
    print(df[column].value_counts().to_string())

print("\nSAMPLE UNKNOWN FOOD CONTEXT")

print(
    df[df["food_context_v2"] == "unknown"][
        ["description", "food_form_v2"]
    ].head(30).to_string(index=False)
)

# ============================================================
# 11. EXPORT
# ============================================================

df.drop(columns=["text"]).to_csv(
    OUTPUT,
    index=False
)

print("\nCLASSIFICATION COMPLETED")
print(f"Total records: {len(df)}")
print(f"Output: {OUTPUT}")
