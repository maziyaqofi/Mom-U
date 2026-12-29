import pandas as pd
from pathlib import Path

BASE = Path("data/processed/nutrition/audit")

foods = pd.read_csv(
    BASE / "refined_food_catalog.csv"
)

# Keywords untuk mencari kandidat yang perlu diperiksa
review_keywords = [
    "sausage",
    "bacon",
    "ham",
    "luncheon meat",
    "hot dog",
    "jerky",
    "candy",
    "chocolate",
    "cookie",
    "cracker",
    "chips",
    "syrup",
    "soda",
    "sweetened",
    "instant",
    "fried",
    "breaded",
    "fast food",
    "processed cheese",
    "ice cream"
]

candidate = foods[
    foods["review_status"] == "candidate"
].copy()

candidate["description_lower"] = (
    candidate["description"].str.lower()
)

print("=" * 75)
print("MOM-U | CANDIDATE FOOD MANUAL REVIEW")
print("=" * 75)

for keyword in review_keywords:

    matches = candidate[
        candidate["description_lower"].str.contains(
            keyword,
            regex=False,
            na=False
        )
    ]

    print(f"\n{keyword.upper()} ({len(matches)} records)")

    if not matches.empty:
        print(
            matches["description"]
            .head(10)
            .to_string(index=False)
        )

print("\n" + "=" * 75)
print("TOTAL CANDIDATES:", len(candidate))
print("=" * 75)
