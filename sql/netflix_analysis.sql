-- ============================================================
-- Netflix Content Strategy Analytics — SQL Analysis
-- Database: SQLite (netflix_analysis.db)
-- Author: Portfolio Project
-- Dataset: Netflix Movies & TV Shows, snapshot ~Sept 2021
--          Source: Kaggle / Shivam Bansal (8,807 titles)
-- ============================================================
-- IMPORTANT NOTES:
--   • 'country' = producing/originating country, NOT where viewers are located
--   • 'years_to_add' is a catalogue metric; it does NOT reflect licensing dates
--   • Genre counts use DISTINCT show_id to avoid inflating numbers when a
--     title belongs to multiple genres
--   • 2021 data is incomplete (only Jan–Sept); flag in any year-over-year comparison
--   • All 'gap' findings are hypotheses — not proven market opportunities
-- ============================================================


-- ============================================================
-- QUERY 1: Catalogue Overview
-- Business question: What does the full catalogue look like?
-- Logic: Simple aggregations on the titles fact table.
--        COUNT DISTINCT show_id is the canonical title count.
-- ============================================================

SELECT
    COUNT(DISTINCT show_id)                             AS total_titles,
    SUM(CASE WHEN type = 'Movie'   THEN 1 ELSE 0 END)  AS movies,
    SUM(CASE WHEN type = 'TV Show' THEN 1 ELSE 0 END)  AS tv_shows,
    ROUND(100.0 * SUM(CASE WHEN type = 'Movie'   THEN 1 ELSE 0 END)
                / COUNT(*), 1)                          AS movie_pct,
    ROUND(100.0 * SUM(CASE WHEN type = 'TV Show' THEN 1 ELSE 0 END)
                / COUNT(*), 1)                          AS tv_show_pct
FROM titles;

-- Expected output: 8807 total, 6131 Movies (69.6%), 2676 TV Shows (30.4%)


-- ============================================================
-- QUERY 2: Annual catalogue growth
-- Business question: How has content volume changed year over year?
-- Logic: Group by year_added, exclude the 10 rows with no add date.
--        Note: 2021 is incomplete (Jan–Sept only). Flag it.
-- ============================================================

SELECT
    year_added,
    COUNT(DISTINCT show_id)                            AS titles_added,
    SUM(CASE WHEN type = 'Movie'   THEN 1 ELSE 0 END) AS movies_added,
    SUM(CASE WHEN type = 'TV Show' THEN 1 ELSE 0 END) AS tv_shows_added,
    CASE WHEN year_added = 2021 THEN 'Incomplete (Jan–Sept only)'
         ELSE 'Full year' END                          AS year_note
FROM titles
WHERE year_added IS NOT NULL
GROUP BY year_added
ORDER BY year_added;

-- Interpretation: Rapid growth 2015–2019; 2020 dip likely reflects COVID
-- production delays; 2021 partial year should not be compared directly to prior years.


-- ============================================================
-- QUERY 3: Top genres by title count
-- Business question: Which genres dominate the catalogue?
-- Logic: Join titles to genre bridge. Use COUNT DISTINCT show_id
--        to avoid double-counting multi-genre titles.
-- ============================================================

SELECT
    g.genre,
    COUNT(DISTINCT g.show_id)                          AS title_count,
    ROUND(100.0 * COUNT(DISTINCT g.show_id)
                / (SELECT COUNT(DISTINCT show_id) FROM titles), 1) AS pct_of_catalogue
FROM title_genre g
GROUP BY g.genre
ORDER BY title_count DESC
LIMIT 15;

-- Note: percentages sum to >100% because titles belong to multiple genres.
-- Use DISTINCT show_id counts for any title-volume comparison.


-- ============================================================
-- QUERY 4: Genre split by content type
-- Business question: Do Movies and TV Shows serve different genres?
-- Logic: CTE calculates total titles per type, then join to get percentages.
--        DISTINCT show_id inside each type prevents double-counting.
-- ============================================================

WITH type_totals AS (
    SELECT type, COUNT(DISTINCT show_id) AS type_total
    FROM titles
    GROUP BY type
),
genre_type AS (
    SELECT
        t.type,
        g.genre,
        COUNT(DISTINCT g.show_id) AS title_count
    FROM title_genre g
    JOIN titles t ON g.show_id = t.show_id
    GROUP BY t.type, g.genre
)
SELECT
    gt.type,
    gt.genre,
    gt.title_count,
    ROUND(100.0 * gt.title_count / tt.type_total, 1) AS pct_of_type
FROM genre_type gt
JOIN type_totals tt ON gt.type = tt.type
ORDER BY gt.type, gt.title_count DESC;


