"""Data extraction, cleaning, normalization, and validation pipeline.

Reads the two authentic raw TMDB 5000 CSV files (leaving them untouched):
    - data/raw/tmdb_5000_movies.csv
    - data/raw/tmdb_5000_credits.csv

Outputs six normalized, cleaned relational CSV files in data/cleaned/:
    1. movies.csv
    2. genres.csv
    3. movie_genres.csv
    4. cast.csv
    5. crew.csv
    6. movie_keywords.csv
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

# Allow running directly as `python scripts/01_extract_and_clean.py`
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import config


def safe_parse_json(value: Any) -> list[dict[str, Any]]:
    """Safely parse a JSON array stored as text inside a CSV cell."""
    if pd.isna(value):
        return []
    text = str(value).strip()
    if not text or text == "[]":
        return []
    try:
        parsed = json.loads(text)
        return parsed if isinstance(parsed, list) else []
    except (json.JSONDecodeError, TypeError):
        return []


def extract_names_list(value: Any) -> str:
    """Convert a JSON list of objects with 'name' into a comma-separated string."""
    items = safe_parse_json(value)
    names = [str(item["name"]).strip() for item in items if item.get("name")]
    return ", ".join(names)


def inspect_dataframe(df: pd.DataFrame, label: str) -> None:
    """Print concise inspection summary for a raw or cleaned DataFrame."""
    print(f"\n--- Inspection: {label} ---")
    print(f"Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
    print(f"Exact duplicate rows: {df.duplicated().sum():,}")
    null_counts = df.isna().sum()
    null_counts = null_counts[null_counts > 0].sort_values(ascending=False)
    if not null_counts.empty:
        print("Missing values:")
        for col, cnt in null_counts.items():
            pct = cnt / len(df) * 100
            print(f"  - {col}: {cnt:,} ({pct:.1f}%)")
    else:
        print("Missing values: None")


def load_raw_datasets() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the untouched raw TMDB 5000 movies and credits CSV files."""
    missing = [
        str(p)
        for p in (config.RAW_MOVIES_FILE, config.RAW_CREDITS_FILE)
        if not p.exists()
    ]
    if missing:
        raise FileNotFoundError(
            "Missing raw dataset file(s):\n  "
            + "\n  ".join(missing)
            + f"\nPlease download them from {config.DATASET_SOURCE_URL} "
            f"and place them in {config.RAW_DATA_DIR}."
        )

    movies_raw = pd.read_csv(config.RAW_MOVIES_FILE, low_memory=False)
    credits_raw = pd.read_csv(config.RAW_CREDITS_FILE, low_memory=False)
    return movies_raw, credits_raw


