import pandas as pd
from pathlib import Path

BASE = Path("data/processed/nutrition/audit")

df = pd.read_csv(
    BASE / "classified_food_catalog.csv"
)

# Keywords yang mengindikasikan produk olahan
processed_terms = [
    "bread", "bagel", "cracker", "granola bar",
    "cookie", "cake", "pie", "pastry",
    "sausage", "bacon", "ham", "luncheon meat",
    "jerky", "candy", "candies", "chocolate",
    "pudding", "ice cream", "sherbet",
    "chips", "snack", "biscuit", "waffle",
    "nugget", "breaded", "fried chicken"
]

# Makanan yang terindikasi produk olahan
pattern = "|".join(processed_terms)

possible_misclassified = df[
    (df["processing_level"] == "minimally_processed")
    &
    (df["description"].str.contains(
        pattern,
        case=False,
        na=False
    ))
].copy()

# Audit kandidat yang masih belum jelas bentuknya
unspecified_candidates = df[
    (df["review_status_v2"] == "candidate")
    &
    (df["food_form"] == "unspecified")
].copy()

print("=" * 75)
print("MOM-U | CLASSIFICATION ERROR AUDIT")
print("=" * 75)

print("\n1. POSSIBLE MISCLASSIFIED PROCESSED FOODS")
print(f"Total: {len(possible_misclassified)}")

print(
    possible_misclassified[
        ["description", "food_context", "food_form",
         "processing_level", "review_status_v2"]
    ].head(100).to_string(index=False)
)

print("\n2. CANDIDATES WITH UNSPECIFIED FOOD FORM")
print(f"Total: {len(unspecified_candidates)}")

print(
    unspecified_candidates[
        ["description", "food_context",
         "processing_level", "review_status_v2"]
    ].head(100).to_string(index=False)
)

# Export for manual inspection
possible_misclassified.to_csv(
    BASE / "possible_misclassified_foods.csv",
    index=False
)

unspecified_candidates.to_csv(
    BASE / "unspecified_candidate_foods.csv",
    index=False
)

print("\nAUDIT COMPLETED")
