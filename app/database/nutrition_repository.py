import sqlite3

from app.database.connection import get_connection


def init_nutrition_db():
    with get_connection() as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.executescript("""
            CREATE TABLE IF NOT EXISTS nutrition_sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_code TEXT NOT NULL UNIQUE,
                source_name TEXT NOT NULL,
                version TEXT,
                description TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS food_categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_id INTEGER NOT NULL,
                source_category_id INTEGER NOT NULL,
                category_code TEXT,
                description TEXT NOT NULL,

                FOREIGN KEY (source_id)
                    REFERENCES nutrition_sources(id),

                UNIQUE (source_id, source_category_id)
            );

            CREATE TABLE IF NOT EXISTS measure_units (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_id INTEGER NOT NULL,
                source_unit_id INTEGER NOT NULL,
                unit_name TEXT,

                FOREIGN KEY (source_id)
                    REFERENCES nutrition_sources(id),

                UNIQUE (source_id, source_unit_id)
            );

            CREATE TABLE IF NOT EXISTS foods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_id INTEGER NOT NULL,
                source_food_id INTEGER NOT NULL,
                data_type TEXT,
                description TEXT NOT NULL,
                category_id INTEGER,
                publication_date TEXT,

                FOREIGN KEY (source_id)
                    REFERENCES nutrition_sources(id),

                FOREIGN KEY (category_id)
                    REFERENCES food_categories(id),

                UNIQUE (source_id, source_food_id)
            );

            CREATE TABLE IF NOT EXISTS nutrients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_id INTEGER NOT NULL,
                source_nutrient_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                unit_name TEXT,
                nutrient_nbr TEXT,
                nutrient_rank INTEGER,

                FOREIGN KEY (source_id)
                    REFERENCES nutrition_sources(id),

                UNIQUE (source_id, source_nutrient_id)
            );

            CREATE TABLE IF NOT EXISTS food_nutrients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                food_id INTEGER NOT NULL,
                nutrient_id INTEGER NOT NULL,
                source_record_id INTEGER,
                amount REAL,
                data_points INTEGER,
                derivation_id INTEGER,
                min_value REAL,
                max_value REAL,
                median_value REAL,
                footnote TEXT,
                min_year_acquired INTEGER,

                FOREIGN KEY (food_id)
                    REFERENCES foods(id),

                FOREIGN KEY (nutrient_id)
                    REFERENCES nutrients(id),

                UNIQUE (food_id, nutrient_id)
            );

            CREATE TABLE IF NOT EXISTS food_portions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                food_id INTEGER NOT NULL,
                source_portion_id INTEGER,
                sequence_number INTEGER,
                amount REAL,
                measure_unit_id INTEGER,
                portion_description TEXT,
                modifier TEXT,
                gram_weight REAL,
                data_points INTEGER,
                footnote TEXT,
                min_year_acquired INTEGER,

                FOREIGN KEY (food_id)
                    REFERENCES foods(id),

                FOREIGN KEY (measure_unit_id)
                    REFERENCES measure_units(id),

                UNIQUE (food_id, source_portion_id)
            );

            CREATE TABLE IF NOT EXISTS food_classifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                food_id INTEGER NOT NULL UNIQUE,

                candidate_groups TEXT,
                original_food_context TEXT,
                original_processing_state TEXT,
                original_review_status TEXT,
                is_candidate INTEGER,

                food_context TEXT,
                food_form TEXT,
                processing_level TEXT,
                classification_confidence TEXT,
                review_status TEXT,

                FOREIGN KEY (food_id)
                    REFERENCES foods(id)
            );

            CREATE INDEX IF NOT EXISTS idx_foods_description
                ON foods(description);

            CREATE INDEX IF NOT EXISTS idx_foods_category
                ON foods(category_id);

            CREATE INDEX IF NOT EXISTS idx_food_nutrients_food
                ON food_nutrients(food_id);

            CREATE INDEX IF NOT EXISTS idx_food_nutrients_nutrient
                ON food_nutrients(nutrient_id);

            CREATE INDEX IF NOT EXISTS idx_food_portions_food
                ON food_portions(food_id);

            CREATE INDEX IF NOT EXISTS idx_classifications_review
                ON food_classifications(review_status);
        """)