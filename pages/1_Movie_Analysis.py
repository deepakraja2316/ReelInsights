"""Page 1: Movie Analysis — Search, trends, ratings, popularity, and runtime."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from utils.db import get_movie_details, load_movies_df
from utils.filters import apply_movie_filters, render_sidebar_filters
from utils.theme import (
    PALETTE,
    apply_cinematic_theme,
    format_currency,
    render_hero,
    render_kpi_card,
    style_plotly_fig,
)

st.set_page_config(page_title="Movie Analysis | Reel Insights", page_icon="🎞️", layout="wide")
apply_cinematic_theme()

render_hero(
    "Page 1 · Film Explorer",
    "🎞️ Movie Analysis",
    "Explore release trends, ratings, popularity, runtime patterns, and search individual movie profiles.",
)

movies_raw = load_movies_df()
filters = render_sidebar_filters(show_min_votes=True, default_min_votes=0, key_prefix="movie")
df = apply_movie_filters(movies_raw, filters)

if df.empty:
    st.warning("No movies match your current filters. Try widening the year range or removing a filter.")
    st.stop()

# KPIs
k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("Matching Movies", f"{len(df):,}", f"{filters['year_min']}–{filters['year_max']}", PALETTE["gold"])
with k2:
    avg_rating = df.loc[df["vote_count"] > 0, "vote_average"].mean()
    render_kpi_card("Average Rating", f"{avg_rating:.2f} / 10" if avg_rating == avg_rating else "N/A", "Movies with ≥1 vote", PALETTE["teal"])
with k3:
    med_rt = df["runtime"].median()
    render_kpi_card("Median Runtime", f"{med_rt:.0f} min" if med_rt == med_rt else "N/A", "Unknown/0 excluded", PALETTE["blue"])
with k4:
    top_lang = df["language_name"].value_counts().index[0]
    top_lang_pct = df["language_name"].value_counts().iloc[0] / len(df) * 100
    render_kpi_card("Top Language", top_lang, f"{top_lang_pct:.1f}% of selection", PALETTE["purple"])

st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)

# --- Searchable Movie Spotlight ---
st.subheader("🔎 Search Movie Profile")
search_text = st.text_input("Search by movie title", placeholder="e.g., Inception, Interstellar, Avatar, The Dark Knight...")
search_pool = df if not search_text else df[df["title"].str.contains(search_text, case=False, na=False)]
if search_pool.empty:
    st.info("No filtered movie matched that search text.")
else:
    display_options = (
        search_pool.sort_values("popularity", ascending=False)
        .head(200)
        .apply(lambda r: f"{r['title']} ({int(r['release_year']) if r['release_year'] == r['release_year'] else 'N/A'}) [ID: {int(r['movie_id'])}]", axis=1)
        .tolist()
    )
    selected_label = st.selectbox("Select a movie to inspect full details", options=display_options)
    selected_id = int(selected_label.split("[ID: ")[1].rstrip("]"))
    row = search_pool[search_pool["movie_id"] == selected_id].iloc[0]
    details = get_movie_details(selected_id)

    st.markdown(
        f"""
        <div class="movie-spotlight">
            <h3 style="margin:0 0 0.2rem 0; color:{PALETTE['gold']};">{row['title']}
                <span style="color:{PALETTE['muted']}; font-weight:400; font-size:1rem;">
                    ({int(row['release_year']) if row['release_year'] == row['release_year'] else 'N/A'} · {row['language_name']} · {f"{int(row['runtime'])} min" if row['runtime'] == row['runtime'] else 'Runtime N/A'})
                </span>
            </h3>
            <p style="color:{PALETTE['teal']}; font-style:italic; margin:0.15rem 0 0.6rem 0;">{row['tagline'] if row['tagline'] and row['tagline'] == row['tagline'] else ''}</p>
            <p style="color:{PALETTE['text']}; font-size:0.93rem; line-height:1.5;">{row['overview'] if row['overview'] and row['overview'] == row['overview'] else 'No overview available.'}</p>
            <p style="color:{PALETTE['muted']}; font-size:0.86rem; margin-bottom:0;">
                <strong>Genres:</strong> {row['genres'] or 'N/A'} &nbsp;|&nbsp;
                <strong>Rating:</strong> ⭐ {row['vote_average']:.1f} ({int(row['vote_count']):,} votes) &nbsp;|&nbsp;
                <strong>Budget:</strong> {format_currency(row['budget'])} &nbsp;|&nbsp;
                <strong>Revenue:</strong> {format_currency(row['revenue'])} &nbsp;|&nbsp;
                <strong>Profit:</strong> {format_currency(row['profit'])}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    d1, d2, d3 = st.columns([1.2, 1.2, 1])
    with d1:
        st.caption("**Top Billed Cast**")
        if not details["cast"].empty:
            st.dataframe(details["cast"][["actor_name", "character_name"]].rename(columns={"actor_name": "Actor", "character_name": "Character"}), width="stretch", hide_index=True, height=220)
        else:
            st.write("No cast records available.")
    with d2:
        st.caption("**Key Crew**")
        if not details["crew"].empty:
            st.dataframe(details["crew"][["crew_name", "job"]].rename(columns={"crew_name": "Name", "job": "Role"}), width="stretch", hide_index=True, height=220)
        else:
            st.write("No crew records available.")
    with d3:
        st.caption("**Keywords**")
        if not details["keywords"].empty:
            pills = "".join(f"<span class='kw-pill'>{kw}</span>" for kw in details["keywords"]["keyword_name"])
            st.markdown(pills, unsafe_allow_html=True)
        else:
            st.write("No keywords tagged.")