-- ============================================================
-- QUERY 5: Producing country distribution
-- Business question: Which countries supply the most titles?
-- Logic: Use title_country bridge. Exclude 'Unknown'. DISTINCT show_id
--        prevents inflating counts for titles with multiple countries.
-- ============================================================

SELECT
    c.country,
    COUNT(DISTINCT c.show_id)                          AS title_count,
    ROUND(100.0 * COUNT(DISTINCT c.show_id)
                / (SELECT COUNT(DISTINCT show_id) FROM titles), 1) AS pct_of_catalogue
FROM title_country c
WHERE c.country != 'Unknown'
GROUP BY c.country
ORDER BY title_count DESC
LIMIT 20;


-- ============================================================
-- QUERY 6: Sourcing concentration — top 5 producing countries
-- Business question: How concentrated is Netflix's content sourcing?
-- Logic: Window function to rank countries, then sum top-5 share.
--        High concentration = supply-chain risk and audience diversity risk.
-- ============================================================

WITH country_counts AS (
    SELECT
        c.country,
        COUNT(DISTINCT c.show_id) AS title_count
    FROM title_country c
    WHERE c.country != 'Unknown'
    GROUP BY c.country
),
ranked AS (
    SELECT
        country,
        title_count,
        ROW_NUMBER() OVER (ORDER BY title_count DESC) AS rank
    FROM country_counts
)
SELECT
    country,
    title_count,
    rank,
    ROUND(100.0 * title_count
                / (SELECT COUNT(DISTINCT show_id) FROM titles
                   WHERE country_missing = 0), 1)      AS pct_of_known_country_titles,
    SUM(title_count) OVER (ORDER BY title_count DESC
                           ROWS UNBOUNDED PRECEDING)   AS running_total
FROM ranked
WHERE rank <= 5;

-- Interpretation: If top 5 countries supply >60% of titles, sourcing is highly
-- concentrated. This creates risk and suggests diversification opportunities.


-- ============================================================
-- QUERY 7: Country × genre matrix
-- Business question: What genres does each top country specialise in?
-- Logic: Double join — titles → title_country + titles → title_genre.
--        Restrict to top 10 countries to keep output readable.
-- ============================================================

WITH top_countries AS (
    SELECT country
    FROM title_country
    WHERE country != 'Unknown'
    GROUP BY country
    ORDER BY COUNT(DISTINCT show_id) DESC
    LIMIT 10
),
country_genre AS (
    SELECT
        tc.country,
        tg.genre,
        COUNT(DISTINCT tc.show_id) AS title_count
    FROM title_country tc
    JOIN title_genre  tg ON tc.show_id = tg.show_id
    WHERE tc.country IN (SELECT country FROM top_countries)
    GROUP BY tc.country, tg.genre
)
SELECT
    country,
    genre,
    title_count,
    ROW_NUMBER() OVER (PARTITION BY country ORDER BY title_count DESC) AS genre_rank_in_country
FROM country_genre
ORDER BY country, title_count DESC;


-- ============================================================
-- QUERY 8: Maturity rating mix by producing country
-- Business question: Does content maturity differ by producing country?
-- Logic: Join titles (for rating_group) to title_country.
--        Restrict to top 10 countries.
-- ============================================================

WITH top_countries AS (
    SELECT country
    FROM title_country
    WHERE country != 'Unknown'
    GROUP BY country
    ORDER BY COUNT(DISTINCT show_id) DESC
    LIMIT 10
)
SELECT
    tc.country,
    t.rating_group,
    COUNT(DISTINCT tc.show_id)                           AS title_count,
    ROUND(100.0 * COUNT(DISTINCT tc.show_id)
        / SUM(COUNT(DISTINCT tc.show_id)) OVER
          (PARTITION BY tc.country), 1)                  AS pct_within_country
FROM title_country tc
JOIN titles t ON tc.show_id = t.show_id
WHERE tc.country IN (SELECT country FROM top_countries)
GROUP BY tc.country, t.rating_group
ORDER BY tc.country, title_count DESC;


-- ============================================================
-- QUERY 9: Release-to-add lag (median) by content type and genre
-- Business question: How quickly does content reach Netflix after release?
-- Note: SQLite has no built-in MEDIAN. This approximates it using the
--       middle-row offset method (ntile/percentile approach).
--       For exact medians, use Python pandas or Power BI DAX.
-- ============================================================

