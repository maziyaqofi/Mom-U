import pandas as pd
from pathlib import Path

path = Path(
    "data/raw/nutrition/foundation/Download API Field Descriptions.xlsx"
)

df = pd.read_excel(path, sheet_name="Field Descriptions")

# Bersihkan nama kolom
df.columns = df.columns.astype(str).str.strip()

print("Actual columns:", df.columns.tolist())

# Gunakan tiga kolom pertama berdasarkan posisinya
df = df.iloc[:, :3].copy()
df.columns = ["table_file", "field", "definition"]

# Isi nama tabel ke bawah karena dokumentasi menggunakan merged/blank cells
df["table_file"] = df["table_file"].ffill()

keywords = [
    "food_nutrient",
    "sub_sample_result",
    "foundation_food",
    "nutrient",
    "food_nutrient_id",
    "fdc_id",
    "adjusted_amount",
]

for keyword in keywords:
    mask = df.astype(str).apply(
        lambda col: col.str.contains(
            keyword, case=False, na=False
        )
    ).any(axis=1)

    result = df.loc[mask]

    print("\n" + "=" * 80)
    print("KEYWORD:", keyword)

    if result.empty:
        print("Tidak ditemukan.")
    else:
        print(result.to_string(index=False))
