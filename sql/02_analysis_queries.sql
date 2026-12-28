-- Reel Insights: 25 Analytical SQL Queries (SQLite 3.45+)
-- Each query is preceded by a `-- QUERY NN: <Title>` marker so scripts/03_run_sql_queries.py
-- can execute and verify every query individually.

-- QUERY 01: Dataset Overview KPIs
SELECT
    COUNT(*) AS total_movies,
    MIN(release_year) AS earliest_year,
    MAX(release_year) AS latest_year,
    ROUND(AVG(vote_average), 2) AS avg_rating,
    ROUND(AVG(runtime), 1) AS avg_runtime_min,
    SUM(CASE WHEN budget IS NOT NULL THEN 1 ELSE 0 END) AS movies_with_budget,
    SUM(CASE WHEN revenue IS NOT NULL THEN 1 ELSE 0 END) AS movies_with_revenue,
    SUM(CASE WHEN profit IS NOT NULL THEN 1 ELSE 0 END) AS movies_with_both_financials
FROM Movies;

-- QUERY 02: Top 15 Highest-Rated Movies (Minimum 500 Votes)
SELECT
    title,
    release_year,
    vote_average,
    vote_count,
    ROUND(popularity, 2) AS popularity,
    original_language
FROM Movies
WHERE vote_count >= 500
ORDER BY vote_average DESC, vote_count DESC
LIMIT 15;

-- QUERY 03: Top 15 Most Popular Movies
SELECT
    title,
    release_year,
    ROUND(popularity, 2) AS popularity,
    vote_average,
    vote_count,
    ROUND(revenue / 1e6, 2) AS revenue_musd
FROM Movies
ORDER BY popularity DESC
LIMIT 15;

-- QUERY 04: Top 15 Highest-Grossing Movies
SELECT
    title,
    release_year,
    ROUND(budget / 1e6, 2) AS budget_musd,
    ROUND(revenue / 1e6, 2) AS revenue_musd,
    ROUND(profit / 1e6, 2) AS profit_musd,
    ROUND(roi_pct, 1) AS roi_pct
FROM Movies
WHERE revenue IS NOT NULL
ORDER BY revenue DESC
LIMIT 15;

-- QUERY 05: Top 15 Most Profitable Movies (Net Profit)
SELECT
    title,
    release_year,
    ROUND(budget / 1e6, 2) AS budget_musd,
    ROUND(revenue / 1e6, 2) AS revenue_musd,
    ROUND(profit / 1e6, 2) AS profit_musd,
    ROUND(roi_pct, 1) AS roi_pct
FROM Movies
WHERE profit IS NOT NULL
ORDER BY profit DESC
LIMIT 15;

-- QUERY 06: Top 15 Highest ROI Movies (Budget >= $5M)
SELECT
    title,
    release_year,
    ROUND(budget / 1e6, 2) AS budget_musd,
    ROUND(revenue / 1e6, 2) AS revenue_musd,
    ROUND(roi_pct, 1) AS roi_pct
FROM Movies
WHERE budget >= 5000000 AND revenue IS NOT NULL
ORDER BY roi_pct DESC
LIMIT 15;

-- QUERY 07: Biggest Box Office Losses (Negative Profit)
SELECT
    title,
    release_year,
    ROUND(budget / 1e6, 2) AS budget_musd,
    ROUND(revenue / 1e6, 2) AS revenue_musd,
    ROUND(profit / 1e6, 2) AS loss_musd
FROM Movies
WHERE profit IS NOT NULL
ORDER BY profit ASC
LIMIT 15;

-- QUERY 08: Movie Releases and Revenue by Year (2000 Onwards)
SELECT
    release_year,
    COUNT(*) AS movie_count,
    ROUND(AVG(vote_average), 2) AS avg_rating,
    ROUND(AVG(runtime), 1) AS avg_runtime_min,
    ROUND(AVG(revenue) / 1e6, 2) AS avg_revenue_musd,
    ROUND(SUM(revenue) / 1e6, 2) AS total_revenue_musd
FROM Movies
WHERE release_year >= 2000
GROUP BY release_year
ORDER BY release_year DESC;