def clean_movies_table(movies_raw: pd.DataFrame) -> pd.DataFrame:
    """Clean movie-level metadata, convert dates/types, and treat 0 financials as NaN."""
    df = movies_raw.copy()

    # Drop exact duplicate rows and duplicate movie IDs (keep first occurrence)
    before = len(df)
    df = df.drop_duplicates()
    df = df.rename(columns={"id": "movie_id"})
    df["movie_id"] = pd.to_numeric(df["movie_id"], errors="coerce")
    df = df.dropna(subset=["movie_id"])
    df["movie_id"] = df["movie_id"].astype("int64")
    df = df.drop_duplicates(subset=["movie_id"], keep="first")
    dropped = before - len(df)
    if dropped:
        print(f"Removed {dropped:,} duplicate/invalid movie row(s).")

    # Clean text columns
    for col in ("title", "original_title", "original_language", "status", "tagline", "overview", "homepage"):
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()
            df[col] = df[col].replace({"": pd.NA})

    df["original_language"] = df["original_language"].fillna("unknown").str.lower()
    df["title"] = df["title"].fillna(df["original_title"]).fillna("Untitled")

    # Convert release_date to proper datetime and extract release_year
    df["release_date_dt"] = pd.to_datetime(df["release_date"], errors="coerce")
    df["release_date"] = df["release_date_dt"].dt.strftime("%Y-%m-%d")
    df["release_year"] = df["release_date_dt"].dt.year.astype("Int64")

    # Numeric conversions
    for col in ("budget", "revenue", "runtime", "popularity", "vote_average", "vote_count"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Record zero counts before replacing zeros with NaN (unknown values)
    zero_budget = int((df["budget"] == 0).sum())
    zero_revenue = int((df["revenue"] == 0).sum())
    zero_runtime = int((df["runtime"] == 0).sum())
    print(
        f"Treating zeros as missing (unknown): "
        f"budget={zero_budget:,}, revenue={zero_revenue:,}, runtime={zero_runtime:,}"
    )

    df.loc[df["budget"] <= 0, "budget"] = np.nan
    df.loc[df["revenue"] <= 0, "revenue"] = np.nan
    df.loc[df["runtime"] <= 0, "runtime"] = np.nan

    # Derived financial metrics (computed only when BOTH budget and revenue are known)
    both_known = df["budget"].notna() & df["revenue"].notna()
    df["profit"] = np.where(both_known, df["revenue"] - df["budget"], np.nan)
    df["roi_pct"] = np.where(
        both_known, (df["revenue"] - df["budget"]) / df["budget"] * 100.0, np.nan
    )
    df["roi_pct"] = df["roi_pct"].round(2)
    df["popularity"] = df["popularity"].round(4)
    df["vote_average"] = df["vote_average"].round(2)
    df["vote_count"] = df["vote_count"].fillna(0).astype("int64")

    # Flatten production metadata into readable comma-separated strings
    df["production_companies"] = df["production_companies"].apply(extract_names_list).replace("", pd.NA)
    df["production_countries"] = df["production_countries"].apply(extract_names_list).replace("", pd.NA)

    ordered_cols = [
        "movie_id",
        "title",
        "original_title",
        "original_language",
        "release_date",
        "release_year",
        "runtime",
        "budget",
        "revenue",
        "profit",
        "roi_pct",
        "popularity",
        "vote_average",
        "vote_count",
        "status",
        "tagline",
        "overview",
        "homepage",
        "production_companies",
        "production_countries",
    ]
    return df[ordered_cols].sort_values("movie_id").reset_index(drop=True)


def extract_genres_and_keywords(
    movies_raw: pd.DataFrame, valid_movie_ids: set[int]
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Normalize genres, movie_genres bridge, and movie_keywords from JSON columns."""
    genre_records: dict[int, str] = {}
    movie_genre_rows: list[tuple[int, int]] = []
    keyword_rows: list[tuple[int, int, str]] = []

    for row in movies_raw.itertuples(index=False):
        mid = pd.to_numeric(getattr(row, "id", None), errors="coerce")
        if pd.isna(mid):
            continue
        movie_id = int(mid)
        if movie_id not in valid_movie_ids:
            continue

        for g in safe_parse_json(getattr(row, "genres", None)):
            gid = g.get("id")
            gname = str(g.get("name", "")).strip()
            if gid is not None and gname:
                gid_int = int(gid)
                genre_records[gid_int] = gname
                movie_genre_rows.append((movie_id, gid_int))

        for kw in safe_parse_json(getattr(row, "keywords", None)):
            kid = kw.get("id")
            kname = str(kw.get("name", "")).strip().lower()
            if kid is not None and kname:
                keyword_rows.append((movie_id, int(kid), kname))

    genres_df = (
        pd.DataFrame(
            [{"genre_id": gid, "genre_name": name} for gid, name in genre_records.items()]
        )
        .sort_values("genre_id")
        .reset_index(drop=True)
    )

    movie_genres_df = (
        pd.DataFrame(movie_genre_rows, columns=["movie_id", "genre_id"])
        .drop_duplicates()
        .sort_values(["movie_id", "genre_id"])
        .reset_index(drop=True)
    )

    keywords_df = (
        pd.DataFrame(keyword_rows, columns=["movie_id", "keyword_id", "keyword_name"])
        .drop_duplicates(subset=["movie_id", "keyword_id"])
        .sort_values(["movie_id", "keyword_id"])
        .reset_index(drop=True)
    )

    return genres_df, movie_genres_df, keywords_df


def extract_cast_and_crew(
    credits_raw: pd.DataFrame, valid_movie_ids: set[int]
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Normalize cast and crew JSON arrays into flat relational tables."""
    credits_df = credits_raw.copy().drop_duplicates(subset=["movie_id"], keep="first")
    credits_df["movie_id"] = pd.to_numeric(credits_df["movie_id"], errors="coerce")
    credits_df = credits_df.dropna(subset=["movie_id"])
    credits_df["movie_id"] = credits_df["movie_id"].astype("int64")

    # Identify and drop any orphaned credit rows whose movie_id is absent in Movies
    orphan_mask = ~credits_df["movie_id"].isin(valid_movie_ids)
    orphan_count = int(orphan_mask.sum())
    if orphan_count:
        print(f"Dropped {orphan_count:,} orphaned row(s) from credits CSV.")
        credits_df = credits_df[~orphan_mask]

    cast_rows: list[dict[str, Any]] = []
    crew_rows: list[dict[str, Any]] = []

    for row in credits_df.itertuples(index=False):
        movie_id = int(row.movie_id)

        for member in safe_parse_json(row.cast):
            name = str(member.get("name", "")).strip()
            pid = member.get("id")
            if not name or pid is None:
                continue
            character = str(member.get("character", "") or "").strip() or None
            order_val = member.get("order")
            gender_val = member.get("gender")
            cast_rows.append(
                {
                    "movie_id": movie_id,
                    "person_id": int(pid),
                    "actor_name": name,
                    "character_name": character,
                    "cast_order": int(order_val) if order_val is not None else None,
                    "gender": int(gender_val) if gender_val is not None else 0,
                    "credit_id": str(member.get("credit_id", "") or "").strip() or None,
                }
            )

        for member in safe_parse_json(row.crew):
            name = str(member.get("name", "")).strip()
            pid = member.get("id")
            if not name or pid is None:
                continue
            gender_val = member.get("gender")
            crew_rows.append(
                {
                    "movie_id": movie_id,
                    "person_id": int(pid),
                    "crew_name": name,
                    "department": str(member.get("department", "") or "").strip() or "Unknown",
                    "job": str(member.get("job", "") or "").strip() or "Unknown",
                    "gender": int(gender_val) if gender_val is not None else 0,
                    "credit_id": str(member.get("credit_id", "") or "").strip() or None,
                }
            )

    cast_df = pd.DataFrame(cast_rows)
    before_cast = len(cast_df)
    cast_df = cast_df.drop_duplicates(
        subset=["movie_id", "person_id", "character_name", "cast_order"]
    ).reset_index(drop=True)
    cast_df.insert(0, "cast_record_id", range(1, len(cast_df) + 1))

    crew_df = pd.DataFrame(crew_rows)
    before_crew = len(crew_df)
    crew_df = crew_df.drop_duplicates(
        subset=["movie_id", "person_id", "department", "job"]
    ).reset_index(drop=True)
    crew_df.insert(0, "crew_record_id", range(1, len(crew_df) + 1))

    print(
        f"Deduplicated cast: {before_cast - len(cast_df):,} removed | "
        f"crew: {before_crew - len(crew_df):,} removed."
    )

    return cast_df, crew_df


def validate_relationships(
    movies_df: pd.DataFrame,
    genres_df: pd.DataFrame,
    movie_genres_df: pd.DataFrame,
    cast_df: pd.DataFrame,
    crew_df: pd.DataFrame,
    keywords_df: pd.DataFrame,
) -> None:
    """Validate primary keys and foreign key integrity across all six tables."""
    print("\n--- Validating Primary & Foreign Keys ---")

    # Primary key uniqueness checks
    assert movies_df["movie_id"].is_unique, "Movies.movie_id must be unique!"
    assert genres_df["genre_id"].is_unique, "Genres.genre_id must be unique!"
    assert not movie_genres_df.duplicated(subset=["movie_id", "genre_id"]).any(), (
        "Movie_Genres (movie_id, genre_id) must be unique!"
    )
    assert cast_df["cast_record_id"].is_unique, "Cast.cast_record_id must be unique!"
    assert crew_df["crew_record_id"].is_unique, "Crew.crew_record_id must be unique!"
    assert not keywords_df.duplicated(subset=["movie_id", "keyword_id"]).any(), (
        "Movie_Keywords (movie_id, keyword_id) must be unique!"
    )

    movie_ids = set(movies_df["movie_id"])
    genre_ids = set(genres_df["genre_id"])

    # Foreign key checks
    checks = {
        "Movie_Genres.movie_id -> Movies": set(movie_genres_df["movie_id"]) - movie_ids,
        "Movie_Genres.genre_id -> Genres": set(movie_genres_df["genre_id"]) - genre_ids,
        "Cast.movie_id -> Movies": set(cast_df["movie_id"]) - movie_ids,
        "Crew.movie_id -> Movies": set(crew_df["movie_id"]) - movie_ids,
        "Movie_Keywords.movie_id -> Movies": set(keywords_df["movie_id"]) - movie_ids,
    }
    for label, orphans in checks.items():
        if orphans:
            raise ValueError(f"Orphaned foreign keys found in {label}: {len(orphans)}")
        print(f"  [OK] {label} (0 orphans)")

    print("  [OK] All primary keys are unique and non-null.")


def export_cleaned_csvs(
    movies_df: pd.DataFrame,
    genres_df: pd.DataFrame,
    movie_genres_df: pd.DataFrame,
    cast_df: pd.DataFrame,
    crew_df: pd.DataFrame,
    keywords_df: pd.DataFrame,
) -> None:
    """Save the six cleaned relational CSV files into data/cleaned/."""
    config.CLEANED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    outputs = [
        (config.CLEAN_MOVIES_FILE, movies_df),
        (config.CLEAN_GENRES_FILE, genres_df),
        (config.CLEAN_MOVIE_GENRES_FILE, movie_genres_df),
        (config.CLEAN_CAST_FILE, cast_df),
        (config.CLEAN_CREW_FILE, crew_df),
        (config.CLEAN_MOVIE_KEYWORDS_FILE, keywords_df),
    ]
    print("\n--- Exporting Cleaned CSV Files ---")
    for path, df in outputs:
        df.to_csv(path, index=False, encoding="utf-8")
        size_mb = path.stat().st_size / (1024 * 1024)
        print(f"  Saved {path.name:<22} {len(df):>7,} rows x {df.shape[1]:<2} cols ({size_mb:.2f} MB)")


def main() -> None:
    print("=== Reel Insights: Data Extraction, Cleaning & Normalization ===")
    movies_raw, credits_raw = load_raw_datasets()
    inspect_dataframe(movies_raw, "Raw tmdb_5000_movies.csv")
    inspect_dataframe(credits_raw, "Raw tmdb_5000_credits.csv")

    movies_df = clean_movies_table(movies_raw)
    valid_movie_ids = set(movies_df["movie_id"])

    genres_df, movie_genres_df, keywords_df = extract_genres_and_keywords(
        movies_raw, valid_movie_ids
    )
    cast_df, crew_df = extract_cast_and_crew(credits_raw, valid_movie_ids)

    validate_relationships(
        movies_df, genres_df, movie_genres_df, cast_df, crew_df, keywords_df
    )
    export_cleaned_csvs(
        movies_df, genres_df, movie_genres_df, cast_df, crew_df, keywords_df
    )

    # Quick coverage summary
    valid_years = movies_df["release_year"].dropna()
    print("\n--- Cleaned Dataset Summary ---")
    print(f"Total movies        : {len(movies_df):,}")
    print(f"Release year range  : {int(valid_years.min())} - {int(valid_years.max())}")
    print(f"Movies w/ budget >0 : {movies_df['budget'].notna().sum():,}")
    print(f"Movies w/ revenue>0 : {movies_df['revenue'].notna().sum():,}")
    print(f"Movies w/ both      : {movies_df['profit'].notna().sum():,}")
    print(f"Distinct genres     : {len(genres_df):,}")
    print(f"Distinct actors     : {cast_df['person_id'].nunique():,}")
    print(f"Distinct crew       : {crew_df['person_id'].nunique():,}")
    print(f"Distinct keywords   : {keywords_df['keyword_id'].nunique():,}")
    print("Stage complete!")


if __name__ == "__main__":
    main()
