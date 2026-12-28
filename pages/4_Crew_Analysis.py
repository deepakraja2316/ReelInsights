"""Page 4: Crew Analysis — Directors, departments, jobs & director-actor collaborations."""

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

st.set_page_config(page_title="Crew Analysis | Reel Insights", page_icon="🎥", layout="wide")
apply_cinematic_theme()

render_hero(
    "Page 4 · Behind the Camera",
    "🎥 Crew & Director Analysis",
    "Examine top-grossing and highest-rated directors, crew department sizes, key roles, and frequent collaborations.",
)

st.sidebar.markdown("### 🎥 Crew Page Filters")
year_range = st.sidebar.slider("Release Year Range", 1916, 2017, (1970, 2017), key="crew_yr")
min_dir_films = st.sidebar.slider("Minimum Directed Movies", 1, 15, 4, key="crew_min_dir")

summary = run_query(
    """
    SELECT
        COUNT(*) AS total_credits,
        COUNT(DISTINCT cr.person_id) AS unique_crew,
        COUNT(DISTINCT CASE WHEN cr.job = 'Director' THEN cr.person_id END) AS unique_directors,
        COUNT(DISTINCT cr.department) AS departments
    FROM Crew cr
    JOIN Movies m ON cr.movie_id = m.movie_id
    WHERE m.release_year BETWEEN ? AND ?
    """,
    (int(year_range[0]), int(year_range[1])),
).iloc[0]

directors = run_query(
    """
    SELECT
        cr.person_id,
        cr.crew_name AS director_name,
        COUNT(DISTINCT cr.movie_id) AS movie_count,
        ROUND(AVG(CASE WHEN m.vote_count >= 50 THEN m.vote_average END), 2) AS avg_rating,
        ROUND(AVG(m.popularity), 2) AS avg_popularity,
        ROUND(AVG(m.revenue) / 1e6, 2) AS avg_revenue_musd,
        SUM(m.revenue) AS total_revenue
    FROM Crew cr
    JOIN Movies m ON cr.movie_id = m.movie_id
    WHERE cr.job = 'Director' AND m.release_year BETWEEN ? AND ?
    GROUP BY cr.person_id, cr.crew_name
    HAVING COUNT(DISTINCT cr.movie_id) >= ?
    ORDER BY total_revenue DESC
    LIMIT 100
    """,
    (int(year_range[0]), int(year_range[1]), int(min_dir_films)),
)

k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("Total Crew Credits", f"{int(summary['total_credits']):,}", f"{int(summary['departments'])} departments", PALETTE["gold"])
with k2:
    render_kpi_card("Unique Crew Members", f"{int(summary['unique_crew']):,}", f"{int(summary['unique_directors']):,} directors", PALETTE["blue"])
with k3:
    if not directors.empty:
        top_d = directors.iloc[0]
        render_kpi_card("Top Box Office Director", top_d["director_name"], format_currency(top_d["total_revenue"]), PALETTE["teal"])
    else:
        render_kpi_card("Top Box Office Director", "N/A", "Lower min films", PALETTE["teal"])
with k4:
    rated_dirs = directors.dropna(subset=["avg_rating"]).sort_values("avg_rating", ascending=False)
    if not rated_dirs.empty:
        top_r = rated_dirs.iloc[0]
        render_kpi_card("Top Rated Director", top_r["director_name"], f"⭐ {top_r['avg_rating']:.2f} ({int(top_r['movie_count'])} films)", PALETTE["purple"])
    else:
        render_kpi_card("Top Rated Director", "N/A", "Lower min films", PALETTE["purple"])

st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)

if directors.empty:
    st.warning("No directors meet the current minimum film filter. Try lowering it in the sidebar.")
    st.stop()

c1, c2 = st.columns(2)
with c1:
    d_bo = directors.dropna(subset=["total_revenue"]).head(15).iloc[::-1]
    d_bo["rev_busd"] = d_bo["total_revenue"] / 1e9
    fig_bo = px.bar(
        d_bo,
        x="rev_busd",
        y="director_name",
        orientation="h",
        color="rev_busd",
        color_continuous_scale=["#1E3A5F", PALETTE["teal"], PALETTE["gold"]],
        text=d_bo["rev_busd"].map(lambda v: f"${v:.2f}B"),
        labels={"rev_busd": "Total Known Revenue ($B)", "director_name": ""},
    )
    fig_bo.update_traces(textposition="outside")
    fig_bo.update_layout(coloraxis_showscale=False)
    style_plotly_fig(fig_bo, f"Top 15 Directors by Box Office (min {min_dir_films} films)", height=460)
    st.plotly_chart(fig_bo, width="stretch")

