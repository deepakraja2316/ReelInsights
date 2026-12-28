"""Reusable SQLite database helpers with Streamlit caching and safe error handling."""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

# Ensure project root is importable from both app.py and pages/*.py
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts import config


def ensure_database_exists() -> None:
    """Display a helpful Streamlit error and halt cleanly if the DB is missing."""
    if not config.DB_PATH.exists():
        st.error(
            f"SQLite database not found at `{config.DB_PATH}`.\n\n"
            "Please build it first by running:\n"
            "```bash\n"
            "python scripts/01_extract_and_clean.py\n"
            "python scripts/02_build_database.py\n"
            "```"
        )
        st.stop()


@st.cache_data(show_spinner=False)
def run_query(sql: str, params: tuple[Any, ...] | None = None) -> pd.DataFrame:
    """Execute a parameterized SELECT query against reel_insights.db and cache results."""
    ensure_database_exists()
    uri = f"{config.DB_PATH.as_uri()}?mode=ro"
    with sqlite3.connect(uri, uri=True) as conn:
        return pd.read_sql_query(sql, conn, params=params or ())


@st.cache_data(show_spinner=False)
def load_movies_df() -> pd.DataFrame:
    """Load the cleaned Movies table with human-readable language names and genre tags."""
    sql = """
        SELECT
            m.*,
            GROUP_CONCAT(g.genre_name, ', ') AS genres
        FROM Movies m
        LEFT JOIN Movie_Genres mg ON m.movie_id = mg.movie_id
        LEFT JOIN Genres g ON mg.genre_id = g.genre_id
        GROUP BY m.movie_id
        ORDER BY m.movie_id
    """
    df = run_query(sql)
    df["language_name"] = df["original_language"].map(
        lambda c: config.LANGUAGE_MAP.get(c, str(c).upper())
    )
    df["genre_list"] = df["genres"].fillna("").apply(
        lambda s: [g.strip() for g in s.split(",") if g.strip()]
    )
    return df


@st.cache_data(show_spinner=False)
def load_all_genres() -> list[str]:
    """Return sorted list of distinct genre names."""
    df = run_query("SELECT genre_name FROM Genres ORDER BY genre_name")
    return df["genre_name"].tolist()


@st.cache_data(show_spinner=False)
def load_filter_bounds() -> dict[str, Any]:
    """Fetch min/max release years and top languages for sidebar filters."""
    bounds = run_query(
        """
        SELECT
            MIN(release_year) AS min_year,
            MAX(release_year) AS max_year,
            COUNT(*) AS total_movies
        FROM Movies
        WHERE release_year IS NOT NULL
        """
    ).iloc[0]
    langs = run_query(
        """
        SELECT original_language, COUNT(*) AS cnt
        FROM Movies
        GROUP BY original_language
        ORDER BY cnt DESC
        """
    )
    langs["label"] = langs.apply(
        lambda r: f"{config.LANGUAGE_MAP.get(r['original_language'], r['original_language'].upper())} ({r['original_language']})",
        axis=1,
    )
    return {
        "min_year": int(bounds["min_year"]),
        "max_year": int(bounds["max_year"]),
        "total_movies": int(bounds["total_movies"]),
        "genres": load_all_genres(),
        "language_options": dict(zip(langs["label"], langs["original_language"])),
    }


def get_movie_details(movie_id: int) -> dict[str, pd.DataFrame]:
    """Fetch cast, director/crew highlights, and keywords for a specific movie."""
    cast_df = run_query(
        """
        SELECT actor_name, character_name, cast_order
        FROM Cast
        WHERE movie_id = ?
        ORDER BY COALESCE(cast_order, 9999) ASC
        LIMIT 12
        """,
        (int(movie_id),),
    )
    crew_df = run_query(
        """
        SELECT crew_name, department, job
        FROM Crew
        WHERE movie_id = ?
          AND job IN ('Director', 'Producer', 'Screenplay', 'Writer', 'Original Music Composer', 'Director of Photography')
        ORDER BY CASE job WHEN 'Director' THEN 1 WHEN 'Producer' THEN 2 WHEN 'Screenplay' THEN 3 ELSE 4 END
        LIMIT 12
        """,
        (int(movie_id),),
    )
    kw_df = run_query(
        """
        SELECT keyword_name
        FROM Movie_Keywords
        WHERE movie_id = ?
        ORDER BY keyword_name
        LIMIT 20
        """,
        (int(movie_id),),
    )
    return {"cast": cast_df, "crew": crew_df, "keywords": kw_df}
