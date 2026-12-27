PRAGMA foreign_keys = ON;
CREATE TABLE titles (
 show_id TEXT PRIMARY KEY, type TEXT NOT NULL CHECK(type IN ('Movie','TV Show')),
 title TEXT NOT NULL, director TEXT, "cast" TEXT, country TEXT, date_added TEXT,
 release_year INTEGER, rating TEXT, duration TEXT, listed_in TEXT, description TEXT,
 addition_year INTEGER, addition_month INTEGER, addition_quarter INTEGER,
 movie_minutes INTEGER, tv_seasons INTEGER, release_to_addition_years INTEGER
);
CREATE TABLE countries (country TEXT PRIMARY KEY);
CREATE TABLE genres (genre TEXT PRIMARY KEY);
CREATE TABLE title_countries (
 show_id TEXT REFERENCES titles(show_id), country TEXT REFERENCES countries(country),
 PRIMARY KEY(show_id,country)
);
CREATE TABLE title_genres (
 show_id TEXT REFERENCES titles(show_id), genre TEXT REFERENCES genres(genre),
 PRIMARY KEY(show_id,genre)
);
CREATE TABLE title_directors (show_id TEXT REFERENCES titles(show_id), director TEXT, PRIMARY KEY(show_id,director));
CREATE TABLE title_cast (show_id TEXT REFERENCES titles(show_id), performer TEXT, PRIMARY KEY(show_id,performer));
CREATE INDEX idx_year ON titles(addition_year);
CREATE INDEX idx_rating ON titles(rating);
CREATE INDEX idx_country ON title_countries(country);
CREATE INDEX idx_genre ON title_genres(genre);
