"""Reusable sidebar filter controls for Reel Insights pages."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from utils.db import load_filter_bounds


def render_sidebar_filters(
    *,
    show_min_votes: bool = False,
    default_min_votes: int = 0,
    key_prefix: str = "global",
) -> dict[str, Any]:
    """Render sidebar filter widgets and return selected filter state."""
    bounds = load_filter_bounds()

    st.sidebar.markdown("### 🎬 Reel Insights Filters")
    year_range = st.sidebar.slider(
        "Release Year Range",
        min_value=bounds["min_year"],
        max_value=bounds["max_year"],
        value=(max(bounds["min_year"], 1980), bounds["max_year"]),
        key=f"{key_prefix}_year_range",
    )

    selected_genres = st.sidebar.multiselect(
        "Genres (optional)",
        options=bounds["genres"],
        default=[],
        help="Leave empty to include all genres.",
        key=f"{key_prefix}_genres",
    )

    lang_labels = list(bounds["language_options"].keys())
    selected_lang_labels = st.sidebar.multiselect(
        "Original Language (optional)",
        options=lang_labels,
        default=[],
        help="Leave empty to include all languages.",
        key=f"{key_prefix}_languages",
    )
    selected_languages = [
        bounds["language_options"][lbl] for lbl in selected_lang_labels
    ]

    min_votes = default_min_votes
    if show_min_votes:
        min_votes = st.sidebar.slider(
            "Minimum TMDB Votes",
            min_value=0,
            max_value=2000,
            value=default_min_votes,
            step=50,
            key=f"{key_prefix}_min_votes",
        )

    st.sidebar.markdown("---")
    st.sidebar.caption(
        "Source: **TMDB 5000 Movie Dataset** (Kaggle) · Coverage: 1916–2017 · "
        "Zero budgets/revenues treated as unknown."
    )

    return {
        "year_min": int(year_range[0]),
        "year_max": int(year_range[1]),
        "genres": selected_genres,
        "languages": selected_languages,
        "min_votes": int(min_votes),
    }


def apply_movie_filters(df: pd.DataFrame, filters: dict[str, Any]) -> pd.DataFrame:
    """Apply sidebar filter selections to the enriched movies DataFrame."""
    filtered = df[
        df["release_year"].between(filters["year_min"], filters["year_max"])
    ].copy()

    if filters["min_votes"] > 0:
        filtered = filtered[filtered["vote_count"] >= filters["min_votes"]]

    if filters["languages"]:
        filtered = filtered[filtered["original_language"].isin(filters["languages"])]

    if filters["genres"]:
        target = set(filters["genres"])
        filtered = filtered[
            filtered["genre_list"].apply(lambda gs: bool(target.intersection(gs)))
        ]

    return filtered
