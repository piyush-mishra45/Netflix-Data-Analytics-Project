-- Q01 | Catalogue size
SELECT COUNT(*) AS total_titles FROM titles;
-- Q02 | Type mix
SELECT type, COUNT(*) AS n, ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM titles),2) AS pct FROM titles GROUP BY type ORDER BY n DESC;
-- Q03 | Annual additions (not release years)
SELECT addition_year, COUNT(*) AS n FROM titles WHERE addition_year IS NOT NULL GROUP BY addition_year ORDER BY addition_year;
-- Q04 | Peak addition year, including ties
WITH yearly AS (SELECT addition_year, COUNT(*) AS n FROM titles WHERE addition_year IS NOT NULL GROUP BY addition_year)
SELECT * FROM yearly WHERE n=(SELECT MAX(n) FROM yearly);
-- Q05 | Top listed countries
SELECT country, COUNT(*) AS n FROM title_countries GROUP BY country ORDER BY n DESC,country LIMIT 10;
-- Q06 | Top movie countries
SELECT c.country, COUNT(*) AS n FROM title_countries c JOIN titles t USING(show_id) WHERE t.type='Movie' GROUP BY c.country ORDER BY n DESC,c.country LIMIT 10;
-- Q07 | Top genres
SELECT genre, COUNT(*) AS n FROM title_genres GROUP BY genre ORDER BY n DESC,genre LIMIT 10;
-- Q08 | Rating distribution
SELECT COALESCE(rating,'Unknown') AS rating_label, COUNT(*) AS n FROM titles GROUP BY rating_label ORDER BY n DESC;
-- Q09 | Movie duration summary
SELECT COUNT(movie_minutes) AS known, ROUND(AVG(movie_minutes),2) AS mean_minutes, MIN(movie_minutes) AS shortest, MAX(movie_minutes) AS longest FROM titles WHERE type='Movie';
-- Q10 | TV season distribution
SELECT tv_seasons, COUNT(*) AS n FROM titles WHERE tv_seasons IS NOT NULL GROUP BY tv_seasons ORDER BY tv_seasons;
-- Q11 | Top directors
SELECT director, COUNT(*) AS n FROM title_directors GROUP BY director ORDER BY n DESC,director LIMIT 10;
-- Q12 | Top cast members
SELECT performer, COUNT(*) AS n FROM title_cast GROUP BY performer ORDER BY n DESC,performer LIMIT 10;
-- Q13 | Monthly additions
SELECT addition_month, COUNT(*) AS n FROM titles WHERE addition_month IS NOT NULL GROUP BY addition_month ORDER BY addition_month;
-- Q14 | Content type changes
SELECT addition_year, SUM(CASE WHEN type='Movie' THEN 1 ELSE 0 END) AS movies, SUM(CASE WHEN type='TV Show' THEN 1 ELSE 0 END) AS tv_shows FROM titles WHERE addition_year IS NOT NULL GROUP BY addition_year ORDER BY addition_year;
-- Q15 | Approximate release-to-addition year gap
SELECT release_to_addition_years AS year_gap, COUNT(*) AS n FROM titles WHERE release_to_addition_years IS NOT NULL GROUP BY year_gap ORDER BY year_gap;
-- Q16 | Country and genre co-occurrence
SELECT c.country, g.genre, COUNT(*) AS n FROM title_countries c JOIN title_genres g USING(show_id) GROUP BY c.country,g.genre ORDER BY n DESC,c.country,g.genre LIMIT 30;
-- Q17 | Ratings by type
SELECT type, COALESCE(rating,'Unknown') AS rating_label, COUNT(*) AS n FROM titles GROUP BY type,rating_label ORDER BY type,n DESC;
-- Q18 | Countries represented by at least 10 titles
SELECT country, COUNT(*) AS n FROM title_countries GROUP BY country HAVING COUNT(*)>=10 ORDER BY n DESC;
-- Q19 | Ranked genres across the catalogue
WITH totals AS (SELECT genre, COUNT(*) AS n FROM title_genres GROUP BY genre)
SELECT genre,n,RANK() OVER(ORDER BY n DESC) AS genre_rank,DENSE_RANK() OVER(ORDER BY n DESC) AS dense_rank FROM totals ORDER BY genre_rank,genre;
-- Q20 | Year-over-year difference (previous calendar year only)
WITH yearly AS (SELECT addition_year,COUNT(*) AS n FROM titles WHERE addition_year IS NOT NULL GROUP BY addition_year),
lagged AS (SELECT *,LAG(n) OVER(ORDER BY addition_year) AS prev_n,LAG(addition_year) OVER(ORDER BY addition_year) AS prev_year FROM yearly)
SELECT addition_year,n,CASE WHEN addition_year=prev_year+1 THEN n-prev_n END AS change FROM lagged ORDER BY addition_year;
-- Q21 | Date and country completeness
SELECT COUNT(*) AS total, SUM(date_added IS NULL) AS missing_date, SUM(country IS NULL) AS missing_country FROM titles;
-- Q22 | Movies released after 2010 above average known duration
SELECT title,release_year,movie_minutes FROM titles WHERE type='Movie' AND release_year>2010 AND movie_minutes>(SELECT AVG(movie_minutes) FROM titles WHERE type='Movie') ORDER BY movie_minutes DESC,title;
-- Q23 | Top genres within each country (ties preserved)
WITH totals AS (SELECT c.country,g.genre,COUNT(*) AS n FROM title_countries c JOIN title_genres g USING(show_id) GROUP BY c.country,g.genre),
ranked AS (SELECT *,DENSE_RANK() OVER(PARTITION BY country ORDER BY n DESC) AS genre_rank FROM totals)
SELECT * FROM ranked WHERE genre_rank<=3 ORDER BY country,genre_rank,genre;
-- Q24 | Release year distribution
SELECT release_year, COUNT(*) AS n FROM titles WHERE release_year IS NOT NULL GROUP BY release_year ORDER BY release_year;
