# Reel Insights — Global Movie Industry EDA (TMDB 5000)

An end-to-end exploratory data analysis (EDA) project analyzing **4,803 real films** from the **TMDB 5000 Movie Dataset** using **Python, Pandas, NumPy, SQLite, Matplotlib, Seaborn, Plotly, Jupyter Notebook, and Streamlit**.

---

## Project Overview

Reel Insights transforms raw nested TMDB CSV exports into a normalized **6-table relational database**, performs **25 verified SQL analytical queries**, generates **11 publication-quality charts**, provides a fully executed **Jupyter Notebook**, and serves an interactive **6-page cinematic dark-theme Streamlit dashboard**.

This is a **descriptive/exploratory analytics project** — no machine learning prediction models or synthetic/fabricated records are used.

---

## Project Structure

```text
ReelInsights/
├── data/
│   ├── raw/
│   │   ├── tmdb_5000_movies.csv      # Original untouched TMDB movies file (5.5 MB)
│   │   └── tmdb_5000_credits.csv     # Original untouched TMDB credits file (39 MB)
│   ├── cleaned/
│   │   ├── movies.csv                # 4,803 rows x 20 cols
│   │   ├── genres.csv                # 20 rows x 2 cols
│   │   ├── movie_genres.csv          # 12,160 rows x 2 cols
│   │   ├── cast.csv                  # 106,257 rows x 8 cols
│   │   ├── crew.csv                  # 129,581 rows x 8 cols
│   │   └── movie_keywords.csv        # 36,192 rows x 3 cols
│   └── reel_insights.db              # Relational SQLite database (35.7 MB)
├── notebooks/
│   └── reel_insights_eda.ipynb       # Executed end-to-end EDA notebook
├── sql/
│   ├── 01_schema.sql                 # DDL: 6 tables, PKs, FKs, CHECK constraints, indexes
│   ├── 02_analysis_queries.sql       # 25 analytical SQL queries (CTEs, window functions, JOINs)
│   └── query_results_summary.md      # Verified output preview of all 25 queries
├── scripts/
│   ├── config.py                     # Cross-platform paths & language mappings
│   ├── 01_extract_and_clean.py       # Raw inspection, JSON unpacking, cleaning & PK/FK validation
│   ├── 02_build_database.py          # SQLite DB creation, CSV load & integrity check
│   ├── 03_run_sql_queries.py         # Automated runner for all 25 SQL queries
│   ├── 04_generate_visualizations.py # Matplotlib/Seaborn dark-theme chart exporter
│   └── 05_build_notebook.py          # Programmatic builder for reel_insights_eda.ipynb
├── utils/
│   ├── db.py                         # Cached SQLite loaders & movie detail queries
│   ├── filters.py                    # Reusable sidebar filter controls
│   └── theme.py                      # Cinematic dark CSS, KPI cards & Plotly theme helpers
├── pages/
│   ├── 1_Movie_Analysis.py           # Searchable movie spotlight, trends, ratings & runtime
│   ├── 2_Genre_Analysis.py           # Genre distributions, decade heatmap & top films
│   ├── 3_Cast_Analysis.py            # Actor rankings, gender breakdown & filmography lookup
│   ├── 4_Crew_Analysis.py            # Directors, departments, collaborations & filmography
│   └── 5_Revenue_Analysis.py         # Budget vs revenue, profits, ROI, flops & CSV export
├── visualizations/                   # 11 exported high-DPI PNG charts
├── .streamlit/config.toml            # Dark theme configuration
├── app.py                            # Home Dashboard entry point
├── requirements.txt                  # Python dependencies
└── README.md                         # Project documentation
```

---

## Dataset Source & Methodology

- **Source:** [TMDB 5000 Movie Dataset (Kaggle)](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata) — authentic historical metadata originally gathered via The Movie Database (TMDB) API.
- **Files transformed:** `tmdb_5000_movies.csv` and `tmdb_5000_credits.csv` (kept untouched inside `data/raw/`).
- **Relational normalization:** JSON columns (`genres`, `keywords`, `cast`, `crew`) were parsed into 6 clean CSVs with validated primary and foreign keys (`0` orphans, `0` `PRAGMA foreign_key_check` violations).
- **Zero-value cleaning:** Unreported values coded as `0` were converted to missing (`NULL`/`NaN`):
  - `budget = 0`: **1,037** movies
  - `revenue = 0`: **1,427** movies
  - `runtime = 0`: **35** movies
- **Derived financial fields:** `profit` (`revenue - budget`) and `roi_pct` (`(revenue - budget) / budget * 100`) are computed only when **both** budget and revenue are known (`3,229` movies).
- **ROI outlier protection:** When summarizing average ROI % across genres or leaderboards, micro-budget placeholder rows (`budget < $1M`) are excluded so averages reflect realistic commercial productions.

---

## Key Verified Findings (from `sql/query_results_summary.md`)

