"""
Netflix Content Strategy Analytics
Phase 4: Export additional analysis tables for Power BI
=======================================================
Runs the final SQL analysis queries and exports:
  - cleaned/opportunity_summary.csv    (Page 3 table)
  - cleaned/content_gaps.csv          (Page 2 gaps table)
  - cleaned/genre_share_by_year.csv   (Page 3 trend chart)
  - cleaned/lag_by_genre.csv          (Page 3 lag chart)
  - cleaned/country_genre_matrix.csv  (Page 2 matrix)
"""

import sqlite3
import pandas as pd
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB   = os.path.join(BASE, "data", "netflix_analysis.db")
OUT  = os.path.join(BASE, "data", "cleaned")
conn = sqlite3.connect(DB)

# ── 1. Opportunity summary ────────────────────────────────────────────────────
opp = pd.DataFrame([
    {
        "Theme": "Genre Momentum",
        "Signal": "TV Dramas & Docuseries",
        "Evidence": "TV Dramas' share of annual additions rose from ~8% (2016) to ~15% (2020)",
        "Possible Action": "Investigate demand for more non-US drama originals",
        "Limitation": "No viewer engagement data; correlation ≠ strategy intent"
    },
    {
        "Theme": "Sourcing Concentration",
        "Signal": "US + India supply ~59% of titles with known country",
        "Evidence": "Top 5 countries (US, India, UK, Canada, France) = ~80% of known-country titles",
        "Possible Action": "Evaluate titles from Southeast Asia, MENA, Latin America",
        "Limitation": "Dataset excludes removals; active-catalogue concentration may differ"
    },
    {
        "Theme": "Genre Gap — India",
        "Signal": "India contributes only ~2% Documentaries vs 9% global average",
        "Evidence": "India skewed to Dramas & Comedies; Documentaries underrepresented",
        "Possible Action": "Assess whether Indian documentary content is underrepresented or absent",
        "Limitation": "Demand data needed; cultural preferences differ across markets"
    },
    {
        "Theme": "Release-to-Add Lag",
        "Signal": "Movies average 5.3 years from release to Netflix addition",
        "Evidence": "TV Shows average 2.2 years; gap suggests different acquisition channels",
        "Possible Action": "Track whether recent originals reduce this lag over time",
        "Limitation": "Lag = catalogue timing only; does not indicate deal negotiation speed"
    },
    {
        "Theme": "TV Show Length",
        "Signal": "67% of TV Shows have exactly 1 season",
        "Evidence": "Strong skew toward limited series; median = 1 season",
        "Possible Action": "Consider whether multi-season investment fits audience retention goals",
        "Limitation": "Season count alone does not distinguish cancellation from planned completion"
    },
])
opp.to_csv(os.path.join(OUT, "opportunity_summary.csv"), index=False, encoding="utf-8-sig")
print("Saved: opportunity_summary.csv")

# ── 2. Content gaps (top 5 countries vs global) ───────────────────────────────
gaps_sql = """
WITH global_total AS (
    SELECT COUNT(DISTINCT show_id) AS n FROM title_genre
),
global_genre AS (
    SELECT genre,
           COUNT(DISTINCT show_id) AS cnt,
           ROUND(100.0 * COUNT(DISTINCT show_id) / (SELECT n FROM global_total), 2) AS global_pct
    FROM title_genre
    GROUP BY genre
),
country_genre AS (
    SELECT tc.country, tg.genre, COUNT(DISTINCT tc.show_id) AS cnt
    FROM title_country tc
    JOIN title_genre   tg ON tc.show_id = tg.show_id
    WHERE tc.country IN ('United States','India','United Kingdom','Canada','France')
    GROUP BY tc.country, tg.genre
),
country_total AS (
    SELECT country, COUNT(DISTINCT show_id) AS n
    FROM title_country
    WHERE country IN ('United States','India','United Kingdom','Canada','France')
    GROUP BY country
)
SELECT
    cg.country,
    cg.genre,
    cg.cnt AS country_title_count,
    ct.n   AS country_total,
    ROUND(100.0 * cg.cnt / ct.n, 2) AS country_genre_pct,
    gg.global_pct,
    ROUND(100.0 * cg.cnt / ct.n - gg.global_pct, 2) AS gap_vs_global
FROM country_genre cg
JOIN country_total ct ON cg.country = ct.country
JOIN global_genre  gg ON cg.genre   = gg.genre
ORDER BY cg.country, gap_vs_global
"""
gaps_df = pd.read_sql(gaps_sql, conn)
gaps_df.to_csv(os.path.join(OUT, "content_gaps.csv"), index=False, encoding="utf-8-sig")
print("Saved: content_gaps.csv")