-- QUERY 09: Genre Distribution and Average Performance (Multi-Table JOIN)
SELECT
    g.genre_name,
    COUNT(mg.movie_id) AS movie_count,
    ROUND(AVG(m.vote_average), 2) AS avg_rating,
    ROUND(AVG(m.popularity), 2) AS avg_popularity,
    ROUND(AVG(m.runtime), 1) AS avg_runtime_min,
    ROUND(AVG(m.budget) / 1e6, 2) AS avg_budget_musd,
    ROUND(AVG(m.revenue) / 1e6, 2) AS avg_revenue_musd,
    ROUND(SUM(m.revenue) / 1e9, 2) AS total_revenue_busd
FROM Genres g
JOIN Movie_Genres mg ON g.genre_id = mg.genre_id
JOIN Movies m ON mg.movie_id = m.movie_id
GROUP BY g.genre_id, g.genre_name
ORDER BY movie_count DESC;

-- QUERY 10: Highest-Rated Genres (Minimum 50 Movies, Vote Count >= 100)
SELECT
    g.genre_name,
    COUNT(DISTINCT m.movie_id) AS qualified_movies,
    ROUND(AVG(m.vote_average), 2) AS avg_rating,
    ROUND(AVG(CASE WHEN m.budget >= 1000000 THEN m.roi_pct END), 1) AS avg_roi_pct_1m_plus
FROM Genres g
JOIN Movie_Genres mg ON g.genre_id = mg.genre_id
JOIN Movies m ON mg.movie_id = m.movie_id
WHERE m.vote_count >= 100
GROUP BY g.genre_id, g.genre_name
HAVING COUNT(DISTINCT m.movie_id) >= 50
ORDER BY avg_rating DESC;

-- QUERY 11: Top 20 Most Frequent Actors (All Credits)
SELECT
    c.actor_name,
    COUNT(DISTINCT c.movie_id) AS movie_count,
    ROUND(AVG(m.vote_average), 2) AS avg_rating,
    ROUND(SUM(m.revenue) / 1e9, 2) AS total_box_office_busd
FROM Cast c
JOIN Movies m ON c.movie_id = m.movie_id
GROUP BY c.person_id, c.actor_name
ORDER BY movie_count DESC, total_box_office_busd DESC
LIMIT 20;

-- QUERY 12: Top 15 Lead Actors (cast_order = 0, Minimum 5 Movies)
SELECT
    c.actor_name,
    COUNT(DISTINCT c.movie_id) AS lead_roles,
    ROUND(AVG(m.vote_average), 2) AS avg_rating,
    ROUND(AVG(m.revenue) / 1e6, 2) AS avg_revenue_musd,
    ROUND(SUM(m.revenue) / 1e9, 2) AS total_lead_revenue_busd
FROM Cast c
JOIN Movies m ON c.movie_id = m.movie_id
WHERE c.cast_order = 0
GROUP BY c.person_id, c.actor_name
HAVING COUNT(DISTINCT c.movie_id) >= 5
ORDER BY total_lead_revenue_busd DESC
LIMIT 15;

-- QUERY 13: Top 20 Directors by Total Box Office Revenue
SELECT
    cr.crew_name AS director_name,
    COUNT(DISTINCT cr.movie_id) AS movie_count,
    ROUND(AVG(m.vote_average), 2) AS avg_rating,
    ROUND(AVG(m.revenue) / 1e6, 2) AS avg_revenue_musd,
    ROUND(SUM(m.revenue) / 1e9, 2) AS total_revenue_busd
FROM Crew cr
JOIN Movies m ON cr.movie_id = m.movie_id
WHERE cr.job = 'Director'
GROUP BY cr.person_id, cr.crew_name
ORDER BY total_revenue_busd DESC
LIMIT 20;

-- QUERY 14: Top 15 Directors by Average Rating (Minimum 5 Directed Movies)
SELECT
    cr.crew_name AS director_name,
    COUNT(DISTINCT cr.movie_id) AS movie_count,
    ROUND(AVG(m.vote_average), 2) AS avg_rating,
    ROUND(AVG(m.popularity), 2) AS avg_popularity,
    ROUND(SUM(m.revenue) / 1e9, 2) AS total_revenue_busd
