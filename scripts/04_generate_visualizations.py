"""Generate 11 publication-quality Matplotlib/Seaborn EDA charts for Reel Insights.

All charts pull real, cleaned data directly from data/reel_insights.db and save
high-DPI PNG images inside visualizations/.
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Non-interactive backend for headless execution
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import config

# Cinematic dark palette
BG_COLOR = "#0B0F19"
PANEL_COLOR = "#131926"
TEXT_COLOR = "#F1F5F9"
MUTED_COLOR = "#94A3B8"
GRID_COLOR = "#253047"
ACCENT_GOLD = "#F5B942"
ACCENT_TEAL = "#2EC4B6"
ACCENT_CORAL = "#E5534B"
ACCENT_BLUE = "#58A6FF"
ACCENT_PURPLE = "#A78BFA"


def configure_style() -> None:
    """Apply consistent dark cinematic styling across all Matplotlib/Seaborn charts."""
    sns.set_theme(style="dark")
    plt.rcParams.update(
        {
            "figure.facecolor": BG_COLOR,
            "axes.facecolor": PANEL_COLOR,
            "axes.edgecolor": GRID_COLOR,
            "axes.labelcolor": TEXT_COLOR,
            "axes.titlecolor": TEXT_COLOR,
            "text.color": TEXT_COLOR,
            "xtick.color": MUTED_COLOR,
            "ytick.color": MUTED_COLOR,
            "grid.color": GRID_COLOR,
            "grid.alpha": 0.45,
            "legend.facecolor": PANEL_COLOR,
            "legend.edgecolor": GRID_COLOR,
            "font.family": "DejaVu Sans",
            "savefig.facecolor": BG_COLOR,
            "savefig.dpi": 160,
            "savefig.bbox": "tight",
        }
    )


def add_footer(fig: plt.Figure, note: str = "Source: TMDB 5000 Movie Dataset (historical coverage through early 2017)") -> None:
    fig.text(0.01, -0.02, note, fontsize=8, color=MUTED_COLOR, style="italic")


def save_chart(fig: plt.Figure, filename: str) -> None:
    out_path = config.VISUALIZATIONS_DIR / filename
    fig.savefig(out_path, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    print(f"  [OK] Saved {out_path.name}")


def plot_movies_per_year(conn: sqlite3.Connection) -> None:
    df = pd.read_sql_query(
        """
        SELECT release_year, COUNT(*) AS movie_count, AVG(revenue) / 1e6 AS avg_revenue_musd
        FROM Movies
        WHERE release_year BETWEEN 1960 AND 2016
        GROUP BY release_year
        ORDER BY release_year
        """,
        conn,
    )
    fig, ax1 = plt.subplots(figsize=(12, 5.5))
    ax1.bar(df["release_year"], df["movie_count"], color=ACCENT_BLUE, alpha=0.75, label="Movies Released")
    ax1.set_title("Movie Releases & Average Box Office Revenue by Year (1960–2016)", fontsize=14, fontweight="bold", pad=14)
    ax1.set_xlabel("Release Year")
    ax1.set_ylabel("Number of Movies", color=ACCENT_BLUE)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    ax2 = ax1.twinx()
    ax2.plot(df["release_year"], df["avg_revenue_musd"], color=ACCENT_GOLD, linewidth=2.2, label="Avg Revenue ($M)")
    ax2.set_ylabel("Average Known Revenue ($ Millions)", color=ACCENT_GOLD)
    ax2.tick_params(axis="y", colors=ACCENT_GOLD)
    ax2.spines["right"].set_color(GRID_COLOR)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=True)
    add_footer(fig, "Note: Average revenue computed on movies with reported revenue > $0. Source: TMDB 5000.")
    save_chart(fig, "01_movies_per_year.png")


def plot_genre_distribution(conn: sqlite3.Connection) -> None:
    df = pd.read_sql_query(
        """
        SELECT g.genre_name, COUNT(mg.movie_id) AS movie_count
        FROM Genres g
        JOIN Movie_Genres mg ON g.genre_id = mg.genre_id
        GROUP BY g.genre_name
        ORDER BY movie_count ASC
        """,
        conn,
    )
    fig, ax = plt.subplots(figsize=(10.5, 6.5))
    colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(df)))
    bars = ax.barh(df["genre_name"], df["movie_count"], color=colors)
    for bar, val in zip(bars, df["movie_count"]):
        ax.text(val + 25, bar.get_y() + bar.get_height() / 2, f"{val:,}", va="center", fontsize=8.5, color=TEXT_COLOR)
    ax.set_title("Movie Count by Genre (Multi-Genre Movies Counted per Genre)", fontsize=13.5, fontweight="bold", pad=12)
    ax.set_xlabel("Number of Movie-Genre Assignments")
    ax.set_ylabel("Genre")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_xlim(0, df["movie_count"].max() * 1.12)
    add_footer(fig)
    save_chart(fig, "02_genre_distribution.png")


def plot_genre_performance(conn: sqlite3.Connection) -> None:
    df = pd.read_sql_query(
        """
        SELECT
            g.genre_name,
            AVG(m.revenue) / 1e6 AS avg_revenue_musd,
            AVG(m.vote_average) AS avg_rating,
            COUNT(*) AS cnt
        FROM Genres g
        JOIN Movie_Genres mg ON g.genre_id = mg.genre_id
        JOIN Movies m ON mg.movie_id = m.movie_id
        WHERE m.revenue IS NOT NULL
        GROUP BY g.genre_name
        HAVING COUNT(*) >= 15
        ORDER BY avg_revenue_musd DESC
        """,
        conn,
    )
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 6), sharey=True)
    df_plot = df.sort_values("avg_revenue_musd", ascending=True)
    ax1.barh(df_plot["genre_name"], df_plot["avg_revenue_musd"], color=ACCENT_GOLD, alpha=0.9)
    ax1.set_title("Avg Known Revenue ($M)", fontsize=12, fontweight="bold")
    ax1.set_xlabel("USD Millions")
    ax1.grid(axis="x", linestyle="--", alpha=0.4)

    ax2.barh(df_plot["genre_name"], df_plot["avg_rating"], color=ACCENT_TEAL, alpha=0.9)
    ax2.set_title("Avg TMDB Rating (0–10)", fontsize=12, fontweight="bold")
    ax2.set_xlabel("Average Vote Rating")
    ax2.set_xlim(5.0, 7.6)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)

    fig.suptitle("Genre Performance: Revenue vs. Audience Rating (Known Revenue Movies)", fontsize=14, fontweight="bold", y=1.02)
    add_footer(fig)
    save_chart(fig, "03_genre_performance.png")


def plot_ratings_and_popularity(conn: sqlite3.Connection) -> None:
    df = pd.read_sql_query(
        "SELECT vote_average, popularity, vote_count FROM Movies WHERE vote_count > 0",
        conn,
    )
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5))
    sns.histplot(df["vote_average"], bins=28, kde=True, color=ACCENT_GOLD, ax=ax1, edgecolor=BG_COLOR)
    mean_r = df["vote_average"].mean()
    ax1.axvline(mean_r, color=ACCENT_CORAL, linestyle="--", linewidth=1.8, label=f"Mean: {mean_r:.2f}")
    ax1.set_title("Distribution of Audience Ratings", fontsize=12.5, fontweight="bold")
    ax1.set_xlabel("TMDB Vote Average (0–10)")
    ax1.set_ylabel("Number of Movies")
    ax1.legend()
    ax1.grid(axis="y", linestyle="--", alpha=0.35)

    pop_clip = df["popularity"].clip(upper=df["popularity"].quantile(0.99))
    sns.histplot(pop_clip, bins=32, kde=True, color=ACCENT_PURPLE, ax=ax2, edgecolor=BG_COLOR)
    ax2.set_title("Distribution of Popularity Score (Capped at 99th Pct)", fontsize=12.5, fontweight="bold")
    ax2.set_xlabel("TMDB Popularity Score")
    ax2.set_ylabel("Number of Movies")
    ax2.grid(axis="y", linestyle="--", alpha=0.35)

    fig.suptitle("Ratings & Popularity Distributions (Movies with ≥ 1 Vote)", fontsize=14, fontweight="bold", y=1.03)
    add_footer(fig)
    save_chart(fig, "04_ratings_popularity_dist.png")


def plot_runtime_analysis(conn: sqlite3.Connection) -> None:
    df = pd.read_sql_query(
        "SELECT runtime, vote_average FROM Movies WHERE runtime BETWEEN 30 AND 260",
        conn,
    )
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5))
    sns.histplot(df["runtime"], bins=30, kde=True, color=ACCENT_TEAL, ax=ax1, edgecolor=BG_COLOR)
    med_rt = df["runtime"].median()
    ax1.axvline(med_rt, color=ACCENT_GOLD, linestyle="--", linewidth=1.8, label=f"Median: {med_rt:.0f} min")
    ax1.set_title("Movie Runtime Distribution (30–260 min)", fontsize=12.5, fontweight="bold")
    ax1.set_xlabel("Runtime (Minutes)")
    ax1.set_ylabel("Number of Movies")
    ax1.legend()
    ax1.grid(axis="y", linestyle="--", alpha=0.35)

    df["bucket"] = pd.cut(
        df["runtime"],
        bins=[0, 90, 120, 150, 300],
        labels=["<90m", "90–120m", "120–150m", "150m+"],
    )
    sns.boxplot(
        data=df,
        x="bucket",
        y="vote_average",
        hue="bucket",
        palette=[ACCENT_BLUE, ACCENT_TEAL, ACCENT_GOLD, ACCENT_CORAL],
        legend=False,
        ax=ax2,
    )
    ax2.set_title("Rating Distribution by Runtime Category", fontsize=12.5, fontweight="bold")
    ax2.set_xlabel("Runtime Category")
    ax2.set_ylabel("TMDB Vote Average")
    ax2.grid(axis="y", linestyle="--", alpha=0.35)

    add_footer(fig)
    save_chart(fig, "05_runtime_analysis.png")


def plot_budget_vs_revenue(conn: sqlite3.Connection) -> None:
    df = pd.read_sql_query(
        """
        SELECT budget / 1e6 AS budget_musd, revenue / 1e6 AS revenue_musd, vote_average, profit
        FROM Movies
        WHERE budget IS NOT NULL AND revenue IS NOT NULL AND budget >= 100000 AND revenue >= 100000
        """,
        conn,
    )
    fig, ax = plt.subplots(figsize=(11, 6.2))
    sc = ax.scatter(
        df["budget_musd"],
        df["revenue_musd"],
        c=df["vote_average"],
        cmap="plasma",
        alpha=0.62,
        s=26,
        edgecolors="none",
    )
    max_val = max(df["budget_musd"].max(), df["revenue_musd"].max())
    line_vals = np.linspace(0, min(df["budget_musd"].max() * 1.05, 420), 100)
    ax.plot(line_vals, line_vals, color=ACCENT_CORAL, linestyle="--", linewidth=1.6, label="Break-Even Line (Revenue = Budget)")
    cbar = fig.colorbar(sc, ax=ax)
    cbar.set_label("TMDB Rating", color=TEXT_COLOR)
    cbar.ax.yaxis.set_tick_params(color=MUTED_COLOR)
    plt.setp(cbar.ax.get_yticklabels(), color=MUTED_COLOR)

    corr = df["budget_musd"].corr(df["revenue_musd"])
    ax.set_title(f"Budget vs. Box Office Revenue (Pearson r = {corr:.2f}, n = {len(df):,})", fontsize=13.5, fontweight="bold", pad=12)
    ax.set_xlabel("Production Budget ($ Millions)")
    ax.set_ylabel("Worldwide Revenue ($ Millions)")
    ax.set_xlim(0, df["budget_musd"].max() * 1.04)
    ax.set_ylim(0, df["revenue_musd"].max() * 1.05)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}M"))
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}M"))
    ax.legend(loc="upper left")
    ax.grid(True, linestyle="--", alpha=0.35)
    add_footer(fig, "Note: Excludes movies with missing/zero or <$100K budget/revenue. Source: TMDB 5000.")
    save_chart(fig, "06_budget_vs_revenue.png")


def plot_top_grossing(conn: sqlite3.Connection) -> None:
    df = pd.read_sql_query(
        """
        SELECT title, release_year, revenue / 1e9 AS revenue_busd, budget / 1e9 AS budget_busd
        FROM Movies
        WHERE revenue IS NOT NULL
        ORDER BY revenue DESC
        LIMIT 15
        """,
        conn,
    )
    df["label"] = df["title"] + " (" + df["release_year"].astype("Int64").astype(str) + ")"
    df = df.iloc[::-1]
    fig, ax = plt.subplots(figsize=(11, 6.5))
    y = np.arange(len(df))
    ax.barh(y - 0.18, df["revenue_busd"], height=0.36, color=ACCENT_GOLD, label="Worldwide Revenue ($B)")
    ax.barh(y + 0.18, df["budget_busd"].fillna(0), height=0.36, color=ACCENT_CORAL, label="Production Budget ($B)")
    ax.set_yticks(y)
    ax.set_yticklabels(df["label"], fontsize=9)
    for i, rev in enumerate(df["revenue_busd"]):
        ax.text(rev + 0.03, i - 0.18, f"${rev:.2f}B", va="center", fontsize=8, color=ACCENT_GOLD)
    ax.set_title("Top 15 Highest-Grossing Movies vs. Production Budget", fontsize=13.5, fontweight="bold", pad=12)
    ax.set_xlabel("USD Billions")
    ax.set_xlim(0, df["revenue_busd"].max() * 1.15)
    ax.legend(loc="lower right")
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    add_footer(fig)
    save_chart(fig, "07_top_grossing_movies.png")


def plot_language_distribution(conn: sqlite3.Connection) -> None:
    df = pd.read_sql_query(
        """
        SELECT original_language, COUNT(*) AS movie_count
        FROM Movies
        GROUP BY original_language
        ORDER BY movie_count DESC
        LIMIT 12
        """,
        conn,
    )
    df["lang_name"] = df["original_language"].map(lambda c: f"{config.LANGUAGE_MAP.get(c, c.upper())} ({c})")
    # Show non-English separately on the right panel so bars are readable
    non_en = df[df["original_language"] != "en"].iloc[::-1]
    total_movies = pd.read_sql_query("SELECT COUNT(*) AS n FROM Movies", conn).iloc[0, 0]
    en_count = int(df.loc[df["original_language"] == "en", "movie_count"].sum())
    other_count = int(total_movies - en_count)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.4), gridspec_kw={"width_ratios": [1, 1.5]})
    ax1.pie(
        [en_count, other_count],
        labels=[f"English\n({en_count:,})", f"Non-English\n({other_count:,})"],
        autopct="%1.1f%%",
        colors=[ACCENT_BLUE, ACCENT_GOLD],
        startangle=140,
        wedgeprops={"edgecolor": BG_COLOR, "linewidth": 2},
        textprops={"color": TEXT_COLOR, "fontsize": 10},
    )
    ax1.set_title("English vs. Non-English Share", fontsize=12.5, fontweight="bold")

    ax2.barh(non_en["lang_name"], non_en["movie_count"], color=ACCENT_TEAL, alpha=0.9)
    for idx, val in enumerate(non_en["movie_count"]):
        ax2.text(val + 1.5, idx, f"{val:,}", va="center", fontsize=8.5, color=TEXT_COLOR)
    ax2.set_title("Top Non-English Original Languages", fontsize=12.5, fontweight="bold")
    ax2.set_xlabel("Number of Movies")
    ax2.set_xlim(0, non_en["movie_count"].max() * 1.18)
    ax2.grid(axis="x", linestyle="--", alpha=0.35)

    fig.suptitle("Original Language Distribution in TMDB 5000", fontsize=14, fontweight="bold", y=1.02)
    add_footer(fig)
    save_chart(fig, "08_language_distribution.png")


def plot_top_actors(conn: sqlite3.Connection) -> None:
    df = pd.read_sql_query(
        """
        SELECT c.actor_name, COUNT(DISTINCT c.movie_id) AS movie_count
        FROM Cast c
        GROUP BY c.person_id, c.actor_name
        ORDER BY movie_count DESC
        LIMIT 15
        """,
        conn,
    ).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10.5, 6))
    bars = ax.barh(df["actor_name"], df["movie_count"], color=ACCENT_PURPLE, alpha=0.9)
    for bar, val in zip(bars, df["movie_count"]):
        ax.text(val + 0.6, bar.get_y() + bar.get_height() / 2, f"{val}", va="center", fontsize=9, color=TEXT_COLOR)
    ax.set_title("Top 15 Most Frequently Appearing Actors (All Cast Credits)", fontsize=13.5, fontweight="bold", pad=12)
    ax.set_xlabel("Number of Movies")
    ax.set_xlim(0, df["movie_count"].max() * 1.14)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    add_footer(fig)
    save_chart(fig, "09_top_actors.png")


def plot_top_directors(conn: sqlite3.Connection) -> None:
    df = pd.read_sql_query(
        """
        SELECT
            cr.crew_name AS director_name,
            COUNT(DISTINCT cr.movie_id) AS movie_count,
            SUM(m.revenue) / 1e9 AS total_revenue_busd
        FROM Crew cr
        JOIN Movies m ON cr.movie_id = m.movie_id
        WHERE cr.job = 'Director'
        GROUP BY cr.person_id, cr.crew_name
        ORDER BY total_revenue_busd DESC
        LIMIT 15
        """,
        conn,
    ).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10.8, 6.2))
    bars = ax.barh(df["director_name"], df["total_revenue_busd"], color=ACCENT_GOLD, alpha=0.92)
    for bar, val, cnt in zip(bars, df["total_revenue_busd"], df["movie_count"]):
        ax.text(val + 0.12, bar.get_y() + bar.get_height() / 2, f"${val:.2f}B ({cnt} films)", va="center", fontsize=8.5, color=TEXT_COLOR)
    ax.set_title("Top 15 Directors by Total Known Box Office Revenue", fontsize=13.5, fontweight="bold", pad=12)
    ax.set_xlabel("Total Worldwide Revenue ($ Billions)")
    ax.set_xlim(0, df["total_revenue_busd"].max() * 1.25)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    add_footer(fig)
    save_chart(fig, "10_top_directors.png")


def plot_top_keywords(conn: sqlite3.Connection) -> None:
    df = pd.read_sql_query(
        """
        SELECT keyword_name, COUNT(DISTINCT movie_id) AS movie_count
        FROM Movie_Keywords
        GROUP BY keyword_id, keyword_name
        ORDER BY movie_count DESC
        LIMIT 20
        """,
        conn,
    ).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10.5, 6.8))
    bars = ax.barh(df["keyword_name"], df["movie_count"], color=ACCENT_TEAL, alpha=0.9)
    for bar, val in zip(bars, df["movie_count"]):
        ax.text(val + 3, bar.get_y() + bar.get_height() / 2, f"{val}", va="center", fontsize=8.5, color=TEXT_COLOR)
    ax.set_title("Top 20 Most Frequent TMDB Movie Keywords", fontsize=13.5, fontweight="bold", pad=12)
    ax.set_xlabel("Number of Movies Tagged")
    ax.set_xlim(0, df["movie_count"].max() * 1.15)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    add_footer(fig)
    save_chart(fig, "11_top_keywords.png")


def main() -> None:
    print("=== Reel Insights: Generating EDA Visualizations ===")
    if not config.DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at {config.DB_PATH}. Run scripts/02_build_database.py first."
        )
    config.VISUALIZATIONS_DIR.mkdir(parents=True, exist_ok=True)
    configure_style()

    with sqlite3.connect(config.DB_PATH) as conn:
        plot_movies_per_year(conn)
        plot_genre_distribution(conn)
        plot_genre_performance(conn)
        plot_ratings_and_popularity(conn)
        plot_runtime_analysis(conn)
        plot_budget_vs_revenue(conn)
        plot_top_grossing(conn)
        plot_language_distribution(conn)
        plot_top_actors(conn)
        plot_top_directors(conn)
        plot_top_keywords(conn)

    print("All 11 charts saved in visualizations/!")


if __name__ == "__main__":
    main()
