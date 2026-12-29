import pandas as pd
from pathlib import Path

base = Path("data/raw/nutrition/foundation")

for path in sorted(base.glob("*.csv")):
    df = pd.read_csv(path, nrows=5)

    print("\n" + "=" * 65)
    print("FILE:", path.name)
    print("COLUMNS:", df.columns.tolist())

    # Hitung jumlah baris sebenarnya
    total_rows = sum(
        1 for _ in open(path, encoding="utf-8")
    ) - 1

    print("TOTAL ROWS:", total_rows)
