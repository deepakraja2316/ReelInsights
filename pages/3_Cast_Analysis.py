"""Page 3: Cast Analysis — Actor appearances, lead rankings, gender stats & filmography."""

from __future__ import annotations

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

st.set_page_config(page_title="Cast Analysis | Reel Insights", page_icon="🌟", layout="wide")
apply_cinematic_theme()

render_hero(
    "Page 3 · Talent & On-Screen Credits",
    "🌟 Cast Analysis",
    "Analyze actor appearance frequency, lead-role box office power, credit gender breakdown, and search filmographies.",
)

st.sidebar.markdown("### 🌟 Cast Page Filters")
year_range = st.sidebar.slider("Release Year Range", 1916, 2017, (1980, 2017), key="cast_yr")
role_mode = st.sidebar.radio(
    "Role Scope",
    options=["All Cast Credits", "Top 3 Billed (order 0–2)", "Lead Role Only (order = 0)"],
    key="cast_mode",
)
min_films = st.sidebar.slider("Minimum Appearances (for box office rankings)", 1, 15, 5, key="cast_min")

order_clause = ""
if role_mode == "Top 3 Billed (order 0–2)":
    order_clause = "AND c.cast_order <= 2"
elif role_mode == "Lead Role Only (order = 0)":
    order_clause = "AND c.cast_order = 0"

summary = run_query(
    f"""
    SELECT
        COUNT(*) AS total_credits,
        COUNT(DISTINCT c.person_id) AS unique_actors,
        COUNT(DISTINCT c.movie_id) AS movies_covered
    FROM Cast c
    JOIN Movies m ON c.movie_id = m.movie_id
    WHERE m.release_year BETWEEN ? AND ? {order_clause}
    """,
    (int(year_range[0]), int(year_range[1])),
).iloc[0]

top_actors = run_query(
    f"""
    SELECT
        c.person_id,
        c.actor_name,
        COUNT(DISTINCT c.movie_id) AS movie_count,
        ROUND(AVG(CASE WHEN m.vote_count > 0 THEN m.vote_average END), 2) AS avg_rating,
        ROUND(AVG(m.revenue) / 1e6, 2) AS avg_revenue_musd,
        SUM(m.revenue) AS total_revenue
    FROM Cast c
    JOIN Movies m ON c.movie_id = m.movie_id
    WHERE m.release_year BETWEEN ? AND ? {order_clause}
    GROUP BY c.person_id, c.actor_name
    HAVING COUNT(DISTINCT c.movie_id) >= ?
    ORDER BY movie_count DESC, total_revenue DESC
    LIMIT 100
    """,
    (int(year_range[0]), int(year_range[1]), int(min_films)),
)

k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("Total Cast Credits", f"{int(summary['total_credits']):,}", role_mode, PALETTE["gold"])
with k2:
    render_kpi_card("Unique Actors", f"{int(summary['unique_actors']):,}", f"{int(summary['movies_covered']):,} movies", PALETTE["purple"])
with k3:
    if not top_actors.empty:
        freq_top = top_actors.iloc[0]
        render_kpi_card("Most Frequent Actor", freq_top["actor_name"], f"{int(freq_top['movie_count'])} appearances", PALETTE["blue"])
    else:
        render_kpi_card("Most Frequent Actor", "N/A", "Lower min films", PALETTE["blue"])
with k4:
    if not top_actors.empty:
        bo_top = top_actors.sort_values("total_revenue", ascending=False).iloc[0]
        render_kpi_card("Top Box Office Actor", bo_top["actor_name"], format_currency(bo_top["total_revenue"]), PALETTE["teal"])
    else:
        render_kpi_card("Top Box Office Actor", "N/A", "Lower min films", PALETTE["teal"])

st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)

if top_actors.empty:
    st.warning("No actors meet the current minimum appearances filter. Lower the slider in the sidebar.")
    st.stop()

c1, c2 = st.columns(2)
with c1:
    freq_15 = top_actors.head(15).iloc[::-1]
    fig_freq = px.bar(
        freq_15,
        x="movie_count",
        y="actor_name",
        orientation="h",
        color="movie_count",
        color_continuous_scale=["#2D1B69", PALETTE["purple"], PALETTE["gold"]],
        text="movie_count",
        labels={"movie_count": "Movies", "actor_name": ""},
    )
    fig_freq.update_traces(textposition="outside")
    fig_freq.update_layout(coloraxis_showscale=False)
    style_plotly_fig(fig_freq, "Top 15 Most Frequent Actors", height=460)
    st.plotly_chart(fig_freq, width="stretch")

