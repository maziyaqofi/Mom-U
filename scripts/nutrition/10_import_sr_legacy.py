from pathlib import Path
import sqlite3
import sys

# Add project root to Python module search path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from app.database.connection import get_connection

# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_ROOT / "data/raw/nutrition/sr_legacy"
CLASSIFICATION_FILE = (
    PROJECT_ROOT
    / "data/processed/nutrition/audit/classified_food_catalog_v2.csv"
)

SOURCE_CODE = "USDA_SR_LEGACY"
SOURCE_NAME = "USDA FoodData Central - SR Legacy"
SOURCE_VERSION = "SR Legacy"

CHUNK_SIZE = 50_000


# ============================================================
# HELPERS
# ============================================================

def clean_value(value):
    """Convert pandas missing values to Python None."""
    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        return value.item()

    return value


def load_csv(filename):
    path = RAW_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    return pd.read_csv(path)


def check_required_columns(df, required_columns, filename):
    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(
            f"{filename} is missing columns: {sorted(missing)}"
        )


def get_source_id(connection):
    connection.execute("""
        INSERT OR IGNORE INTO nutrition_sources (
            source_code,
            source_name,
            version,
            description
        )
        VALUES (?, ?, ?, ?)
    """, (
        SOURCE_CODE,
        SOURCE_NAME,
        SOURCE_VERSION,
        "USDA Standard Reference Legacy food composition dataset."
    ))

    row = connection.execute("""
        SELECT id
        FROM nutrition_sources
        WHERE source_code = ?
    """, (SOURCE_CODE,)).fetchone()

    return row["id"]


# ============================================================
# IMPORT FOOD CATEGORIES
# ============================================================

def import_food_categories(connection, source_id):
    df = load_csv("food_category.csv")

    check_required_columns(
        df,
        ["id", "code", "description"],
        "food_category.csv"
    )

    rows = [
        (
            source_id,
            int(row.id),
            clean_value(row.code),
            row.description,
        )
        for row in df.itertuples(index=False)
    ]

    connection.executemany("""
        INSERT OR IGNORE INTO food_categories (
            source_id,
            source_category_id,
            category_code,
            description
        )
        VALUES (?, ?, ?, ?)
    """, rows)

    print(f"Food categories processed: {len(rows):,}")


# ============================================================
# IMPORT MEASURE UNITS
# ============================================================

def import_measure_units(connection, source_id):
    df = load_csv("measure_unit.csv")

    check_required_columns(
        df,
        ["id", "name"],
        "measure_unit.csv"
    )

    rows = [
        (
            source_id,
            int(row.id),
            row.name,
        )
        for row in df.itertuples(index=False)
    ]

    connection.executemany("""
        INSERT OR IGNORE INTO measure_units (
            source_id,
            source_unit_id,
            unit_name
        )
        VALUES (?, ?, ?)
    """, rows)

    print(f"Measure units processed: {len(rows):,}")


# ============================================================
# IMPORT FOODS
# ============================================================

