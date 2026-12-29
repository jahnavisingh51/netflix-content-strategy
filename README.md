# Netflix Content Strategy Analytics
### Portfolio Project — Data Analyst

**Tech stack:** Python 3.12 · pandas · SQLite · Power BI Desktop

---

## Project Goal

Analyse Netflix's content catalogue to identify genre momentum, content sourcing concentration,
and patterns in how quickly titles are added. Every major visual answers a business question.

---

## Dataset

| Property | Value |
|----------|-------|
| Source | [Kaggle — Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows) by Shivam Bansal |
| Mirror used | github.com/DevB006/netflix_data_analysis |
| Rows | 8,807 titles |
| Columns | 12 (show_id, type, title, director, cast, country, date_added, release_year, rating, duration, listed_in, description) |
| Coverage | Netflix catalogue as of ~September 2021 (snapshot) |
| Key limitation | Snapshot only — does not reflect removals or additions after Sept 2021 |

The raw file is kept unchanged in `data/raw/netflix_titles.csv`.

---

## Repository Structure

```
netflix-content-strategy/
│
├── data/
│   ├── raw/
│   │   └── netflix_titles.csv          ← untouched raw data
│   ├── cleaned/
│   │   ├── netflix_titles_clean.csv    ← flat cleaned fact table (8,807 rows, 26 cols)
│   │   ├── bridge_title_genre.csv      ← title-genre bridge (19,323 rows)
│   │   ├── bridge_title_country.csv    ← title-country bridge (10,843 rows)
│   │   ├── data_dictionary.csv         ← column-level documentation
│   │   ├── opportunity_summary.csv     ← 5-row opportunity table (Page 3)
│   │   ├── content_gaps.csv            ← country × genre gap analysis
│   │   ├── genre_share_by_year.csv     ← genre share trend 2014–2020
│   │   ├── lag_by_genre.csv            ← release-to-add lag by genre
│   │   ├── country_genre_matrix.csv    ← pivot: country × genre
│   │   └── country_genre_long.csv      ← long format for the same
│   └── netflix_analysis.db             ← SQLite database (3 tables)
│
├── scripts/
│   ├── 01_clean_netflix_data.py        ← full cleaning pipeline (run first)
│   ├── 02_build_sqlite_db.py           ← loads cleaned CSVs into SQLite
│   ├── 03_run_sql_validation.py        ← validates key numbers against SQL
│   └── 04_export_analysis_tables.py    ← exports Power BI–ready analysis tables
│
├── sql/
│   └── netflix_analysis.sql            ← 15 documented SQL queries
│
├── powerbi/
│   └── powerbi_build_guide.md          ← step-by-step Power BI model + DAX measures
│
├── reports/
│   └── business_findings.md            ← 6 findings with question/result/interpretation
│
├── docs/
│   └── (see data_dictionary.csv)
│
└── README.md                           ← this file
```

---

## Setup Instructions

### 1. Clone / download this folder

```
cd path/to/your/projects
# folder: netflix-content-strategy/
```

### 2. Install Python dependencies

Requires Python 3.9+

```bash
pip install pandas numpy matplotlib seaborn openpyxl
```

### 3. Run the scripts in order

```bash
# Step 1: Clean the data
python scripts/01_clean_netflix_data.py

# Step 2: Build the SQLite database
python scripts/02_build_sqlite_db.py

# Step 3: Validate key numbers
python scripts/03_run_sql_validation.py

# Step 4: Export Power BI analysis tables
python scripts/04_export_analysis_tables.py
```

Each script prints a summary and saves output to `data/cleaned/` or `data/`.

### 4. Run SQL queries

Open `data/netflix_analysis.db` in any SQLite client
(DB Browser for SQLite, DBeaver, or VS Code SQLite extension).

Then open `sql/netflix_analysis.sql` and run individual queries.
Each query has a comment block explaining:
- the business question it answers
- the logic and any counting rules
- how to interpret the result
- known limitations

### 5. Build the Power BI dashboard

