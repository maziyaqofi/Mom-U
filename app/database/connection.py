import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATABASE_DIR / "momu.db"


def get_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS user_profile (
                id INTEGER PRIMARY KEY CHECK (id = 1),

                display_name TEXT,
                date_of_birth TEXT,

                last_menstrual_period TEXT,
                estimated_due_date TEXT,
                pregnancy_number INTEGER,
                pregnancy_type TEXT,

                dietary_pattern TEXT,
                preferred_foods TEXT NOT NULL DEFAULT '[]',
                avoided_foods TEXT NOT NULL DEFAULT '[]',
                food_allergies TEXT NOT NULL DEFAULT '[]',

                language TEXT NOT NULL DEFAULT 'en',
                notifications_enabled INTEGER NOT NULL DEFAULT 1,

                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            INSERT OR IGNORE INTO user_profile (id)
            VALUES (1)
        """)