def import_foods(connection, source_id):
    df = load_csv("food.csv")

    check_required_columns(
        df,
        [
            "fdc_id",
            "data_type",
            "description",
            "food_category_id",
            "publication_date",
        ],
        "food.csv"
    )

    category_map = {
        row["source_category_id"]: row["id"]
        for row in connection.execute("""
            SELECT id, source_category_id
            FROM food_categories
            WHERE source_id = ?
        """, (source_id,))
    }

    rows = []

    for row in df.itertuples(index=False):
        category_id = clean_value(row.food_category_id)

        if category_id is not None:
            category_id = category_map.get(int(category_id))

        rows.append((
            source_id,
            int(row.fdc_id),
            clean_value(row.data_type),
            row.description,
            category_id,
            clean_value(row.publication_date),
        ))

    connection.executemany("""
        INSERT OR IGNORE INTO foods (
            source_id,
            source_food_id,
            data_type,
            description,
            category_id,
            publication_date
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, rows)

    print(f"Foods processed: {len(rows):,}")


# ============================================================
# IMPORT NUTRIENTS MASTER
# ============================================================

def import_nutrients(connection, source_id):
    df = load_csv("nutrient.csv")

    check_required_columns(
        df,
        ["id", "name", "unit_name", "nutrient_nbr", "rank"],
        "nutrient.csv"
    )

    rows = [
        (
            source_id,
            int(row.id),
            row.name,
            clean_value(row.unit_name),
            clean_value(row.nutrient_nbr),
            clean_value(row.rank),
        )
        for row in df.itertuples(index=False)
    ]

    connection.executemany("""
        INSERT OR IGNORE INTO nutrients (
            source_id,
            source_nutrient_id,
            name,
            unit_name,
            nutrient_nbr,
            nutrient_rank
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, rows)

    print(f"Nutrients processed: {len(rows):,}")


# ============================================================
# IMPORT FOOD NUTRIENTS
# ============================================================

def import_food_nutrients(connection):
    path = RAW_DIR / "food_nutrient.csv"

    if not path.exists():
        raise FileNotFoundError(path)

    food_map = {
        row["source_food_id"]: row["id"]
        for row in connection.execute("""
            SELECT id, source_food_id
            FROM foods
            WHERE source_id = (
                SELECT id FROM nutrition_sources
                WHERE source_code = ?
            )
        """, (SOURCE_CODE,))
    }

    nutrient_map = {
        row["source_nutrient_id"]: row["id"]
        for row in connection.execute("""
            SELECT id, source_nutrient_id
            FROM nutrients
            WHERE source_id = (
                SELECT id FROM nutrition_sources
                WHERE source_code = ?
            )
        """, (SOURCE_CODE,))
    }

    total = 0

    for chunk in pd.read_csv(path, chunksize=CHUNK_SIZE):
        rows = []

        for row in chunk.itertuples(index=False):
            food_id = food_map.get(int(row.fdc_id))
            nutrient_id = nutrient_map.get(int(row.nutrient_id))

            if food_id is None or nutrient_id is None:
                raise ValueError(
                    "Unresolved food/nutrient reference: "
                    f"fdc_id={row.fdc_id}, "
                    f"nutrient_id={row.nutrient_id}"
                )

            rows.append((
                food_id,
                nutrient_id,
                int(row.id),
                clean_value(row.amount),
                clean_value(row.data_points),
                clean_value(row.derivation_id),
                clean_value(row.min),
                clean_value(row.max),
                clean_value(row.median),
                clean_value(row.footnote),
                clean_value(row.min_year_acquired),
            ))

        connection.executemany("""
            INSERT OR IGNORE INTO food_nutrients (
                food_id,
                nutrient_id,
                source_record_id,
                amount,
                data_points,
                derivation_id,
                min_value,
                max_value,
                median_value,
                footnote,
                min_year_acquired
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, rows)

        total += len(rows)
        print(f"Food nutrient rows processed: {total:,}", end="\r")

    print(f"\nFood nutrient rows processed: {total:,}")


# ============================================================
# IMPORT FOOD PORTIONS
# ============================================================

def import_food_portions(connection):
    df = load_csv("food_portion.csv")

    check_required_columns(
        df,
        [
            "id",
            "fdc_id",
            "seq_num",
            "amount",
            "measure_unit_id",
            "portion_description",
            "modifier",
            "gram_weight",
            "data_points",
            "footnote",
            "min_year_acquired",
        ],
        "food_portion.csv"
    )

    food_map = {
        row["source_food_id"]: row["id"]
        for row in connection.execute("""
            SELECT id, source_food_id
            FROM foods
            WHERE source_id = (
                SELECT id FROM nutrition_sources
                WHERE source_code = ?
            )
        """, (SOURCE_CODE,))
    }

    unit_map = {
        row["source_unit_id"]: row["id"]
        for row in connection.execute("""
            SELECT id, source_unit_id
            FROM measure_units
            WHERE source_id = (
                SELECT id FROM nutrition_sources
                WHERE source_code = ?
            )
        """, (SOURCE_CODE,))
    }

    rows = []

    for row in df.itertuples(index=False):
        food_id = food_map.get(int(row.fdc_id))

        if food_id is None:
            raise ValueError(
                f"Unknown food in food_portion: {row.fdc_id}"
            )

        source_unit_id = clean_value(row.measure_unit_id)

        unit_id = (
            unit_map.get(int(source_unit_id))
            if source_unit_id is not None
            else None
        )

        rows.append((
            food_id,
            int(row.id),
            clean_value(row.seq_num),
            clean_value(row.amount),
            unit_id,
            clean_value(row.portion_description),
            clean_value(row.modifier),
            clean_value(row.gram_weight),
            clean_value(row.data_points),
            clean_value(row.footnote),
            clean_value(row.min_year_acquired),
        ))

    connection.executemany("""
        INSERT OR IGNORE INTO food_portions (
            food_id,
            source_portion_id,
            sequence_number,
            amount,
            measure_unit_id,
            portion_description,
            modifier,
            gram_weight,
            data_points,
            footnote,
            min_year_acquired
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, rows)

    print(f"Food portions processed: {len(rows):,}")


# ============================================================
# IMPORT FOOD CLASSIFICATIONS
# ============================================================

def import_food_classifications(connection):
    if not CLASSIFICATION_FILE.exists():
        raise FileNotFoundError(CLASSIFICATION_FILE)

    df = pd.read_csv(CLASSIFICATION_FILE)

    check_required_columns(
        df,
        [
            "fdc_id",
            "candidate_groups",
            "food_context",
            "processing_state",
            "review_status",
            "is_candidate",
            "food_context_v2",
            "food_form_v2",
            "processing_level_v2",
            "classification_confidence",
            "review_status_v2",
        ],
        "classified_food_catalog_v2.csv"
    )

    food_map = {
        row["source_food_id"]: row["id"]
        for row in connection.execute("""
            SELECT id, source_food_id
            FROM foods
            WHERE source_id = (
                SELECT id FROM nutrition_sources
                WHERE source_code = ?
            )
        """, (SOURCE_CODE,))
    }

    rows = []

    for row in df.itertuples(index=False):
        food_id = food_map.get(int(row.fdc_id))

        if food_id is None:
            raise ValueError(
                f"Unknown food in classification: {row.fdc_id}"
            )

        rows.append((
            food_id,
            clean_value(row.candidate_groups),
            clean_value(row.food_context),
            clean_value(row.processing_state),
            clean_value(row.review_status),
            clean_value(row.is_candidate),
            clean_value(row.food_context_v2),
            clean_value(row.food_form_v2),
            clean_value(row.processing_level_v2),
            clean_value(row.classification_confidence),
            clean_value(row.review_status_v2),
        ))

    connection.executemany("""
        INSERT OR IGNORE INTO food_classifications (
            food_id,
            candidate_groups,
            original_food_context,
            original_processing_state,
            original_review_status,
            is_candidate,
            food_context,
            food_form,
            processing_level,
            classification_confidence,
            review_status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, rows)

    print(f"Food classifications processed: {len(rows):,}")


# ============================================================
# VALIDATION
# ============================================================

def validate_import(connection):
    tables = [
        "nutrition_sources",
        "food_categories",
        "measure_units",
        "foods",
        "nutrients",
        "food_nutrients",
        "food_portions",
        "food_classifications",
    ]

    print("\n" + "=" * 65)
    print("IMPORT VALIDATION")
    print("=" * 65)

    for table in tables:
        count = connection.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        print(f"{table:25} {count:>12,}")

    violations = connection.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    if violations:
        raise RuntimeError(
            f"Foreign key violations detected: {len(violations)}"
        )

    print("\nForeign key check: PASSED")

    duplicate_pairs = connection.execute("""
        SELECT COUNT(*)
        FROM (
            SELECT food_id, nutrient_id
            FROM food_nutrients
            GROUP BY food_id, nutrient_id
            HAVING COUNT(*) > 1
        )
    """).fetchone()[0]

    if duplicate_pairs:
        raise RuntimeError(
            f"Duplicate food-nutrient pairs: {duplicate_pairs}"
        )

    print("Duplicate food-nutrient pairs: 0")
    print("Validation completed successfully.")


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 65)
    print("MOM-U | USDA SR LEGACY IMPORTER")
    print("=" * 65)

    connection = get_connection()

    try:
        # All import operations are in one transaction.
        with connection:
            source_id = get_source_id(connection)

            print("\n[1/7] Importing food categories...")
            import_food_categories(connection, source_id)

            print("\n[2/7] Importing measure units...")
            import_measure_units(connection, source_id)

            print("\n[3/7] Importing foods...")
            import_foods(connection, source_id)

            print("\n[4/7] Importing nutrients...")
            import_nutrients(connection, source_id)

            print("\n[5/7] Importing food nutrients...")
            import_food_nutrients(connection)

            print("\n[6/7] Importing food portions...")
            import_food_portions(connection)

            print("\n[7/7] Importing food classifications...")
            import_food_classifications(connection)

            validate_import(connection)

        print("\nUSDA SR Legacy import completed successfully.")

    except Exception as error:
        print("\nIMPORT FAILED")
        print(f"Reason: {error}")
        print("Transaction will be rolled back.")
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    main()