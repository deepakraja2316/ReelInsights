"""Page 2: Genre Analysis — Distribution, performance, decade heatmap & top film per genre."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.db import run_query
from utils.theme import (
    PALETTE,
    apply_cinematic_theme,
    format_currency,
    render_hero,
    render_kpi_card,
    style_plotly_fig,
)

st.set_page_config(page_title="Genre Analysis | Reel Insights", page_icon="🎭", layout="wide")
apply_cinematic_theme()

render_hero(
    "Page 2 · Category Intelligence",
    "🎭 Genre Analysis",
    "Compare movie counts, box office performance, ratings, runtimes, and decade trends across all 20 TMDB genres.",
)

# Sidebar controls specific to genre analysis
st.sidebar.markdown("### 🎭 Genre Page Filters")
year_range = st.sidebar.slider("Release Year Range", 1916, 2017, (1980, 2017), key="genre_yr")
min_genre_movies = st.sidebar.slider("Minimum Movies per Genre (for averages)", 5, 200, 20, key="genre_min_n")
st.sidebar.markdown("---")
st.sidebar.caption("Note: Multi-genre movies contribute to each genre they belong to.")

genre_stats = run_query(
    """
    SELECT
        g.genre_name,
        COUNT(DISTINCT m.movie_id) AS movie_count,
        ROUND(AVG(CASE WHEN m.vote_count > 0 THEN m.vote_average END), 2) AS avg_rating,
        ROUND(AVG(m.popularity), 2) AS avg_popularity,
        ROUND(AVG(m.runtime), 1) AS avg_runtime,
        ROUND(AVG(m.budget) / 1e6, 2) AS avg_budget_musd,
        ROUND(AVG(m.revenue) / 1e6, 2) AS avg_revenue_musd,
        ROUND(SUM(m.revenue) / 1e9, 2) AS total_revenue_busd,
        ROUND(AVG(CASE WHEN m.budget >= 1000000 THEN m.roi_pct END), 1) AS avg_roi_pct
    FROM Genres g
    JOIN Movie_Genres mg ON g.genre_id = mg.genre_id
    JOIN Movies m ON mg.movie_id = m.movie_id
    WHERE m.release_year BETWEEN ? AND ?
    GROUP BY g.genre_id, g.genre_name
    ORDER BY movie_count DESC
    """,
    (int(year_range[0]), int(year_range[1])),
)

if genre_stats.empty:
    st.warning("No genre records found for the selected year range.")
    st.stop()

qualified = genre_stats[genre_stats["movie_count"] >= min_genre_movies].copy()

k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("Active Genres", f"{len(genre_stats)}", f"{year_range[0]}–{year_range[1]}", PALETTE["gold"])
with k2:
    most_common = genre_stats.iloc[0]
    render_kpi_card("Most Common Genre", most_common["genre_name"], f"{int(most_common['movie_count']):,} movies", PALETTE["blue"])
with k3:
    top_rev = qualified.sort_values("avg_revenue_musd", ascending=False).iloc[0] if not qualified.empty else genre_stats.iloc[0]
    render_kpi_card("Highest Avg Revenue", top_rev["genre_name"], f"${top_rev['avg_revenue_musd']:.1f}M avg", PALETTE["teal"])
with k4:
    top_rate = qualified.sort_values("avg_rating", ascending=False).iloc[0] if not qualified.empty else genre_stats.iloc[0]
    render_kpi_card("Highest Avg Rating", top_rate["genre_name"], f"⭐ {top_rate['avg_rating']:.2f} / 10", PALETTE["purple"])

st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)

# Row 1: Count & Metric Comparison
c1, c2 = st.columns(2)
with c1:
    fig_cnt = px.bar(
        genre_stats.iloc[::-1],
        x="movie_count",
        y="genre_name",
        orientation="h",
        color="movie_count",
        color_continuous_scale=["#1E3A5F", PALETTE["blue"], PALETTE["gold"]],
        labels={"movie_count": "Movies", "genre_name": ""},
    )
    fig_cnt.update_layout(coloraxis_showscale=False)
    style_plotly_fig(fig_cnt, "Movie Count by Genre", height=480)
    st.plotly_chart(fig_cnt, width="stretch")

with c2:
    metric_choice = st.selectbox(
        "Compare genres by metric",
        options=["avg_revenue_musd", "total_revenue_busd", "avg_budget_musd", "avg_rating", "avg_popularity", "avg_runtime"],
        format_func=lambda k: {
            "avg_revenue_musd": "Average Known Revenue ($M)",
            "total_revenue_busd": "Total Known Revenue ($B)",
            "avg_budget_musd": "Average Known Budget ($M)",
            "avg_rating": "Average Rating (0–10)",
            "avg_popularity": "Average Popularity Score",
            "avg_runtime": "Average Runtime (min)",
        }[k],
    )
    plot_q = (qualified if not qualified.empty else genre_stats).dropna(subset=[metric_choice]).sort_values(metric_choice, ascending=True)
    fig_m = px.bar(
        plot_q,
        x=metric_choice,
        y="genre_name",
        orientation="h",
        color=metric_choice,
        color_continuous_scale=["#134E4A", PALETTE["teal"], PALETTE["gold"]],
        labels={"genre_name": "", metric_choice: ""},
    )
    fig_m.update_layout(coloraxis_showscale=False)
    style_plotly_fig(fig_m, f"Genre Comparison (min {min_genre_movies} movies)", height=420)
    st.plotly_chart(fig_m, width="stretch")

# Row 2: Decade Heatmap
st.subheader("Genre Popularity Over the Decades")
heat_df = run_query(
    """
    SELECT
        g.genre_name,
        (m.release_year / 10) * 10 || 's' AS decade,
        COUNT(DISTINCT m.movie_id) AS movie_count
    FROM Genres g
    JOIN Movie_Genres mg ON g.genre_id = mg.genre_id
    JOIN Movies m ON mg.movie_id = m.movie_id
    WHERE m.release_year BETWEEN 1960 AND 2016
    GROUP BY g.genre_name, decade
    ORDER BY decade, g.genre_name
    """
)
pivot = heat_df.pivot(index="genre_name", columns="decade", values="movie_count").fillna(0)
fig_hm = px.imshow(
    pivot,
    color_continuous_scale="YlOrRd",
    aspect="auto",
    labels=dict(x="Decade", y="Genre", color="Movies"),
    text_auto=True,
)
style_plotly_fig(fig_hm, "Number of Movies per Genre & Decade (1960s–2010s)", height=520)
st.plotly_chart(fig_hm, width="stretch")

# Row 3: Window-Function Top Grossing Movie per Genre
c3, c4 = st.columns([1.25, 1])
with c3:
    st.subheader("🏆 Highest-Grossing Film per Genre (SQL Window Function)")
    top_per_genre = run_query(
        """
        WITH Ranked AS (
            SELECT
                g.genre_name,
                m.title,
                m.release_year,
                m.revenue,
                m.vote_average,
                ROW_NUMBER() OVER (PARTITION BY g.genre_id ORDER BY m.revenue DESC) AS rn
            FROM Genres g
            JOIN Movie_Genres mg ON g.genre_id = mg.genre_id
            JOIN Movies m ON mg.movie_id = m.movie_id
            WHERE m.revenue IS NOT NULL AND m.release_year BETWEEN ? AND ?
        )
        SELECT genre_name, title, release_year, revenue, vote_average
        FROM Ranked WHERE rn = 1 ORDER BY revenue DESC
        """,
        (int(year_range[0]), int(year_range[1])),
    )
    top_per_genre["revenue"] = top_per_genre["revenue"].apply(format_currency)
    top_per_genre.columns = ["Genre", "Top-Grossing Movie", "Year", "Revenue", "Rating"]
    st.dataframe(top_per_genre, width="stretch", hide_index=True, height=400)

with c4:
    st.subheader("Rating vs. Avg Revenue Quadrant")
    if not qualified.empty:
        fig_bub = px.scatter(
            qualified.dropna(subset=["avg_revenue_musd", "avg_rating"]),
            x="avg_rating",
            y="avg_revenue_musd",
            size="movie_count",
            text="genre_name",
            color="avg_budget_musd",
            color_continuous_scale="Plasma",
            labels={"avg_rating": "Avg Rating", "avg_revenue_musd": "Avg Revenue ($M)", "avg_budget_musd": "Avg Budget ($M)"},
            size_max=40,
        )
        fig_bub.update_traces(textposition="top center", textfont=dict(size=9))
        style_plotly_fig(fig_bub, "Rating vs. Revenue (size = film count)", height=400)
        st.plotly_chart(fig_bub, width="stretch")

# Full Table
st.subheader("Complete Genre Summary Table")
tbl = genre_stats.copy()
tbl.columns = [
    "Genre", "Movies", "Avg Rating", "Avg Popularity",
    "Avg Runtime (m)", "Avg Budget ($M)", "Avg Revenue ($M)",
    "Total Revenue ($B)", "Avg ROI (%)"
]
st.dataframe(tbl, width="stretch", hide_index=True)