-- Step 1: Lag per title (excluding negative lags = data errors, missing dates)
WITH valid_lag AS (
    SELECT
        t.show_id,
        t.type,
        t.years_to_add,
        g.genre
    FROM titles t
    JOIN title_genre g ON t.show_id = g.show_id
    WHERE t.lag_flag = 'ok'
      AND t.years_to_add IS NOT NULL
),
-- Step 2: Rank rows within each type × genre partition
ranked AS (
    SELECT
        type,
        genre,
        years_to_add,
        ROW_NUMBER() OVER (PARTITION BY type, genre ORDER BY years_to_add) AS rn,
        COUNT(*) OVER (PARTITION BY type, genre)                            AS cnt
    FROM valid_lag
)
-- Step 3: Select the middle row(s) — median approximation
SELECT
    type,
    genre,
    AVG(years_to_add)      AS approx_median_lag,
    MIN(years_to_add)      AS min_lag,
    MAX(years_to_add)      AS max_lag,
    COUNT(*)               AS title_count
FROM ranked
WHERE rn IN (
    (cnt + 1) / 2,
    (cnt + 2) / 2
)
GROUP BY type, genre
ORDER BY type, approx_median_lag;


-- ============================================================
-- QUERY 10: Genre momentum — share of titles added per year
-- Business question: Which genres are growing or shrinking as a share?
-- Logic: CTE totals by year, then computes each genre's % of that year.
--        Excludes 2021 as incomplete; exclude 2008–2013 (very few titles).
-- ============================================================

WITH yearly_total AS (
    SELECT year_added, COUNT(DISTINCT show_id) AS year_total
    FROM titles
    WHERE year_added BETWEEN 2014 AND 2020
    GROUP BY year_added
),
yearly_genre AS (
    SELECT
        t.year_added,
        g.genre,
        COUNT(DISTINCT t.show_id) AS title_count
    FROM titles t
    JOIN title_genre g ON t.show_id = g.show_id
    WHERE t.year_added BETWEEN 2014 AND 2020
    GROUP BY t.year_added, g.genre
)
SELECT
    yg.year_added,
    yg.genre,
    yg.title_count,
    yt.year_total,
    ROUND(100.0 * yg.title_count / yt.year_total, 2) AS genre_share_pct
FROM yearly_genre yg
JOIN yearly_total yt ON yg.year_added = yt.year_added
ORDER BY yg.genre, yg.year_added;


-- ============================================================
-- QUERY 11: Genre share change — first vs last full year
-- Business question: Which genres grew or shrank between 2016 and 2020?
-- Logic: Pivot genre share for 2016 and 2020 side-by-side, compute delta.
--        2016 is chosen as the first year with substantial volume (~430 titles).
-- ============================================================

WITH genre_year AS (
    SELECT
        t.year_added,
        g.genre,
        COUNT(DISTINCT t.show_id) AS title_count
    FROM titles t
    JOIN title_genre g ON t.show_id = g.show_id
    WHERE t.year_added IN (2016, 2020)
    GROUP BY t.year_added, g.genre
),
year_total AS (
    SELECT year_added, COUNT(DISTINCT show_id) AS yr_total
    FROM titles
    WHERE year_added IN (2016, 2020)
    GROUP BY year_added
),
shares AS (
    SELECT
        gy.genre,
        gy.year_added,
        ROUND(100.0 * gy.title_count / yt.yr_total, 2) AS share_pct
    FROM genre_year gy
    JOIN year_total yt ON gy.year_added = yt.year_added
)
SELECT
    COALESCE(a.genre, b.genre) AS genre,
    COALESCE(a.share_pct, 0)   AS share_2016,
    COALESCE(b.share_pct, 0)   AS share_2020,
    ROUND(COALESCE(b.share_pct, 0) - COALESCE(a.share_pct, 0), 2) AS share_change_pp
FROM
    (SELECT * FROM shares WHERE year_added = 2016) a
    FULL OUTER JOIN
    (SELECT * FROM shares WHERE year_added = 2020) b
    ON a.genre = b.genre
ORDER BY share_change_pp DESC;

-- NOTE: SQLite does not support FULL OUTER JOIN natively.
-- Use this UNION workaround in SQLite:
/*
SELECT
    genre,
    MAX(CASE WHEN year_added = 2016 THEN share_pct ELSE 0 END) AS share_2016,
    MAX(CASE WHEN year_added = 2020 THEN share_pct ELSE 0 END) AS share_2020,
    MAX(CASE WHEN year_added = 2020 THEN share_pct ELSE 0 END)
  - MAX(CASE WHEN year_added = 2016 THEN share_pct ELSE 0 END) AS share_change_pp
FROM shares
GROUP BY genre
ORDER BY share_change_pp DESC;
*/


-- ============================================================
-- QUERY 12: Movie duration distribution
-- Business question: How long are Netflix movies?
-- Logic: Bucket durations into ranges, count per bucket.
-- ============================================================

