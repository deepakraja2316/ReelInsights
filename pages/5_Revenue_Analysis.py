"""Page 5: Revenue Analysis — Budget vs revenue, profitability, ROI, losses & YoY growth."""

from __future__ import annotations

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.db import load_movies_df
from utils.filters import apply_movie_filters, render_sidebar_filters
from utils.theme import (
    PALETTE,
    apply_cinematic_theme,
    format_currency,
    render_hero,
    render_kpi_card,
    style_plotly_fig,
)

st.set_page_config(page_title="Revenue Analysis | Reel Insights", page_icon="💰", layout="wide")
apply_cinematic_theme()

render_hero(
    "Page 5 · Box Office Economics",
    "💰 Revenue, Budget & Profitability",
    "Analyze production budgets, worldwide box office earnings, net profits, return on investment (ROI), and major flops.",
)

movies_raw = load_movies_df()
filters = render_sidebar_filters(show_min_votes=False, key_prefix="rev")
df = apply_movie_filters(movies_raw, filters)

# Require both budget and revenue known (>0) for profit/ROI metrics
fin = df.dropna(subset=["budget", "revenue"]).copy()
min_budget_filter = st.sidebar.selectbox(
    "Minimum Budget Threshold (for ROI & scatter)",
    options=[0, 100_000, 1_000_000, 5_000_000, 10_000_000],
    index=1,
    format_func=lambda v: "Any > $0" if v == 0 else format_currency(v),
    key="rev_min_budget",
)
fin_clean = fin[fin["budget"] >= min_budget_filter].copy()

if fin_clean.empty:
    st.warning("No movies with known budget & revenue match the selected filters.")
    st.stop()

total_budget = fin_clean["budget"].sum()
total_revenue = fin_clean["revenue"].sum()
total_profit = fin_clean["profit"].sum()
profitable_pct = (fin_clean["profit"] > 0).mean() * 100
corr = fin_clean["budget"].corr(fin_clean["revenue"])

k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    render_kpi_card("Sample Size", f"{len(fin_clean):,}", "Known budget & revenue", PALETTE["blue"])
with k2:
    render_kpi_card("Total Budget", format_currency(total_budget), f"Avg: {format_currency(fin_clean['budget'].mean())}", PALETTE["coral"])
with k3:
    render_kpi_card("Total Revenue", format_currency(total_revenue), f"Avg: {format_currency(fin_clean['revenue'].mean())}", PALETTE["gold"])
with k4:
    render_kpi_card("Net Profit", format_currency(total_profit), f"Budget↔Rev r = {corr:.2f}", PALETTE["teal"])
with k5:
    render_kpi_card("Broke Even / Profit", f"{profitable_pct:.1f}%", "Revenue > Budget (pre-marketing)", PALETTE["purple"])

