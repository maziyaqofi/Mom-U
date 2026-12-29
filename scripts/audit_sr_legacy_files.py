import pandas as pd
from pathlib import Path

base = Path("data/raw/nutrition/sr_legacy")

for path in sorted(base.glob("*.csv")):
    df = pd.read_csv(path, nrows=5)

    total_rows = sum(
        1 for _ in open(path, encoding="utf-8")
    ) - 1

    print("\n" + "=" * 65)
    print("FILE:", path.name)
    print("COLUMNS:", df.columns.tolist())
    print("TOTAL ROWS:", total_rows)