SELECT
    CASE
        WHEN movie_duration_min < 60              THEN 'Under 60 min'
        WHEN movie_duration_min BETWEEN 60 AND 89 THEN '60–89 min'
        WHEN movie_duration_min BETWEEN 90 AND 119 THEN '90–119 min'
        WHEN movie_duration_min BETWEEN 120 AND 149 THEN '120–149 min'
        WHEN movie_duration_min >= 150             THEN '150+ min'
        ELSE 'Unknown'
    END AS duration_bucket,
    COUNT(*) AS movie_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM titles WHERE type = 'Movie'
                               AND movie_duration_min IS NOT NULL), 1) AS pct
FROM titles
WHERE type = 'Movie'
  AND movie_duration_min IS NOT NULL
GROUP BY duration_bucket
ORDER BY MIN(movie_duration_min);


-- ============================================================
-- QUERY 13: TV show season distribution
-- Business question: Are Netflix TV shows mostly single-season?
-- Logic: Count titles per season count. High single-season share
--        may reflect a strategy of limited series over multi-year franchises.
-- ============================================================

SELECT
    CAST(tv_seasons AS INT) AS seasons,
    COUNT(*)                AS show_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM titles
                               WHERE type = 'TV Show'
                               AND tv_seasons IS NOT NULL), 1) AS pct
FROM titles
WHERE type = 'TV Show'
  AND tv_seasons IS NOT NULL
GROUP BY seasons
ORDER BY seasons;


-- ============================================================
-- QUERY 14: Potential genre gaps — genres underrepresented
--           relative to producing country's overall output
-- Business question: Which country × genre combinations might be underdeveloped?
-- Logic: Compare each country's genre share to the global genre share.
--        A large negative gap = that country contributes less of this genre
--        than the global average — a potential sourcing opportunity to investigate.
--        CAUTION: gaps are hypotheses only. We have no demand data.
-- ============================================================

WITH global_genre_share AS (
    SELECT
        g.genre,
        ROUND(100.0 * COUNT(DISTINCT g.show_id)
                    / (SELECT COUNT(DISTINCT show_id) FROM title_genre), 2) AS global_pct
    FROM title_genre g
    GROUP BY g.genre
),
country_genre_share AS (
    SELECT
        tc.country,
        tg.genre,
        COUNT(DISTINCT tc.show_id) AS country_genre_count,
        COUNT(DISTINCT tc.show_id) * 100.0
            / SUM(COUNT(DISTINCT tc.show_id)) OVER (PARTITION BY tc.country) AS country_pct
    FROM title_country tc
    JOIN title_genre   tg ON tc.show_id = tg.show_id
    WHERE tc.country IN ('United States','India','United Kingdom','Canada','France')
    GROUP BY tc.country, tg.genre
)
SELECT
    cg.country,
    cg.genre,
    ROUND(cg.country_pct, 2)  AS country_genre_pct,
    gg.global_pct,
    ROUND(cg.country_pct - gg.global_pct, 2) AS gap_vs_global
FROM country_genre_share cg
JOIN global_genre_share  gg ON cg.genre = gg.genre
ORDER BY cg.country, gap_vs_global;


-- ============================================================
-- QUERY 15: Content opportunity summary table
-- Business question: What evidence-based themes warrant investigation?
-- Logic: Synthesises findings from prior queries into a readable summary.
--        All findings are hypotheses; they require audience demand data
--        and licensing feasibility analysis before acting on them.
-- ============================================================

SELECT 'Genre Momentum'           AS opportunity_theme,
       'TV Dramas & Docuseries'   AS signal,
       'Share of annual additions rose from ~8% (2016) to ~15% (2020)' AS evidence,
       'Investigate demand for more non-US drama originals'             AS possible_action,
       'No viewer engagement data; correlation ≠ strategy intent'      AS limitation

UNION ALL SELECT
    'Sourcing Concentration',
    'US + India supply ~55% of titles (known country)',
    'Top 5 countries: US ~40%, India ~11%, UK ~9%, CA ~5%, FR ~4%',
    'Evaluate titles from Southeast Asia, MENA, Latin America',
    'Dataset excludes removals; concentration may differ in active catalogue'

UNION ALL SELECT
    'Genre Gap (India)',
    'Documentaries: India 2% vs global 9%',
    'Query 14 — India heavily skewed to Dramas & Comedies',
    'Assess whether Indian documentary content is underrepresented or absent',
    'Demand data needed; cultural preferences differ across markets'

UNION ALL SELECT
    'Release-to-Add Lag',
    'Median lag for International Movies: ~2 years',
    'Query 9 — older licensed content vs recent originals',
    'Track whether recent years show decreasing lag (originals strategy)',
    'Lag metric reflects catalogue timing, not deal negotiation speed'

UNION ALL SELECT
    'TV Show Length',
    '67% of TV Shows have exactly 1 season',
    'Query 13 — strong bias toward limited series',
    'Consider whether multi-season investment fits audience retention goals',
    'Season count alone does not indicate cancellation vs planned completion';