st.markdown(
    """
    <div class="section-note">
        <strong>Financial Caveat:</strong> TMDB reports <em>production budgets</em> and <em>nominal historical USD</em>
        worldwide box office revenues (excluding marketing/distribution costs and inflation). Movies with <code>$0</code>
        budget or revenue are excluded here so metrics aren't skewed by missing data.
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Interactive Budget vs Revenue Scatter ---
st.subheader("Budget vs. Box Office Revenue")
scatter_df = fin_clean.copy()
scatter_df["budget_m"] = scatter_df["budget"] / 1e6
scatter_df["revenue_m"] = scatter_df["revenue"] / 1e6
scatter_df["profit_m"] = scatter_df["profit"] / 1e6
scatter_df["outcome"] = np.where(scatter_df["profit"] >= 0, "Profitable", "Loss")

log_scale = st.checkbox("Use logarithmic axes (helpful for viewing low-budget films)", value=False)
fig_sc = px.scatter(
    scatter_df,
    x="budget_m",
    y="revenue_m",
    color="outcome",
    color_discrete_map={"Profitable": PALETTE["teal"], "Loss": PALETTE["coral"]},
    hover_name="title",
    hover_data={
        "release_year": True,
        "budget_m": ":.1f",
        "revenue_m": ":.1f",
        "profit_m": ":.1f",
        "roi_pct": ":.1f",
        "vote_average": True,
        "outcome": False,
    },
    log_x=log_scale,
    log_y=log_scale,
    opacity=0.68,
    labels={"budget_m": "Budget ($M)", "revenue_m": "Revenue ($M)"},
)
max_b = float(scatter_df["budget_m"].max())
min_b = max(float(scatter_df["budget_m"].min()), 0.01) if log_scale else 0.0
fig_sc.add_trace(
    go.Scatter(
        x=[min_b, max_b],
        y=[min_b, max_b],
        mode="lines",
        line=dict(color=PALETTE["gold"], dash="dash", width=2),
        name="Break-Even Line (Rev = Budget)",
    )
)
style_plotly_fig(fig_sc, f"Budget vs. Worldwide Revenue (Pearson r = {corr:.2f}, n = {len(scatter_df):,})", height=470)
st.plotly_chart(fig_sc, width="stretch")

# --- Yearly Revenue & YoY Growth ---
c1, c2 = st.columns(2)
with c1:
    yr = (
        fin_clean.groupby("release_year")
        .agg(total_budget=("budget", "sum"), total_revenue=("revenue", "sum"))
        .reset_index()
    )
    yr["budget_b"] = yr["total_budget"] / 1e9
    yr["revenue_b"] = yr["total_revenue"] / 1e9
    fig_yr = go.Figure()
    fig_yr.add_trace(go.Bar(x=yr["release_year"], y=yr["budget_b"], name="Total Budget ($B)", marker_color=PALETTE["coral"]))
    fig_yr.add_trace(go.Bar(x=yr["release_year"], y=yr["revenue_b"], name="Total Revenue ($B)", marker_color=PALETTE["gold"]))
    fig_yr.update_layout(barmode="group", xaxis_title="Year", yaxis_title="USD Billions")
    style_plotly_fig(fig_yr, "Total Budget vs. Revenue by Release Year", height=370)
    st.plotly_chart(fig_yr, width="stretch")

with c2:
    yr["yoy_pct"] = yr["total_revenue"].pct_change() * 100
    yr_yoy = yr.dropna(subset=["yoy_pct"])
    colors = [PALETTE["teal"] if v >= 0 else PALETTE["coral"] for v in yr_yoy["yoy_pct"]]
    fig_yoy = go.Bar(
        x=yr_yoy["release_year"],
        y=yr_yoy["yoy_pct"],
        marker_color=colors,
        name="YoY Revenue %",
    )
    fig2 = go.Figure(fig_yoy)
    fig2.update_layout(xaxis_title="Year", yaxis_title="YoY Change (%)")
    style_plotly_fig(fig2, "Year-over-Year Total Revenue Growth (%)", height=370)
    st.plotly_chart(fig2, width="stretch")

# --- Financial Ranking Tabs ---
st.subheader("Financial Leaderboards")
t1, t2, t3, t4 = st.tabs(["🏆 Highest-Grossing", "💎 Most Profitable", "🚀 Highest ROI % (Budget ≥ $5M)", "📉 Biggest Losses"])


def _format_fin_table(sub: object) -> object:
    cols = sub[["title", "release_year", "genres", "budget", "revenue", "profit", "roi_pct", "vote_average"]].copy()
    for c in ("budget", "revenue", "profit"):
        cols[c] = cols[c].apply(format_currency)
    cols["roi_pct"] = cols["roi_pct"].map(lambda v: f"{v:,.1f}%" if v == v else "N/A")
    cols.columns = ["Title", "Year", "Genres", "Budget", "Revenue", "Profit / Loss", "ROI", "Rating"]
    return cols


with t1:
    st.dataframe(_format_fin_table(fin_clean.sort_values("revenue", ascending=False).head(20)), width="stretch", hide_index=True)
with t2:
    st.dataframe(_format_fin_table(fin_clean.sort_values("profit", ascending=False).head(20)), width="stretch", hide_index=True)
with t3:
    roi_pool = fin_clean[fin_clean["budget"] >= 5_000_000].sort_values("roi_pct", ascending=False).head(20)
    st.dataframe(_format_fin_table(roi_pool), width="stretch", hide_index=True)
with t4:
    st.dataframe(_format_fin_table(fin_clean.sort_values("profit", ascending=True).head(20)), width="stretch", hide_index=True)

# Download filtered financials CSV
csv_bytes = fin_clean[
    ["movie_id", "title", "release_year", "language_name", "genres", "budget", "revenue", "profit", "roi_pct", "vote_average"]
].to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download Filtered Financial Data (CSV)",
    data=csv_bytes,
    file_name="reel_insights_filtered_financials.csv",
    mime="text/csv",
)
