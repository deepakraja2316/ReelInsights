"""Build and verify the SQLite relational database from the cleaned CSV files."""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import config


def build_database() -> None:
    """Create reel_insights.db, apply schema, load all 6 CSVs, and verify integrity."""
    print("=== Reel Insights: Building SQLite Relational Database ===")

    if not config.SCHEMA_SQL_FILE.exists():
        raise FileNotFoundError(f"Schema SQL not found: {config.SCHEMA_SQL_FILE}")

    table_files = [
        ("Movies", config.CLEAN_MOVIES_FILE),
        ("Genres", config.CLEAN_GENRES_FILE),
        ("Movie_Genres", config.CLEAN_MOVIE_GENRES_FILE),
        ("Cast", config.CLEAN_CAST_FILE),
        ("Crew", config.CLEAN_CREW_FILE),
        ("Movie_Keywords", config.CLEAN_MOVIE_KEYWORDS_FILE),
    ]
    missing = [str(p) for _, p in table_files if not p.exists()]
    if missing:
        raise FileNotFoundError(
            "Cleaned CSV file(s) missing. Run scripts/01_extract_and_clean.py first:\n  "
            + "\n  ".join(missing)
        )

    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    if config.DB_PATH.exists():
        config.DB_PATH.unlink()

    schema_sql = config.SCHEMA_SQL_FILE.read_text(encoding="utf-8")

    with sqlite3.connect(config.DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(schema_sql)
        # Re-enable after executescript
        conn.execute("PRAGMA foreign_keys = ON;")

        print("\nLoading cleaned CSV files into SQLite...")
        for table_name, csv_path in table_files:
            df = pd.read_csv(csv_path, low_memory=False)
            # Ensure nullable integer columns keep clean integer/null types in SQLite
            df.to_sql(table_name, conn, if_exists="append", index=False, chunksize=5000)
            row_count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
            print(f"  [OK] {table_name:<15} loaded {row_count:>7,} rows")

        # Verify foreign key integrity across the entire database
        print("\nChecking SQLite PRAGMA foreign_key_check...")
        fk_violations = conn.execute("PRAGMA foreign_key_check;").fetchall()
        if fk_violations:
            raise RuntimeError(f"Foreign key violations detected: {fk_violations[:5]}")
        print("  [OK] 0 foreign key violations.")

        # Verify table list and integrity check
        integrity = conn.execute("PRAGMA integrity_check;").fetchone()[0]
        if integrity != "ok":
            raise RuntimeError(f"SQLite integrity check failed: {integrity}")
        print(f"  [OK] PRAGMA integrity_check: {integrity}")

    size_mb = config.DB_PATH.stat().st_size / (1024 * 1024)
    print(f"\nDatabase ready: {config.DB_PATH} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    build_database()
