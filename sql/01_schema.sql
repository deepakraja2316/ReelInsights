-- Reel Insights: SQLite Relational Schema
-- Authentic TMDB 5000 Movie Dataset normalized into 6 relational tables.

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Movie_Keywords;
DROP TABLE IF EXISTS Crew;
DROP TABLE IF EXISTS Cast;
DROP TABLE IF EXISTS Movie_Genres;
DROP TABLE IF EXISTS Genres;
DROP TABLE IF EXISTS Movies;

-- 1. Core Movies table
CREATE TABLE Movies (
    movie_id              INTEGER PRIMARY KEY,
    title                 TEXT    NOT NULL,
    original_title        TEXT,
    original_language     TEXT,
    release_date          TEXT,
    release_year          INTEGER,
    runtime               REAL    CHECK (runtime IS NULL OR runtime > 0),
    budget                REAL    CHECK (budget IS NULL OR budget > 0),
    revenue               REAL    CHECK (revenue IS NULL OR revenue > 0),
    profit                REAL,
    roi_pct               REAL,
    popularity            REAL    CHECK (popularity IS NULL OR popularity >= 0),
    vote_average          REAL    CHECK (vote_average IS NULL OR (vote_average >= 0 AND vote_average <= 10)),
    vote_count            INTEGER DEFAULT 0 CHECK (vote_count >= 0),
    status                TEXT,
    tagline               TEXT,
    overview              TEXT,
    homepage              TEXT,
    production_companies  TEXT,
    production_countries  TEXT
);

-- 2. Genres lookup table
CREATE TABLE Genres (
    genre_id    INTEGER PRIMARY KEY,
    genre_name  TEXT NOT NULL UNIQUE
);

-- 3. Many-to-many bridge between Movies and Genres
CREATE TABLE Movie_Genres (
    movie_id  INTEGER NOT NULL,
    genre_id  INTEGER NOT NULL,
    PRIMARY KEY (movie_id, genre_id),
    FOREIGN KEY (movie_id) REFERENCES Movies(movie_id) ON DELETE CASCADE,
    FOREIGN KEY (genre_id) REFERENCES Genres(genre_id) ON DELETE CASCADE
);

-- 4. Cast credits table
CREATE TABLE Cast (
    cast_record_id  INTEGER PRIMARY KEY,
    movie_id        INTEGER NOT NULL,
    person_id       INTEGER NOT NULL,
    actor_name      TEXT    NOT NULL,
    character_name  TEXT,
    cast_order      INTEGER,
    gender          INTEGER DEFAULT 0,
    credit_id       TEXT,
    FOREIGN KEY (movie_id) REFERENCES Movies(movie_id) ON DELETE CASCADE
);

-- 5. Crew credits table
CREATE TABLE Crew (
    crew_record_id  INTEGER PRIMARY KEY,
    movie_id        INTEGER NOT NULL,
    person_id       INTEGER NOT NULL,
    crew_name       TEXT    NOT NULL,
    department      TEXT,
    job             TEXT,
    gender          INTEGER DEFAULT 0,
    credit_id       TEXT,
    FOREIGN KEY (movie_id) REFERENCES Movies(movie_id) ON DELETE CASCADE
);

-- 6. Movie keywords table
CREATE TABLE Movie_Keywords (
    movie_id      INTEGER NOT NULL,
    keyword_id    INTEGER NOT NULL,
    keyword_name  TEXT    NOT NULL,
    PRIMARY KEY (movie_id, keyword_id),
    FOREIGN KEY (movie_id) REFERENCES Movies(movie_id) ON DELETE CASCADE
);

-- Helpful indexes for fast dashboard filtering and analytical queries
CREATE INDEX idx_movies_year     ON Movies(release_year);
CREATE INDEX idx_movies_language ON Movies(original_language);
CREATE INDEX idx_movies_revenue  ON Movies(revenue DESC);
CREATE INDEX idx_movies_rating   ON Movies(vote_average DESC);
CREATE INDEX idx_mg_genre        ON Movie_Genres(genre_id);
CREATE INDEX idx_cast_movie      ON Cast(movie_id);
CREATE INDEX idx_cast_person     ON Cast(person_id, actor_name);
CREATE INDEX idx_crew_movie      ON Crew(movie_id);
CREATE INDEX idx_crew_person_job ON Crew(person_id, job);
CREATE INDEX idx_crew_job        ON Crew(job);
CREATE INDEX idx_kw_name         ON Movie_Keywords(keyword_name);