Open `powerbi/powerbi_build_guide.md` and follow the step-by-step instructions.
You will need Power BI Desktop (free from microsoft.com/en-us/power-bi).

Import the files from `data/cleaned/` as described.
All DAX measures are written out ready to paste in.

---

## Methodology

### Cleaning decisions

| Issue | Decision | Rationale |
|-------|----------|-----------|
| 3 rows with duration in `rating` column | Moved value to `duration`, set `rating` = NaN | Column-shift error; correct placement is obvious |
| 831 missing `country` | Filled as "Unknown", flagged with boolean column | Cannot impute geographic data; excluded from country analyses |
| 4 missing `rating` | Filled as "NR" (Not Rated) | NR is a valid official category; 4 rows are negligible |
| 10 missing `date_added` | Left as NaN, flagged | Cannot impute add date; excluded from time-series |
| 2,634 missing `director` | Filled as "Unknown" | Too sparse and varied to impute; retained for completeness |
| 14 negative `years_to_add` | Flagged as "negative_lag", NOT removed | Most are -1 year (plausible data recording error); kept for transparency |

### Counting rule

When a title belongs to multiple genres or countries, it creates multiple rows in the bridge table.
**Always use `DISTINCTCOUNT(show_id)` or `DISTINCTCOUNT(Titles[show_id])`** in SQL and Power BI DAX respectively.
Never use `COUNT(*)` on the bridge tables — it inflates every title's contribution by its tag count.

This is documented in every SQL query and in the Power BI guide.

### Release-to-Add Lag

`years_to_add = year_added − release_year`

This measures the time between a title's original release year and the year Netflix added it to the catalogue.
It is **not** a measure of:
- When Netflix signed a licensing or acquisition deal
- How long negotiations took
- Whether a title is an original or a licensed acquisition

---

## Key Numbers (validated)

| Metric | Value |
|--------|-------|
| Total titles | 8,807 |
| Movies | 6,131 (69.6%) |
| TV Shows | 2,676 (30.4%) |
| Distinct producing countries (known) | 122 |
| Distinct genres (Netflix tags) | 42 |
| Top producing country | United States (46.3% of known-country titles) |
| Top 5 country share | ~80% of known-country titles |
| Most common genre | International Movies (31.2% of titles) |
| Avg movie duration | 99.6 minutes |
| Median TV show seasons | 1 season (67% are single-season) |
| Avg release-to-add lag — Movies | 5.3 years |
| Avg release-to-add lag — TV Shows | 2.2 years |
| Year of peak additions | 2019 (2,016 titles) |

---

## Limitations

1. **Snapshot data** — reflects one moment in time (Sept 2021); removed titles are invisible
2. **Country ≠ availability** — producing country does not indicate where a title is viewable
3. **Genre tags are platform-specific** — Netflix's `listed_in` tags are not industry-standard
4. **No engagement data** — viewership, completion rates, subscriber growth, and revenue are not in this dataset and have NOT been fabricated
5. **2021 is a partial year** — comparisons using 2021 annual totals understate that year
6. **Lag metric** — does not reflect deal timing, production investment, or originals vs. licensed split

---

## Resume Bullets

> See `reports/business_findings.md` for the full findings that back these up.

```
• Built an end-to-end content analytics pipeline in Python and SQL, cleaning 8,807 Netflix titles,
  engineering a release-to-add lag metric, and resolving a column-shift data error across 3 rows —
  then structured the result into a 3-table relational schema (fact + 2 bridge tables) used in
  a Power BI dashboard.

• Quantified sourcing concentration across 122 producing countries, finding that the top 5 countries
  (US, India, UK, Canada, France) account for ~80% of titles with known country — and built a
  country × genre gap analysis identifying genres where individual countries fall below global average,
  surfacing hypotheses for further investigation.

• Wrote 15 SQL queries using CTEs, window functions, and aggregations against a SQLite database to
  answer six business questions about catalogue composition, genre momentum (2016–2020 share shifts),
  and release-to-add lag by content type — documenting every counting rule, limitation, and
  interpretation in beginner-friendly comments ready for interview discussion.
```