- **Dataset coverage:** **4,803 movies** released between **1916 and 2017** (average rating **6.09/10**, average runtime **107.7 min**).
- **Language distribution:** English accounts for **93.8%** (`4,505` movies), followed by French (`70`), Spanish (`32`), German (`27`), Chinese (`27`), Hindi (`19`), and Japanese (`16`).
- **Highest-grossing movies (nominal USD):** *Avatar* (`$2,787.97M`), *Titanic* (`$1,845.03M`), *The Avengers* (`$1,519.56M`), *Jurassic World* (`$1,513.53M`), and *Furious 7* (`$1,506.25M`).
- **Highest-rated movies (≥500 votes):** *The Shawshank Redemption* (`8.5`), *The Godfather* (`8.4`), *Fight Club* (`8.3`), *Pulp Fiction* (`8.3`), *Schindler's List* (`8.3`), *Whiplash* (`8.3`), *Spirited Away* (`8.3`), and *The Godfather: Part II* (`8.3`).
- **Budget vs. Revenue:** Across `3,161` movies with both budget and revenue ≥ `$100K`, production budget shows a strong positive correlation with worldwide revenue (**Pearson r = 0.70**).
- **Genres:** **Drama** has the most films (`2,297`), followed by **Comedy** (`1,722`), **Thriller** (`1,274`), and **Action** (`1,154`). **Adventure** leads total known genre-tagged revenue (`$164.84B`) and average known revenue (`$244.21M`). *(Note: Multi-genre films are counted in each genre they belong to.)*
- **Runtime vs. rating/revenue:** Epic films (`150+ min`, `n = 179`) average **`7.03/10`** rating and **`$258.74M`** revenue vs. **`5.53/10`** and **`$74.81M`** for short films (`<90 min`, `n = 670`).
- **Most frequent actors (all credits):** Samuel L. Jackson (`67`), Robert De Niro (`57`), Bruce Willis (`51`), Matt Damon (`48`), and Morgan Freeman (`46`).
- **Top directors by total box office:** Steven Spielberg (`$9.15B`, `27` films), Peter Jackson (`$6.50B`, `9` films), James Cameron (`$5.88B`, `7` films), Michael Bay (`$5.83B`, `12` films), and Christopher Nolan (`$4.23B`, `8` films).
- **Top directors by average rating (≥5 films, ≥100 votes):** Christopher Nolan (`7.80`), Stanley Kubrick (`7.68`), Quentin Tarantino (`7.55`), David Lynch (`7.44`), and Wes Anderson (`7.41`).

---

## Dataset Limitations

1. **Historical snapshot:** Covers films through early **2017** (only `1` movie from 2017); it does not reflect post-2017 theatrical or streaming releases.
2. **Nominal USD:** Budget and revenue are **not adjusted for inflation**, so older classics appear smaller in raw dollar terms.
3. **Production budget only:** Profit equals `revenue - budget` and excludes marketing, distribution, and theater splits.
4. **English-heavy sample:** With `93.8%` English-language films, findings primarily reflect Hollywood/international English releases rather than equal global cinema coverage.
5. **Missing financials:** `21.6%` of movies lack budget and `29.7%` lack revenue data.

---

## How to Run the Project

### 1. Activate the Virtual Environment & Install Dependencies
```bash
cd ReelInsights
# On Linux/macOS:
source .venv/bin/activate
# On Windows (PowerShell):
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 2. Run the Full Data Pipeline (Optional — already pre-built!)
```bash
python scripts/01_extract_and_clean.py
python scripts/02_build_database.py
python scripts/03_run_sql_queries.py
python scripts/04_generate_visualizations.py
python scripts/05_build_notebook.py
```

### 3. Open the Jupyter Notebook
```bash
jupyter notebook notebooks/reel_insights_eda.ipynb
```

### 4. Launch the Multi-Page Streamlit Dashboard
```bash
streamlit run app.py
```
Then open the URL printed in your terminal (typically `http://localhost:8501`).

---

## SQLite Relational Schema

- **`Movies`** (`movie_id` PK)
- **`Genres`** (`genre_id` PK, `genre_name` UNIQUE)
- **`Movie_Genres`** (`movie_id` + `genre_id` composite PK, FKs → `Movies`, `Genres`)
- **`Cast`** (`cast_record_id` PK, FK → `Movies`)
- **`Crew`** (`crew_record_id` PK, FK → `Movies`)
- **`Movie_Keywords`** (`movie_id` + `keyword_id` composite PK, FK → `Movies`)

All 25 queries in `sql/02_analysis_queries.sql` cover `JOIN`s, `GROUP BY`, `HAVING`, subqueries, CTEs (`WITH`), and window functions (`ROW_NUMBER()`, `RANK()`, `LAG()`, `SUM() OVER ()`).

---

## Attribution

This project uses the TMDB 5000 Movie Dataset originally sourced from The Movie Database (TMDB). It is built solely for educational purposes and is not endorsed or certified by TMDB.