with c2:
    d_rat = directors.dropna(subset=["avg_rating"]).sort_values(["avg_rating", "movie_count"], ascending=False).head(15).iloc[::-1]
    fig_rat = px.bar(
        d_rat,
        x="avg_rating",
        y="director_name",
        orientation="h",
        color="avg_rating",
        color_continuous_scale=["#2D1B69", PALETTE["purple"], PALETTE["gold"]],
        text=d_rat["avg_rating"].map(lambda v: f"{v:.2f}"),
        labels={"avg_rating": "Avg Rating (movies w/ ≥50 votes)", "director_name": ""},
    )
    fig_rat.update_traces(textposition="outside")
    fig_rat.update_layout(coloraxis_showscale=False, xaxis=dict(range=[5.5, 9.0]))
    style_plotly_fig(fig_rat, f"Top 15 Directors by Avg Rating (min {min_dir_films} films)", height=460)
    st.plotly_chart(fig_rat, width="stretch")

# Department & Collaboration Analysis
c3, c4 = st.columns(2)
with c3:
    dept_df = run_query(
        """
        SELECT cr.department, COUNT(*) AS credits
        FROM Crew cr
        JOIN Movies m ON cr.movie_id = m.movie_id
        WHERE m.release_year BETWEEN ? AND ?
        GROUP BY cr.department
        ORDER BY credits DESC
        """,
        (int(year_range[0]), int(year_range[1])),
    )
    fig_dept = px.bar(
        dept_df.iloc[::-1],
        x="credits",
        y="department",
        orientation="h",
        color="credits",
        color_continuous_scale=["#134E4A", PALETTE["blue"], PALETTE["gold"]],
        labels={"credits": "Total Crew Credits", "department": ""},
    )
    fig_dept.update_layout(coloraxis_showscale=False)
    style_plotly_fig(fig_dept, "Crew Credits by Department", height=400)
    st.plotly_chart(fig_dept, width="stretch")

with c4:
    st.subheader("🤝 Top Director–Actor Collaborations")
    collab_df = run_query(
        """
        SELECT
            cr.crew_name AS Director,
            ca.actor_name AS Actor,
            COUNT(DISTINCT cr.movie_id) AS Films,
            ROUND(AVG(m.vote_average), 2) AS "Avg Rating",
            SUM(m.revenue) AS total_rev
        FROM Crew cr
        JOIN Cast ca ON cr.movie_id = ca.movie_id AND ca.cast_order < 5
        JOIN Movies m ON cr.movie_id = m.movie_id
        WHERE cr.job = 'Director' AND m.release_year BETWEEN ? AND ?
        GROUP BY cr.person_id, cr.crew_name, ca.person_id, ca.actor_name
        HAVING COUNT(DISTINCT cr.movie_id) >= 4
        ORDER BY Films DESC, total_rev DESC
        LIMIT 20
        """,
        (int(year_range[0]), int(year_range[1])),
    )
    collab_df["Total Revenue"] = collab_df["total_rev"].apply(format_currency)
    st.dataframe(collab_df.drop(columns=["total_rev"]), width="stretch", hide_index=True, height=345)

# Director Filmography Lookup
st.subheader("🔎 Director Filmography Lookup")
dir_search = st.text_input("Search any director", placeholder="e.g., Christopher Nolan, Steven Spielberg, Martin Scorsese, Quentin Tarantino...")
if dir_search.strip():
    matches = run_query(
        """
        SELECT cr.person_id, cr.crew_name AS director_name, COUNT(DISTINCT cr.movie_id) AS films
        FROM Crew cr
        WHERE cr.job = 'Director' AND cr.crew_name LIKE ?
        GROUP BY cr.person_id, cr.crew_name
        ORDER BY films DESC LIMIT 20
        """,
        (f"%{dir_search.strip()}%",),
    )
else:
    matches = directors[["person_id", "director_name", "movie_count"]].rename(columns={"movie_count": "films"}).head(20)

if not matches.empty:
    opts = matches.apply(lambda r: f"{r['director_name']} ({int(r['films'])} films) [ID: {int(r['person_id'])}]", axis=1).tolist()
    chosen = st.selectbox("Select director", opts)
    did = int(chosen.split("[ID: ")[1].rstrip("]"))
    filmo = run_query(
        """
        SELECT m.title AS Title, m.release_year AS Year, m.runtime AS "Runtime (m)",
               m.vote_average AS Rating, m.budget, m.revenue, m.profit
        FROM Crew cr
        JOIN Movies m ON cr.movie_id = m.movie_id
        WHERE cr.person_id = ? AND cr.job = 'Director'
        ORDER BY m.release_year DESC
        """,
        (did,),
    )
    for col in ("budget", "revenue", "profit"):
        filmo[col.title()] = filmo[col].apply(format_currency)
    st.dataframe(filmo.drop(columns=["budget", "revenue", "profit"]), width="stretch", hide_index=True)

# Top Crew Roles
st.subheader("Most Common Crew Jobs")
jobs_df = run_query(
    """
    SELECT job AS Job, department AS Department, COUNT(*) AS Credits,
           COUNT(DISTINCT person_id) AS "Unique People"
    FROM Crew
    GROUP BY job, department
    ORDER BY Credits DESC
    LIMIT 15
    """
)
st.dataframe(jobs_df, width="stretch", hide_index=True)