# ── 3. Genre share by year (2014–2020) ───────────────────────────────────────
genre_yr_sql = """
WITH yearly_total AS (
    SELECT year_added, COUNT(DISTINCT show_id) AS yr_total
    FROM titles
    WHERE year_added BETWEEN 2014 AND 2020
    GROUP BY year_added
),
yearly_genre AS (
    SELECT t.year_added, g.genre, COUNT(DISTINCT t.show_id) AS cnt
    FROM titles t JOIN title_genre g ON t.show_id = g.show_id
    WHERE t.year_added BETWEEN 2014 AND 2020
    GROUP BY t.year_added, g.genre
)
SELECT yg.year_added, yg.genre, yg.cnt,
       yt.yr_total,
       ROUND(100.0 * yg.cnt / yt.yr_total, 2) AS genre_share_pct
FROM yearly_genre yg JOIN yearly_total yt ON yg.year_added = yt.year_added
ORDER BY yg.genre, yg.year_added
"""
genre_yr = pd.read_sql(genre_yr_sql, conn)
genre_yr.to_csv(os.path.join(OUT, "genre_share_by_year.csv"), index=False, encoding="utf-8-sig")
print("Saved: genre_share_by_year.csv")

# ── 4. Lag by genre (movies and TV shows separately) ─────────────────────────
lag_sql = """
SELECT t.type, g.genre,
    COUNT(DISTINCT t.show_id) AS title_count,
    ROUND(AVG(t.years_to_add), 1) AS avg_lag_years,
    MIN(t.years_to_add) AS min_lag,
    MAX(t.years_to_add) AS max_lag
FROM titles t JOIN title_genre g ON t.show_id = g.show_id
WHERE t.lag_flag = 'ok' AND t.years_to_add IS NOT NULL
GROUP BY t.type, g.genre
HAVING title_count >= 20
ORDER BY t.type, avg_lag_years DESC
"""
lag_df = pd.read_sql(lag_sql, conn)
lag_df.to_csv(os.path.join(OUT, "lag_by_genre.csv"), index=False, encoding="utf-8-sig")
print("Saved: lag_by_genre.csv")

# ── 5. Country-genre matrix (top 10 countries × all genres) ──────────────────
matrix_sql = """
WITH top10 AS (
    SELECT country FROM title_country
    WHERE country != 'Unknown'
    GROUP BY country ORDER BY COUNT(DISTINCT show_id) DESC LIMIT 10
)
SELECT tc.country, tg.genre, COUNT(DISTINCT tc.show_id) AS title_count
FROM title_country tc JOIN title_genre tg ON tc.show_id = tg.show_id
WHERE tc.country IN (SELECT country FROM top10)
GROUP BY tc.country, tg.genre
ORDER BY tc.country, title_count DESC
"""
matrix_df = pd.read_sql(matrix_sql, conn)
# Pivot for Power BI import
matrix_pivot = matrix_df.pivot(index="country", columns="genre", values="title_count").fillna(0).astype(int)
matrix_pivot.reset_index(inplace=True)
matrix_pivot.to_csv(os.path.join(OUT, "country_genre_matrix.csv"), index=False, encoding="utf-8-sig")
# Also save long format
matrix_df.to_csv(os.path.join(OUT, "country_genre_long.csv"), index=False, encoding="utf-8-sig")
print("Saved: country_genre_matrix.csv + country_genre_long.csv")

conn.close()
print("\n✓ All analysis tables exported.")
