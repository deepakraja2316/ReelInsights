"""Reel Insights — Home Dashboard (Entry Point for Multi-Page Streamlit App)."""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.db import load_movies_df, run_query
from utils.theme import (
    PALETTE,
    apply_cinematic_theme,
    format_currency,
    render_hero,
    render_kpi_card,
    style_plotly_fig,
)

st.set_page_config(
    page_title="Reel Insights | Global Movie Industry EDA",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_cinematic_theme()

render_hero(
    "TMDB 5000 Relational Analytics Suite",
    "🎬 Reel Insights — Global Movie Industry",
    (
        "End-to-end exploratory data analysis of <strong>4,803 authentic films</strong> "
        "from The Movie Database (TMDB), transformed into 6 relational tables in SQLite "
        "with interactive exploration across movies, genres, cast, crew, and box office performance."
    ),
)

# --- Live KPIs pulled straight from SQLite ---
kpi_row = run_query(
    """
    SELECT
        COUNT(*) AS total_movies,
        MIN(release_year) AS min_year,
        MAX(release_year) AS max_year,
        ROUND(AVG(vote_average), 2) AS avg_rating,
        ROUND(AVG(runtime), 1) AS avg_runtime,
        SUM(revenue) AS total_revenue,
        COUNT(revenue) AS movies_with_revenue,
        COUNT(budget) AS movies_with_budget
    FROM Movies
    """
).iloc[0]

rel_counts = run_query(
    """
    SELECT
        (SELECT COUNT(*) FROM Genres) AS genres,
        (SELECT COUNT(DISTINCT person_id) FROM Cast) AS actors,
        (SELECT COUNT(DISTINCT person_id) FROM Crew) AS crew,
        (SELECT COUNT(DISTINCT keyword_id) FROM Movie_Keywords) AS keywords
    """
).iloc[0]

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    render_kpi_card(
        "Total Movies",
        f"{int(kpi_row['total_movies']):,}",
        f"{int(kpi_row['min_year'])}–{int(kpi_row['max_year'])} coverage",
        PALETTE["gold"],
    )
with c2:
    render_kpi_card(
        "Total Known Revenue",
        format_currency(kpi_row["total_revenue"]),
        f"{int(kpi_row['movies_with_revenue']):,} movies reported >$0",
        PALETTE["teal"],
    )
with c3:
    render_kpi_card(
        "Avg TMDB Rating",
        f"{kpi_row['avg_rating']:.2f} / 10",
        f"Avg runtime: {kpi_row['avg_runtime']:.0f} min",
        PALETTE["blue"],
    )
with c4:
    render_kpi_card(
        "Unique Actors",
        f"{int(rel_counts['actors']):,}",
        f"{int(rel_counts['genres'])} distinct genres",
        PALETTE["purple"],
    )
with c5:
    render_kpi_card(
        "Unique Crew",
        f"{int(rel_counts['crew']):,}",
        f"{int(rel_counts['keywords']):,} unique keywords",
        PALETTE["coral"],
    )

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# --- Interactive Trend & Spotlight Row ---
col_left, col_right = st.columns([1.45, 1])

with col_left:
    yearly_df = run_query(
        """
        SELECT
            release_year,
            COUNT(*) AS movie_count,
            SUM(revenue) / 1e9 AS total_revenue_busd
        FROM Movies
        WHERE release_year BETWEEN 1970 AND 2016
        GROUP BY release_year
        ORDER BY release_year
        """
    )
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=yearly_df["release_year"],
            y=yearly_df["movie_count"],
            name="Movies Released",
            marker_color="rgba(88, 166, 255, 0.70)",
            yaxis="y1",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=yearly_df["release_year"],
            y=yearly_df["total_revenue_busd"],
            name="Total Revenue ($B)",
            mode="lines+markers",
            line=dict(color=PALETTE["gold"], width=2.6),
            marker=dict(size=4),
            yaxis="y2",
        )
    )
    fig.update_layout(
        yaxis=dict(title="Movies Released", gridcolor="rgba(38,50,74,0.45)"),
        yaxis2=dict(
            title="Total Revenue ($B)",
            overlaying="y",
            side="right",
            showgrid=False,
        ),
        xaxis=dict(title="Release Year"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    style_plotly_fig(fig, "Global Film Volume & Box Office Revenue (1970–2016)", height=390)
    st.plotly_chart(fig, width="stretch")

with col_right:
    genre_df = run_query(
        """
        SELECT g.genre_name, SUM(m.revenue) / 1e9 AS revenue_busd
        FROM Genres g
        JOIN Movie_Genres mg ON g.genre_id = mg.genre_id
        JOIN Movies m ON mg.movie_id = m.movie_id
        WHERE m.revenue IS NOT NULL
        GROUP BY g.genre_name
        ORDER BY revenue_busd DESC
        LIMIT 10
        """
    )
    fig_g = px.bar(
        genre_df.iloc[::-1],
        x="revenue_busd",
        y="genre_name",
        orientation="h",
        text=genre_df.iloc[::-1]["revenue_busd"].map(lambda v: f"${v:.1f}B"),
        color="revenue_busd",
        color_continuous_scale=["#1E3A5F", PALETTE["teal"], PALETTE["gold"]],
        labels={"revenue_busd": "Total Revenue ($B)", "genre_name": ""},
    )
    fig_g.update_traces(textposition="outside", cliponaxis=False)
    fig_g.update_layout(coloraxis_showscale=False)
    style_plotly_fig(fig_g, "Top 10 Genres by Total Box Office*", height=390)
    st.plotly_chart(fig_g, width="stretch")

st.markdown(
    """
    <div class="section-note">
        <strong>*Note on Multi-Genre Movies:</strong> Individual films often belong to multiple genres
        (e.g., Action + Adventure + Sci-Fi), so genre-level revenue sums reflect all films tagged with
        each genre rather than mutually exclusive totals.
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Top Showcase Table ---
st.subheader("Hall of Fame Snapshot")
tab1, tab2, tab3 = st.tabs(["🏆 Highest-Grossing", "⭐ Highest-Rated (500+ votes)", "🔥 Most Popular"])

with tab1:
    top_gross = run_query(
        """
        SELECT title AS Title, release_year AS Year,
               ROUND(budget / 1e6, 1) AS "Budget ($M)",
               ROUND(revenue / 1e6, 1) AS "Revenue ($M)",
               ROUND(profit / 1e6, 1) AS "Profit ($M)",
               vote_average AS Rating
        FROM Movies WHERE revenue IS NOT NULL
        ORDER BY revenue DESC LIMIT 10
        """
    )
    st.dataframe(top_gross, width="stretch", hide_index=True)

with tab2:
    top_rated = run_query(
        """
        SELECT title AS Title, release_year AS Year,
               vote_average AS Rating, vote_count AS Votes,
               original_language AS Lang,
               ROUND(revenue / 1e6, 1) AS "Revenue ($M)"
        FROM Movies WHERE vote_count >= 500
        ORDER BY vote_average DESC, vote_count DESC LIMIT 10
        """
    )
    st.dataframe(top_rated, width="stretch", hide_index=True)

with tab3:
    top_pop = run_query(
        """
        SELECT title AS Title, release_year AS Year,
               ROUND(popularity, 2) AS Popularity,
               vote_average AS Rating, vote_count AS Votes,
               ROUND(revenue / 1e6, 1) AS "Revenue ($M)"
        FROM Movies
        ORDER BY popularity DESC LIMIT 10
        """
    )
    st.dataframe(top_pop, width="stretch", hide_index=True)

# --- Navigation Guide & Dataset Provenance ---
st.markdown("### Explore Analysis Pages")
nav_cols = st.columns(5)
pages_info = [
    ("pages/1_Movie_Analysis.py", "🎞️ Movie Analysis", "Search movies, ratings, trends & runtime"),
    ("pages/2_Genre_Analysis.py", "🎭 Genre Analysis", "Distribution, heatmaps & top films"),
    ("pages/3_Cast_Analysis.py", "🌟 Cast Analysis", "Actor rankings & filmographies"),
    ("pages/4_Crew_Analysis.py", "🎬 Crew Analysis", "Directors, departments & duos"),
    ("pages/5_Revenue_Analysis.py", "💰 Revenue Analysis", "Budget, ROI, profits & losses"),
]
for col, (page_path, label, desc) in zip(nav_cols, pages_info):
    with col:
        st.page_link(page_path, label=label)
        st.caption(desc)

with st.expander("ℹ️ Dataset Provenance, Architecture & Limitations"):
    movies_df = load_movies_df()
    st.markdown(
        f"""
        - **Source:** TMDB 5000 Movie Dataset (Kaggle — authentic historical data, no synthetic rows).
        - **Coverage:** {len(movies_df):,} movies released between **{int(kpi_row['min_year'])}** and **{int(kpi_row['max_year'])}** (dataset snapshot ends in early 2017).
        - **Zero-value handling:** Movies reporting `$0` budget (1,037 rows), `$0` revenue (1,427 rows), or `0` runtime (35 rows) are treated as **missing/unknown (`NULL`)** during cleaning so averages and correlations remain accurate.
        - **Relational Database:** `data/reel_insights.db` with 6 normalized tables (`Movies`, `Genres`, `Movie_Genres`, `Cast`, `Crew`, `Movie_Keywords`) verified with `PRAGMA foreign_key_check` (0 violations).
        - **Inflation note:** Budgets and box office revenues are nominal historical USD figures, not inflation-adjusted.
        """
    )

st.sidebar.markdown("---")
st.sidebar.caption("Use the sidebar menu above to navigate between the 6 dashboard pages.")
