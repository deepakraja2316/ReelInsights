"""Shared cross-platform paths and constants for Reel Insights."""

from pathlib import Path

# Project root directory (parent of scripts/)
BASE_DIR = Path(__file__).resolve().parent.parent

# Data directories
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
CLEANED_DATA_DIR = DATA_DIR / "cleaned"

# Raw TMDB 5000 source files
RAW_MOVIES_FILE = RAW_DATA_DIR / "tmdb_5000_movies.csv"
RAW_CREDITS_FILE = RAW_DATA_DIR / "tmdb_5000_credits.csv"

# Cleaned relational CSV outputs
CLEAN_MOVIES_FILE = CLEANED_DATA_DIR / "movies.csv"
CLEAN_GENRES_FILE = CLEANED_DATA_DIR / "genres.csv"
CLEAN_MOVIE_GENRES_FILE = CLEANED_DATA_DIR / "movie_genres.csv"
CLEAN_CAST_FILE = CLEANED_DATA_DIR / "cast.csv"
CLEAN_CREW_FILE = CLEANED_DATA_DIR / "crew.csv"
CLEAN_MOVIE_KEYWORDS_FILE = CLEANED_DATA_DIR / "movie_keywords.csv"

# SQLite database path
DB_PATH = DATA_DIR / "reel_insights.db"

# Output directories
SQL_DIR = BASE_DIR / "sql"
SCHEMA_SQL_FILE = SQL_DIR / "01_schema.sql"
ANALYSIS_SQL_FILE = SQL_DIR / "02_analysis_queries.sql"
QUERY_SUMMARY_FILE = SQL_DIR / "query_results_summary.md"

VISUALIZATIONS_DIR = BASE_DIR / "visualizations"
NOTEBOOKS_DIR = BASE_DIR / "notebooks"
EDA_NOTEBOOK_FILE = NOTEBOOKS_DIR / "reel_insights_eda.ipynb"

# Common ISO-639-1 language code mapping for readable labels
LANGUAGE_MAP = {
    "en": "English",
    "fr": "French",
    "es": "Spanish",
    "zh": "Chinese",
    "de": "German",
    "hi": "Hindi",
    "ja": "Japanese",
    "it": "Italian",
    "cn": "Cantonese",
    "ru": "Russian",
    "ko": "Korean",
    "pt": "Portuguese",
    "da": "Danish",
    "sv": "Swedish",
    "nl": "Dutch",
    "fa": "Persian",
    "th": "Thai",
    "he": "Hebrew",
    "ta": "Tamil",
    "cs": "Czech",
    "ro": "Romanian",
    "id": "Indonesian",
    "ar": "Arabic",
    "vi": "Vietnamese",
    "sl": "Slovenian",
    "ps": "Pashto",
    "no": "Norwegian",
    "ky": "Kyrgyz",
    "hu": "Hungarian",
    "pl": "Polish",
    "af": "Afrikaans",
    "nb": "Norwegian Bokmal",
    "tr": "Turkish",
    "is": "Icelandic",
    "xx": "No Language",
    "te": "Telugu",
    "el": "Greek",
}

# Dataset provenance metadata (verified from TMDB 5000 Kaggle release)
DATASET_SOURCE_NAME = "TMDB 5000 Movie Dataset (Kaggle)"
DATASET_SOURCE_URL = "https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata"