FROM Crew cr
JOIN Movies m ON cr.movie_id = m.movie_id
WHERE cr.job = 'Director' AND m.vote_count >= 100
GROUP BY cr.person_id, cr.crew_name
HAVING COUNT(DISTINCT cr.movie_id) >= 5
ORDER BY avg_rating DESC, movie_count DESC
LIMIT 15;

-- QUERY 15: Crew Department Distribution
SELECT
    department,
    COUNT(*) AS total_credits,
    COUNT(DISTINCT person_id) AS unique_crew_members,
    COUNT(DISTINCT movie_id) AS movies_covered
FROM Crew
GROUP BY department
ORDER BY total_credits DESC;

-- QUERY 16: Original Language Distribution (Top 15)
SELECT
    original_language,
    COUNT(*) AS movie_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Movies), 2) AS pct_of_total,
    ROUND(AVG(vote_average), 2) AS avg_rating,
    ROUND(SUM(revenue) / 1e9, 2) AS total_revenue_busd
FROM Movies
GROUP BY original_language
ORDER BY movie_count DESC
LIMIT 15;

-- QUERY 17: Runtime Bucket Analysis
SELECT
    CASE
        WHEN runtime < 90 THEN 'Short (< 90 min)'
        WHEN runtime BETWEEN 90 AND 119 THEN 'Standard (90-119 min)'
        WHEN runtime BETWEEN 120 AND 149 THEN 'Feature (120-149 min)'
        ELSE 'Epic (150+ min)'
    END AS runtime_category,
    COUNT(*) AS movie_count,
    ROUND(AVG(vote_average), 2) AS avg_rating,
    ROUND(AVG(popularity), 2) AS avg_popularity,
    ROUND(AVG(revenue) / 1e6, 2) AS avg_revenue_musd
FROM Movies
WHERE runtime IS NOT NULL
GROUP BY runtime_category
ORDER BY avg_revenue_musd DESC;

-- QUERY 18: Top 20 Most Common Movie Keywords
SELECT
    mk.keyword_name,
    COUNT(DISTINCT mk.movie_id) AS movie_count,
    ROUND(AVG(m.vote_average), 2) AS avg_rating,
    ROUND(AVG(m.revenue) / 1e6, 2) AS avg_revenue_musd
FROM Movie_Keywords mk
JOIN Movies m ON mk.movie_id = m.movie_id
GROUP BY mk.keyword_id, mk.keyword_name
ORDER BY movie_count DESC
LIMIT 20;

-- QUERY 19: Movies Above Average Budget AND Above Average Revenue (Subqueries)
SELECT
    title,
    release_year,
    ROUND(budget / 1e6, 2) AS budget_musd,
    ROUND(revenue / 1e6, 2) AS revenue_musd,
    vote_average
FROM Movies
WHERE budget > (SELECT AVG(budget) FROM Movies WHERE budget IS NOT NULL)
  AND revenue > (SELECT AVG(revenue) FROM Movies WHERE revenue IS NOT NULL)
ORDER BY revenue DESC
LIMIT 15;

-- QUERY 20: Decade-by-Decade Industry Evolution (CTE)
WITH DecadeStats AS (
    SELECT
        (release_year / 10) * 10 AS decade,
        movie_id,
        budget,
        revenue,
        profit,
        runtime,
        vote_average
    FROM Movies
    WHERE release_year IS NOT NULL AND release_year >= 1950
)
SELECT
    decade || 's' AS decade_label,
    COUNT(*) AS movie_count,
    ROUND(AVG(runtime), 1) AS avg_runtime_min,
    ROUND(AVG(vote_average), 2) AS avg_rating,
    ROUND(AVG(budget) / 1e6, 2) AS avg_budget_musd,
    ROUND(AVG(revenue) / 1e6, 2) AS avg_revenue_musd,
    ROUND(SUM(revenue) / 1e9, 2) AS total_revenue_busd
FROM DecadeStats
GROUP BY decade
ORDER BY decade ASC;

