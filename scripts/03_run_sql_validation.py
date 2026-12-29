"""
Run SQL queries against the SQLite database and print results for validation.
"""
import sqlite3
import pandas as pd
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB   = os.path.join(BASE, "data", "netflix_analysis.db")
conn = sqlite3.connect(DB)

def run(label, sql):
    print(f"\n{'='*60}")
    print(f"  {label}")
    print('='*60)
    df = pd.read_sql(sql, conn)
    print(df.to_string(index=False))

# Q1 - Catalogue overview
run("Q1: Catalogue overview", """
SELECT
    COUNT(DISTINCT show_id) AS total_titles,
    SUM(CASE WHEN type='Movie' THEN 1 ELSE 0 END) AS movies,
    SUM(CASE WHEN type='TV Show' THEN 1 ELSE 0 END) AS tv_shows,
    ROUND(100.0*SUM(CASE WHEN type='Movie' THEN 1 ELSE 0 END)/COUNT(*),1) AS movie_pct,
    ROUND(100.0*SUM(CASE WHEN type='TV Show' THEN 1 ELSE 0 END)/COUNT(*),1) AS tv_pct
FROM titles
""")

# Q2 - Annual growth (compact)
run("Q2: Annual additions (2014-2021)", """
SELECT year_added,
    COUNT(DISTINCT show_id) AS titles_added,
    SUM(CASE WHEN type='Movie' THEN 1 ELSE 0 END) AS movies,
    SUM(CASE WHEN type='TV Show' THEN 1 ELSE 0 END) AS tv_shows,
    CASE WHEN year_added=2021 THEN '* Partial year' ELSE '' END AS note
FROM titles
WHERE year_added IS NOT NULL AND year_added >= 2014
GROUP BY year_added ORDER BY year_added
""")

# Q3 - Top genres
run("Q3: Top 10 genres", """
SELECT g.genre,
    COUNT(DISTINCT g.show_id) AS title_count,
    ROUND(100.0*COUNT(DISTINCT g.show_id)/(SELECT COUNT(DISTINCT show_id) FROM titles),1) AS pct
FROM title_genre g
GROUP BY g.genre
ORDER BY title_count DESC LIMIT 10
""")

# Q5 - Top producing countries
run("Q5: Top 10 producing countries", """
SELECT c.country, COUNT(DISTINCT c.show_id) AS title_count,
    ROUND(100.0*COUNT(DISTINCT c.show_id)/(SELECT COUNT(DISTINCT show_id) FROM titles),1) AS pct_of_catalogue
FROM title_country c
WHERE c.country != 'Unknown'
GROUP BY c.country ORDER BY title_count DESC LIMIT 10
""")

# Q6 - Concentration
run("Q6: Top 5 country concentration", """
WITH cc AS (
    SELECT c.country, COUNT(DISTINCT c.show_id) AS n
    FROM title_country c WHERE c.country!='Unknown'
    GROUP BY c.country ORDER BY n DESC LIMIT 5
)
SELECT country, n,
    ROUND(100.0*n/(SELECT COUNT(DISTINCT show_id) FROM titles WHERE country_missing=0),1) AS pct_of_known
FROM cc
""")

# Q9 - Lag (using Python-style approximation)
run("Q9: Median release-to-add lag by content type", """
SELECT type,
    ROUND(AVG(years_to_add),1) AS avg_lag_years,
    MIN(years_to_add) AS min_lag,
    MAX(years_to_add) AS max_lag,
    COUNT(*) AS titles
FROM titles
WHERE lag_flag='ok' AND years_to_add IS NOT NULL
GROUP BY type
""")

# Q12 - Movie duration
run("Q12: Movie duration distribution", """
SELECT
    CASE
        WHEN movie_duration_min < 60 THEN 'Under 60 min'
        WHEN movie_duration_min BETWEEN 60 AND 89 THEN '60-89 min'
        WHEN movie_duration_min BETWEEN 90 AND 119 THEN '90-119 min'
        WHEN movie_duration_min BETWEEN 120 AND 149 THEN '120-149 min'
        WHEN movie_duration_min >= 150 THEN '150+ min'
    END AS bucket,
    COUNT(*) AS movies,
    ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM titles WHERE type='Movie' AND movie_duration_min IS NOT NULL),1) AS pct
FROM titles
WHERE type='Movie' AND movie_duration_min IS NOT NULL
GROUP BY bucket ORDER BY MIN(movie_duration_min)
""")

# Q13 - TV seasons
run("Q13: TV show season distribution (top 8)", """
SELECT CAST(tv_seasons AS INT) AS seasons, COUNT(*) AS shows,
    ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM titles WHERE type='TV Show' AND tv_seasons IS NOT NULL),1) AS pct
FROM titles WHERE type='TV Show' AND tv_seasons IS NOT NULL
GROUP BY seasons ORDER BY seasons LIMIT 8
""")

conn.close()
print("\n✓ All validation queries complete.")