with c2:
    bo_15 = top_actors.dropna(subset=["total_revenue"]).sort_values("total_revenue", ascending=False).head(15).iloc[::-1]
    bo_15["rev_busd"] = bo_15["total_revenue"] / 1e9
    fig_bo = px.bar(
        bo_15,
        x="rev_busd",
        y="actor_name",
        orientation="h",
        color="rev_busd",
        color_continuous_scale=["#134E4A", PALETTE["teal"], PALETTE["gold"]],
        text=bo_15["rev_busd"].map(lambda v: f"${v:.2f}B"),
        labels={"rev_busd": "Total Known Revenue ($B)", "actor_name": ""},
    )
    fig_bo.update_traces(textposition="outside")
    fig_bo.update_layout(coloraxis_showscale=False)
    style_plotly_fig(fig_bo, f"Top 15 Actors by Box Office (min {min_films} films)", height=460)
    st.plotly_chart(fig_bo, width="stretch")

# Gender Breakdown & Rating vs Revenue
c3, c4 = st.columns([1, 1.4])
with c3:
    gender_df = run_query(
        f"""
        SELECT
            CASE c.gender
                WHEN 1 THEN 'Female'
                WHEN 2 THEN 'Male'
                ELSE 'Not Specified'
            END AS gender_label,
            COUNT(*) AS credits
        FROM Cast c
        JOIN Movies m ON c.movie_id = m.movie_id
        WHERE m.release_year BETWEEN ? AND ? {order_clause}
        GROUP BY gender_label
        ORDER BY credits DESC
        """,
        (int(year_range[0]), int(year_range[1])),
    )
    fig_gen = px.pie(
        gender_df,
        names="gender_label",
        values="credits",
        hole=0.52,
        color_discrete_sequence=[PALETTE["blue"], PALETTE["gold"], PALETTE["muted"]],
    )
    style_plotly_fig(fig_gen, "Reported Gender in Cast Credits", height=360)
    st.plotly_chart(fig_gen, width="stretch")

with c4:
    sc_df = top_actors.dropna(subset=["avg_rating", "avg_revenue_musd"]).head(40)
    fig_sc = px.scatter(
        sc_df,
        x="avg_rating",
        y="avg_revenue_musd",
        size="movie_count",
        hover_name="actor_name",
        color="movie_count",
        color_continuous_scale="Plasma",
        labels={"avg_rating": "Avg Movie Rating", "avg_revenue_musd": "Avg Revenue ($M)", "movie_count": "Movies"},
        size_max=28,
    )
    style_plotly_fig(fig_sc, "Appearances: Rating vs. Avg Box Office", height=360)
    st.plotly_chart(fig_sc, width="stretch")

# --- Actor Filmography Explorer ---
st.subheader("🔎 Actor Filmography Lookup")
actor_search = st.text_input("Search any actor in the TMDB 5000 dataset", placeholder="e.g., Samuel L. Jackson, Scarlett Johansson, Tom Hanks, Leonardo DiCaprio...")
if actor_search.strip():
    matches = run_query(
        """
        SELECT c.person_id, c.actor_name, COUNT(DISTINCT c.movie_id) AS films
        FROM Cast c
        WHERE c.actor_name LIKE ?
        GROUP BY c.person_id, c.actor_name
        ORDER BY films DESC
        LIMIT 25
        """,
        (f"%{actor_search.strip()}%",),
    )
else:
    matches = top_actors[["person_id", "actor_name", "movie_count"]].rename(columns={"movie_count": "films"}).head(25)

if matches.empty:
    st.info("No matching actors found.")
else:
    options = matches.apply(lambda r: f"{r['actor_name']} ({int(r['films'])} films) [ID: {int(r['person_id'])}]", axis=1).tolist()
    chosen = st.selectbox("Select actor", options=options)
    pid = int(chosen.split("[ID: ")[1].rstrip("]"))
    filmo = run_query(
        """
        SELECT
            m.title AS Title,
            m.release_year AS Year,
            c.character_name AS Character,
            c.cast_order AS "Billing Order",
            m.vote_average AS Rating,
            m.revenue
        FROM Cast c
        JOIN Movies m ON c.movie_id = m.movie_id
        WHERE c.person_id = ?
        ORDER BY m.release_year DESC
        """,
        (pid,),
    )
    filmo["Revenue"] = filmo["revenue"].apply(format_currency)
    st.dataframe(filmo.drop(columns=["revenue"]), width="stretch", hide_index=True)

st.subheader("Actor Leaderboard")
tbl = top_actors.drop(columns=["person_id"]).head(30).copy()
tbl["total_revenue"] = tbl["total_revenue"].apply(format_currency)
tbl.columns = ["Actor", "Movies", "Avg Rating", "Avg Revenue ($M)", "Total Revenue"]
st.dataframe(tbl, width="stretch", hide_index=True)
