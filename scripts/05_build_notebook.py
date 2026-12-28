"""Programmatically build and execute notebooks/reel_insights_eda.ipynb."""

from __future__ import annotations

import sys
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import config


def build_notebook() -> nbformat.NotebookNode:
    cells = [
        new_markdown_cell(
            """# Reel Insights — Global Movie Industry EDA (TMDB 5000)

This notebook walks through the complete Exploratory Data Analysis (EDA) of the **TMDB 5000 Movie Dataset** using the six cleaned relational CSV files and the SQLite database (`data/reel_insights.db`).

### Contents
1. Setup & Data Loading
2. Data Quality & Missing Value Verification
3. Movie Release Trends Over Time
4. Ratings, Popularity & Runtime Analysis
5. Genre Distribution & Performance
6. Budget, Revenue & Profitability Relationships
7. Original Language Distribution
8. Cast (Actors) & Crew (Directors) Insights
9. Keyword & SQL Database Highlights
10. Key Limitations & Verified Takeaways
"""
        ),
        new_code_cell(
            """import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (10, 5)

# Locate project root whether launched from notebooks/ or ReelInsights/
ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
CLEAN_DIR = ROOT / "data" / "cleaned"
DB_PATH = ROOT / "data" / "reel_insights.db"

movies = pd.read_csv(CLEAN_DIR / "movies.csv")
genres = pd.read_csv(CLEAN_DIR / "genres.csv")
movie_genres = pd.read_csv(CLEAN_DIR / "movie_genres.csv")
cast = pd.read_csv(CLEAN_DIR / "cast.csv")
crew = pd.read_csv(CLEAN_DIR / "crew.csv")
keywords = pd.read_csv(CLEAN_DIR / "movie_keywords.csv")

for name, df in [
    ("movies", movies),
    ("genres", genres),
    ("movie_genres", movie_genres),
    ("cast", cast),
    ("crew", crew),
    ("movie_keywords", keywords),
]:
    print(f"{name:<16}: {df.shape[0]:>7,} rows x {df.shape[1]:<2} cols")
"""
        ),
        new_markdown_cell("## 1. Data Quality, Duplicates & Missing Value Overview"),
        new_code_cell(
            """print("Duplicate movie_ids:", movies["movie_id"].duplicated().sum())
print("Release year range :", int(movies["release_year"].min()), "-", int(movies["release_year"].max()))
print("\\nMissing value percentage (Movies table):")
missing = (movies.isna().mean() * 100).sort_values(ascending=False)
display(missing[missing > 0].round(2).to_frame("missing_pct"))

print("\\nSummary statistics (numeric columns):")
display(movies[["runtime", "budget", "revenue", "profit", "roi_pct", "popularity", "vote_average", "vote_count"]].describe().round(2))
"""
        ),
        new_markdown_cell("## 2. Movie Releases by Year (1960–2016)"),
        new_code_cell(
            """yearly = (
    movies[movies["release_year"].between(1960, 2016)]
    .groupby("release_year")
    .agg(movie_count=("movie_id", "count"), avg_revenue_m=("revenue", lambda s: s.mean() / 1e6))
    .reset_index()
)

fig, ax1 = plt.subplots(figsize=(11, 4.8))
ax1.bar(yearly["release_year"], yearly["movie_count"], alpha=0.75, label="Movies Released")
ax1.set_xlabel("Release Year")
ax1.set_ylabel("Number of Movies")
ax1.set_title("Movie Releases & Average Known Revenue by Year (1960–2016)")

ax2 = ax1.twinx()
ax2.plot(yearly["release_year"], yearly["avg_revenue_m"], color="darkorange", linewidth=2, label="Avg Revenue ($M)")
ax2.set_ylabel("Avg Known Revenue ($ Millions)")
plt.tight_layout()
plt.show()

print("Peak release year:")
display(yearly.sort_values("movie_count", ascending=False).head(5))
"""
        ),
        new_markdown_cell("## 3. Ratings, Popularity & Runtime"),
        new_code_cell(
            """fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
sns.histplot(movies.loc[movies["vote_count"] > 0, "vote_average"], bins=25, kde=True, ax=axes[0], color="steelblue")
axes[0].set_title("Vote Average (vote_count > 0)")

sns.histplot(movies["popularity"].clip(upper=movies["popularity"].quantile(0.99)), bins=25, kde=True, ax=axes[1], color="mediumpurple")
axes[1].set_title("Popularity (capped at 99th pct)")

sns.histplot(movies["runtime"].dropna(), bins=30, kde=True, ax=axes[2], color="teal")
axes[2].set_title("Runtime Distribution (minutes)")

plt.tight_layout()
plt.show()

print("Top 10 Highest-Rated Movies (vote_count >= 500):")
display(
    movies[movies["vote_count"] >= 500]
    .sort_values(["vote_average", "vote_count"], ascending=False)[["title", "release_year", "vote_average", "vote_count"]]
    .head(10)
)
"""
        ),
        new_markdown_cell("## 4. Genre Distribution & Box Office Performance"),
        new_code_cell(
            """mg_full = movie_genres.merge(genres, on="genre_id").merge(movies, on="movie_id")
genre_summary = (
    mg_full.groupby("genre_name")
    .agg(
        movie_count=("movie_id", "count"),
        avg_rating=("vote_average", "mean"),
        avg_budget_m=("budget", lambda s: s.mean() / 1e6),
        avg_revenue_m=("revenue", lambda s: s.mean() / 1e6),
        total_revenue_b=("revenue", lambda s: s.sum() / 1e9),
    )
    .sort_values("movie_count", ascending=False)
    .round(2)
)
display(genre_summary)

fig, ax = plt.subplots(figsize=(10, 5.5))
genre_summary.sort_values("movie_count")["movie_count"].plot(kind="barh", ax=ax, color="teal")
ax.set_title("Movie Count by Genre (Multi-Genre Movies Counted per Genre)")
ax.set_xlabel("Movie-Genre Assignments")
plt.tight_layout()
plt.show()
"""
        ),
        new_markdown_cell("## 5. Budget, Revenue & Profitability Analysis"),
        new_code_cell(
            """fin = movies.dropna(subset=["budget", "revenue"]).copy()
fin = fin[(fin["budget"] >= 100_000) & (fin["revenue"] >= 100_000)]
corr = fin["budget"].corr(fin["revenue"])
print(f"Movies with both budget & revenue >= $100k: {len(fin):,}")
print(f"Pearson correlation (budget vs revenue): {corr:.3f}")
print(f"Share of these movies that broke even (profit > 0): {(fin['profit'] > 0).mean() * 100:.1f}%")

fig, ax = plt.subplots(figsize=(9, 5.5))
ax.scatter(fin["budget"] / 1e6, fin["revenue"] / 1e6, alpha=0.45, s=20)
lim = np.linspace(0, 400, 100)
ax.plot(lim, lim, "r--", label="Break-even line")
ax.set_title(f"Budget vs Revenue (r = {corr:.2f})")
ax.set_xlabel("Budget ($ Millions)")
ax.set_ylabel("Revenue ($ Millions)")
ax.legend()
plt.tight_layout()
plt.show()

print("Top 10 Highest-Grossing Movies:")
display(movies.sort_values("revenue", ascending=False)[["title", "release_year", "budget", "revenue", "profit"]].head(10))
"""
        ),
        new_markdown_cell("## 6. Original Language Distribution"),
        new_code_cell(
            """lang_counts = movies["original_language"].value_counts().head(12)
display((lang_counts.to_frame("movie_count")
         .assign(pct=lambda d: (d["movie_count"] / len(movies) * 100).round(2))))
"""
        ),
        new_markdown_cell("## 7. Cast, Directors & Keywords via SQLite Queries"),
        new_code_cell(
            """with sqlite3.connect(DB_PATH) as conn:
    print("Top 10 Most Frequent Actors:")
    display(pd.read_sql_query('''
        SELECT c.actor_name, COUNT(DISTINCT c.movie_id) AS movie_count, ROUND(AVG(m.vote_average), 2) AS avg_rating
        FROM Cast c JOIN Movies m ON c.movie_id = m.movie_id
        GROUP BY c.person_id, c.actor_name
        ORDER BY movie_count DESC
        LIMIT 10
    ''', conn))

    print("\\nTop 10 Directors by Total Known Box Office Revenue ($B):")
    display(pd.read_sql_query('''
        SELECT cr.crew_name AS director, COUNT(DISTINCT cr.movie_id) AS movies,
               ROUND(SUM(m.revenue) / 1e9, 2) AS total_revenue_busd,
               ROUND(AVG(m.vote_average), 2) AS avg_rating
        FROM Crew cr JOIN Movies m ON cr.movie_id = m.movie_id
        WHERE cr.job = 'Director'
        GROUP BY cr.person_id, cr.crew_name
        ORDER BY total_revenue_busd DESC
        LIMIT 10
    ''', conn))

    print("\\nTop 15 Movie Keywords:")
    display(pd.read_sql_query('''
        SELECT keyword_name, COUNT(DISTINCT movie_id) AS movie_count
        FROM Movie_Keywords
        GROUP BY keyword_id, keyword_name
        ORDER BY movie_count DESC
        LIMIT 15
    ''', conn))
"""
        ),
        new_markdown_cell(
            """## 8. Dataset Limitations & Notes

- **Historical coverage:** The Kaggle TMDB 5000 release covers films up through early **2017** (primarily 1916–2017). It does not represent streaming-era or post-2017 theatrical releases.
- **Unreported financials:** Zero values in `budget`, `revenue`, and `runtime` were treated as missing (`NULL`/`NaN`) rather than genuine zeros so averages and correlations are not artificially pulled downward.
- **Language skew:** English-language films represent the majority of this dataset, so global comparisons should be interpreted with that sample bias in mind.
- **Nominal dollars:** Budget and revenue are reported in nominal historical USD, not adjusted for inflation.
- **Multi-genre counting:** Because a single movie often belongs to multiple genres, summing genre-level revenues or counts exceeds the unique movie totals.
"""
        ),
    ]
    nb = new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.12"},
        },
    )
    return nb


def main() -> None:
    print("=== Reel Insights: Building EDA Jupyter Notebook ===")
    config.NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)
    nb = build_notebook()
    with open(config.EDA_NOTEBOOK_FILE, "w", encoding="utf-8") as f:
        nbformat.write(nb, f)
    print(f"  [OK] Created {config.EDA_NOTEBOOK_FILE}")


if __name__ == "__main__":
    main()
