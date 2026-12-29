# Netflix Content Strategy Analytics

A data analytics portfolio project analysing Netflix's content catalogue to identify genre momentum, sourcing concentration, and acquisition patterns. Every dashboard visual answers a specific business question.

The dataset is a public snapshot of Netflix titles as of September 2021 sourced from Kaggle. It contains no viewing data, revenue figures, or subscriber counts — all findings are catalogue-level observations, not audience demand signals.

---

## What it does

Cleans and structures 8,807 Netflix titles, loads them into a SQLite database, runs 15 SQL queries across catalogue composition, country sourcing, genre trends and release-to-add lag, and visualises the results in a three-page Power BI report.

The report covers:

- Catalogue composition — total titles, content type mix, annual growth, top genres
- Regional sourcing — producing country distribution, sourcing concentration, country × genre matrix, maturity rating mix by country
- Acquisition patterns — release-to-add lag by genre and content type, genre share trends (2014–2020), movie runtime and TV season distributions

---

## Dataset

| Property | Value |
|----------|-------|
| Source | [Kaggle — Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows) by Shivam Bansal |
| Rows | 8,807 titles |
| Columns | 12 — show_id, type, title, director, cast, country, date_added, release_year, rating, duration, listed_in, description |
| Coverage | Netflix catalogue snapshot ~September 2021 |
| Key limitation | Snapshot only — does not reflect removals or additions after Sept 2021 |

The raw file is kept unchanged in `data/raw/`. Cleaned outputs are in `data/cleaned/`.

---

## Technology

| Layer | Tools |
|-------|-------|
| Data cleaning | Python 3.12, pandas, numpy |
| Database | SQLite |
| SQL analysis | 15 queries — CTEs, window functions, aggregations |
| BI report | Power BI Desktop (.pbip format) |

---

## Project structure

```
netflix-content-strategy/
│
├── data/
│   ├── raw/
│   │   └── netflix_titles.csv              ← untouched source data
│   └── cleaned/
│       ├── netflix_titles_clean.csv        ← fact table (8,807 rows, 26 columns)
│       ├── bridge_title_genre.csv          ← title-genre bridge (19,323 rows)
│       ├── bridge_title_country.csv        ← title-country bridge (10,843 rows)
│       ├── data_dictionary.csv             ← column-level documentation
│       ├── content_gaps.csv                ← country × genre gap analysis
│       ├── genre_share_by_year.csv         ← genre share trend 2014–2020
│       ├── lag_by_genre.csv                ← release-to-add lag by genre
│       ├── country_genre_matrix.csv        ← pivot: country × genre
│       └── opportunity_summary.csv         ← 5-row hypothesis table
│
├── scripts/
│   ├── 01_clean_netflix_data.py            ← full cleaning pipeline (run first)
│   ├── 02_build_sqlite_db.py               ← loads cleaned CSVs into SQLite
│   ├── 03_run_sql_validation.py            ← validates key numbers
│   └── 04_export_analysis_tables.py        ← exports Power BI analysis tables
│
├── sql/
│   └── netflix_analysis.sql                ← 15 documented SQL queries
│
├── powerbi/
│   ├── Netflix Content Strategy.pbip       ← Power BI project (open this)
│   ├── Netflix Content Strategy.pbix       ← Power BI packaged file
│   ├── screenshots/                        ← dashboard page screenshots
│   └── powerbi_build_guide.md              ← data model, DAX measures, layout guide
│
├── reports/
│   ├── business_findings.md                ← 6 findings with measured results
│   └── Netflix_Content_Strategy_Dashboard.pdf
│
└── README.md
```

---

## Setup

Requirements: Python 3.9+, Power BI Desktop (free, Windows).

```bash
# 1. Install Python dependencies
pip install pandas numpy openpyxl

# 2. Clean the data
python scripts/01_clean_netflix_data.py

# 3. Build the SQLite database
python scripts/02_build_sqlite_db.py

# 4. Validate key numbers
python scripts/03_run_sql_validation.py

# 5. Export Power BI analysis tables
python scripts/04_export_analysis_tables.py
```

**Power BI:** Open `powerbi/Netflix Content Strategy.pbip` in Power BI Desktop. Click **Refresh** when prompted — the .pbip format stores the definition only, not cached data, so a refresh is required each session. Follow `powerbi/powerbi_build_guide.md` for the full data model and DAX measures reference.

---

## Dashboard

### Page 1 — Executive Content Overview
![Executive Content Overview](powerbi/screenshots/page1_executive_overview.png)

### Page 2 — Regional Content Intelligence
![Regional Content Intelligence](powerbi/screenshots/page2_regional_intelligence.png)

### Page 3 — Acquisition & Content Strategy
![Acquisition & Content Strategy](powerbi/screenshots/page3_acquisition_strategy.png)

---

## Key findings

All findings are based on the Sept 2021 snapshot. No viewing data, revenue or subscriber figures were used or fabricated.

| Metric | Value |
|--------|-------|
| Total titles | 8,807 |
| Movies | 6,131 (69.6%) |
| TV Shows | 2,676 (30.4%) |
| Distinct producing countries | 122 |
| Peak addition year | 2019 — 2,016 titles |
| Top producing country | United States — 46.3% of known-country titles |
| Top 5 country sourcing share | ~80% of known-country titles |
| Most tagged genre | International Movies — 31.2% of titles |
| Avg release-to-add lag — Movies | 5.3 years |
| Avg release-to-add lag — TV Shows | 2.2 years |
| Median movie runtime | 98 minutes |
| TV shows with exactly 1 season | 67.0% |
| International Movies share growth | +15.4 pp from 2016 to 2020 |
| Comedies share change | −7.7 pp from 2016 to 2020 |

---

## Methodology notes

**Counting rule:** Titles carry multiple genre and country tags. All counts use `DISTINCTCOUNT(show_id)` — never `COUNT(*)` on bridge tables — to avoid inflating a title's contribution by its tag count.

**Release-to-add lag:** `years_to_add = year_added − release_year`. This is a catalogue timing metric only. It does not indicate when Netflix signed a licensing deal or began producing an original.

**Country field:** `country` in the source data is the producing/originating country. It does not mean the title is available to viewers in that country.

**2021 is a partial year:** The snapshot ends in September 2021. Annual comparisons that include 2021 will understate that year.

---

## Limitations

1. Snapshot data — titles removed before Sept 2021 are invisible; active catalogue mix may differ
2. No engagement data — viewership, completion rates and revenue are not in this dataset
3. Genre tags are Netflix-specific — not MPAA or industry-standard classifications
4. Director and cast fields are missing for ~30% and ~9% of rows respectively
5. 831 titles (9.4%) have no country recorded — excluded from all country-level analysis
6. All content gap findings are hypotheses only — no audience demand data is available to validate them
