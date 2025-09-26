PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS fact_titles (
    show_id TEXT PRIMARY KEY,
    type TEXT,
    title TEXT,
    director TEXT,
    date_id INTEGER,
    release_year INTEGER,
    release_date DATE, 
    duration_value INTEGER,
    duration_unit TEXT,
    description TEXT,
    rating_id INTEGER,
    cast_size INTEGER,
    FOREIGN KEY (rating_id) REFERENCES dim_rating(rating_id),
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id)
);

CREATE TABLE IF NOT EXISTS dim_country (
    country_id INTEGER PRIMARY KEY AUTOINCREMENT,
    country_name TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_genre (
    genre_id INTEGER PRIMARY KEY AUTOINCREMENT,
    genre_name TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_cast (
    cast_id INTEGER PRIMARY KEY AUTOINCREMENT,
    cast_name TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_rating (
    rating_id INTEGER PRIMARY KEY AUTOINCREMENT,
    rating_code TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_id INTEGER PRIMARY KEY,
    full_date DATE,
    year INTEGER,
    month INTEGER,
    quarter INTEGER
);

CREATE TABLE IF NOT EXISTS bridge_titles_country (
    show_id TEXT,
    country_id INTEGER,
    PRIMARY KEY (show_id, country_id),
    FOREIGN KEY (show_id) REFERENCES fact_titles(show_id) ON DELETE CASCADE,
    FOREIGN KEY (country_id) REFERENCES dim_country(country_id)
);

CREATE TABLE IF NOT EXISTS bridge_titles_genre (
    show_id TEXT,
    genre_id INTEGER,
    PRIMARY KEY (show_id, genre_id),
    FOREIGN KEY (show_id) REFERENCES fact_titles(show_id) ON DELETE CASCADE,
    FOREIGN KEY (genre_id) REFERENCES dim_genre(genre_id)
);

CREATE TABLE IF NOT EXISTS bridge_titles_cast (
    show_id TEXT,
    cast_id INTEGER,
    PRIMARY KEY (show_id, cast_id),
    FOREIGN KEY (show_id) REFERENCES fact_titles(show_id) ON DELETE CASCADE,
    FOREIGN KEY (cast_id) REFERENCES dim_cast(cast_id)
);