-- QUERY 21: Top-Grossing Movie per Genre (CTE + ROW_NUMBER Window Function)
WITH RankedByGenre AS (
    SELECT
        g.genre_name,
        m.title,
        m.release_year,
        m.revenue,
        ROW_NUMBER() OVER (
            PARTITION BY g.genre_id
            ORDER BY m.revenue DESC
        ) AS rn
    FROM Genres g
    JOIN Movie_Genres mg ON g.genre_id = mg.genre_id
    JOIN Movies m ON mg.movie_id = m.movie_id
    WHERE m.revenue IS NOT NULL
)
SELECT
    genre_name,
    title AS top_grossing_movie,
    release_year,
    ROUND(revenue / 1e6, 2) AS revenue_musd
FROM RankedByGenre
WHERE rn = 1
ORDER BY revenue DESC;

-- QUERY 22: Top-Rated Movie per Decade (Minimum 250 Votes, RANK Window Function)
WITH DecadeRanked AS (
    SELECT
        (release_year / 10) * 10 AS decade,
        title,
        release_year,
        vote_average,
        vote_count,
        RANK() OVER (
            PARTITION BY (release_year / 10) * 10
            ORDER BY vote_average DESC, vote_count DESC
        ) AS rank_in_decade
    FROM Movies
    WHERE release_year >= 1960 AND vote_count >= 250
)
SELECT
    decade || 's' AS decade_label,
    title,
    release_year,
    vote_average,
    vote_count
FROM DecadeRanked
WHERE rank_in_decade = 1
ORDER BY decade ASC;

-- QUERY 23: Year-over-Year Box Office Revenue Growth (CTE + LAG Window Function)
WITH YearlyRevenue AS (
    SELECT
        release_year,
        COUNT(*) AS movie_count,
        SUM(revenue) AS total_revenue
    FROM Movies
    WHERE release_year BETWEEN 2000 AND 2016 AND revenue IS NOT NULL
    GROUP BY release_year
)
SELECT
    release_year,
    movie_count,
    ROUND(total_revenue / 1e9, 2) AS total_revenue_busd,
    ROUND(LAG(total_revenue) OVER (ORDER BY release_year) / 1e9, 2) AS prev_year_busd,
    ROUND(
        (total_revenue - LAG(total_revenue) OVER (ORDER BY release_year)) * 100.0
        / NULLIF(LAG(total_revenue) OVER (ORDER BY release_year), 0),
        1
    ) AS yoy_growth_pct
FROM YearlyRevenue
ORDER BY release_year ASC;

-- QUERY 24: Most Frequent Director-Actor Collaborations (Self-Table JOIN via Movies)
SELECT
    cr.crew_name AS director_name,
    ca.actor_name,
    COUNT(DISTINCT cr.movie_id) AS collaborations,
    ROUND(AVG(m.vote_average), 2) AS avg_rating,
    ROUND(SUM(m.revenue) / 1e6, 1) AS total_revenue_musd
FROM Crew cr
JOIN Cast ca ON cr.movie_id = ca.movie_id AND ca.cast_order < 5
JOIN Movies m ON cr.movie_id = m.movie_id
WHERE cr.job = 'Director'
GROUP BY cr.person_id, cr.crew_name, ca.person_id, ca.actor_name
HAVING COUNT(DISTINCT cr.movie_id) >= 4
ORDER BY collaborations DESC, total_revenue_musd DESC
LIMIT 15;

-- QUERY 25: Genre Profit Share and Running Cumulative Revenue (Window SUM)
WITH GenreProfit AS (
    SELECT
        g.genre_name,
        COUNT(DISTINCT m.movie_id) AS profitable_sample_size,
        SUM(m.profit) AS total_profit
    FROM Genres g
    JOIN Movie_Genres mg ON g.genre_id = mg.genre_id
    JOIN Movies m ON mg.movie_id = m.movie_id
    WHERE m.profit IS NOT NULL
    GROUP BY g.genre_id, g.genre_name
)
SELECT
    genre_name,
    profitable_sample_size,
    ROUND(total_profit / 1e9, 2) AS total_profit_busd,
    ROUND(
        total_profit * 100.0 / SUM(total_profit) OVER (),
        2
    ) AS share_of_genre_mentions_pct
FROM GenreProfit
ORDER BY total_profit DESC;