st.markdown("---")

# --- Charts Row 1: Releases & Language ---
c1, c2 = st.columns(2)
with c1:
    yr = df.groupby("release_year").size().reset_index(name="movie_count")
    fig_yr = px.area(
        yr,
        x="release_year",
        y="movie_count",
        color_discrete_sequence=[PALETTE["blue"]],
        labels={"release_year": "Release Year", "movie_count": "Movies"},
    )
    fig_yr.update_traces(line=dict(width=2.5), fillcolor="rgba(88, 166, 255, 0.22)")
    style_plotly_fig(fig_yr, "Movie Releases by Year", height=360)
    st.plotly_chart(fig_yr, width="stretch")

with c2:
    lang = df["language_name"].value_counts().head(10).reset_index()
    lang.columns = ["Language", "Movies"]
    fig_lang = px.bar(
        lang.iloc[::-1],
        x="Movies",
        y="Language",
        orientation="h",
        color="Movies",
        color_continuous_scale=["#1D3557", PALETTE["teal"], PALETTE["gold"]],
    )
    fig_lang.update_layout(coloraxis_showscale=False)
    style_plotly_fig(fig_lang, "Top 10 Original Languages", height=360)
    st.plotly_chart(fig_lang, width="stretch")

# --- Charts Row 2: Ratings & Runtime ---
c3, c4 = st.columns(2)
with c3:
    rated = df[df["vote_count"] > 0]
    fig_rat = px.histogram(
        rated,
        x="vote_average",
        nbins=28,
        color_discrete_sequence=[PALETTE["gold"]],
        labels={"vote_average": "TMDB Rating (0–10)"},
    )
    style_plotly_fig(fig_rat, "Rating Distribution (vote_count > 0)", height=350)
    st.plotly_chart(fig_rat, width="stretch")

with c4:
    rt = df[df["runtime"].between(30, 260)]
    fig_rt = px.histogram(
        rt,
        x="runtime",
        nbins=30,
        color_discrete_sequence=[PALETTE["teal"]],
        labels={"runtime": "Runtime (minutes)"},
    )
    style_plotly_fig(fig_rt, "Runtime Distribution (30–260 min)", height=350)
    st.plotly_chart(fig_rt, width="stretch")

# --- Scatter: Popularity vs Rating ---
st.subheader("Popularity vs. Audience Rating")
pop_cap = df["popularity"].quantile(0.995) if len(df) > 20 else df["popularity"].max()
scatter_df = df[(df["vote_count"] > 0) & (df["popularity"] <= pop_cap)].copy()
scatter_df["rev_display"] = scatter_df["revenue"].fillna(0)
fig_sc = px.scatter(
    scatter_df,
    x="vote_average",
    y="popularity",
    size=scatter_df["vote_count"].clip(lower=10),
    color="release_year",
    hover_name="title",
    hover_data={"release_year": True, "vote_average": True, "vote_count": True, "genres": True},
    color_continuous_scale="Plasma",
    labels={"vote_average": "TMDB Rating", "popularity": "Popularity Score", "release_year": "Year"},
    size_max=28,
)
style_plotly_fig(fig_sc, "Popularity vs. Rating (bubble size = vote count, top 0.5% outliers trimmed)", height=430)
st.plotly_chart(fig_sc, width="stretch")

# --- Rankings Table ---
st.subheader("Filtered Movies Ranking")
sort_by = st.selectbox("Sort movies by", ["popularity", "vote_average", "vote_count", "revenue", "runtime"], format_func=lambda s: s.replace("_", " ").title())
top_tbl = df.sort_values(sort_by, ascending=False).head(30)[
    ["title", "release_year", "language_name", "genres", "runtime", "vote_average", "vote_count", "popularity", "revenue"]
].copy()
top_tbl["revenue"] = top_tbl["revenue"].apply(format_currency)
top_tbl.columns = ["Title", "Year", "Language", "Genres", "Runtime (m)", "Rating", "Votes", "Popularity", "Revenue"]
st.dataframe(top_tbl, width="stretch", hide_index=True)
