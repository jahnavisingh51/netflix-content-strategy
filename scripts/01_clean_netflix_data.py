"""
Netflix Content Strategy Analytics
Phase 2: Data Cleaning & Feature Engineering
=============================================
Source dataset : netflix_titles.csv (Kaggle / Shivam Bansal, ~Sept 2021 snapshot)
                 Mirrored at: github.com/DevB006/netflix_data_analysis
Coverage       : Netflix catalogue as of ~September 2021 (8,807 titles)
Limitations    :
  - Snapshot only; does not reflect removals or additions after Sept 2021
  - 'country' = producing/originating country, NOT viewer availability
  - 'listed_in' = Netflix genre tags, not industry-standard classifications
  - Director & cast missing for ~30% and ~9% of rows respectively
  - release_year goes back to 1925 (licensed legacy content)

This script:
  1. Reads raw data WITHOUT modifying it
  2. Applies documented cleaning rules
  3. Engineers date, duration, and lag features
  4. Writes three cleaned artefacts:
       cleaned/netflix_titles_clean.csv      – flat clean table
       cleaned/bridge_title_genre.csv        – title-genre bridge
       cleaned/bridge_title_country.csv      – title-country bridge
  5. Writes cleaned/data_dictionary.csv
"""

import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings("ignore")

# ── Paths ────────────────────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW  = os.path.join(BASE, "data", "raw", "netflix_titles.csv")
OUT  = os.path.join(BASE, "data", "cleaned")
os.makedirs(OUT, exist_ok=True)

print("=" * 60)
print("Netflix Data Cleaning Script")
print("=" * 60)

# ── 1. Load raw data (read-only reference copy) ───────────────────────────────
raw = pd.read_csv(RAW)
print(f"\nRaw shape: {raw.shape}")

# Work on a copy from here forward
df = raw.copy()

# ── 2. Inspect & document data quality ───────────────────────────────────────
print("\n--- Null counts (raw) ---")
print(df.isnull().sum().to_string())

# ── 3. Fix rating/duration column-shift error ─────────────────────────────────
# 3 rows have a duration value in the 'rating' column (e.g. "74 min")
# because the original export skipped the rating field.
# Action: move the misplaced duration to the duration column, set rating to NaN.
shift_mask = df["rating"].str.contains(r"^\d+ min$", na=False)
print(f"\nColumn-shift rows (duration in rating): {shift_mask.sum()}")
df.loc[shift_mask, "duration"] = df.loc[shift_mask, "rating"]
df.loc[shift_mask, "rating"]   = np.nan

# ── 4. Strip whitespace from string columns ───────────────────────────────────
str_cols = df.select_dtypes("object").columns
for col in str_cols:
    df[col] = df[col].str.strip()

# ── 5. Handle missing values ──────────────────────────────────────────────────
# director  : leave NaN — too sparse to impute, meaningful as 'Unknown'
df["director"] = df["director"].fillna("Unknown")

# cast      : leave NaN — too sparse to impute
df["cast"] = df["cast"].fillna("Unknown")

# country   : leave as 'Unknown' and flag
#   Rationale: imputing country would fabricate geographic data.
#   These rows are excluded from country-level analysis.
df["country_raw"] = df["country"].copy()           # preserve original
df["country_missing"] = df["country"].isna()
df["country"] = df["country"].fillna("Unknown")
print(f"Missing country rows flagged: {df['country_missing'].sum()}")

# rating    : fill 4 remaining NaN with 'NR' (Not Rated)
#   Rationale: NR is an official rating category; 4 unknowns out of 8,807 is negligible.
df["rating_missing"] = df["rating"].isna()
df["rating"] = df["rating"].fillna("NR")
print(f"Missing rating rows filled as NR: {df['rating_missing'].sum()}")

# date_added: 10 missing — cannot impute add date without Netflix internal data.
#   These rows are excluded from time-series analyses.
df["date_added_missing"] = df["date_added"].isna()
print(f"Missing date_added rows flagged: {df['date_added_missing'].sum()}")

# duration  : 3 missing — leave NaN, exclude from duration analysis
df["duration_missing"] = df["duration"].isna()
print(f"Missing duration rows flagged: {df['duration_missing'].sum()}")

# ── 6. Parse date_added ───────────────────────────────────────────────────────
df["date_added_parsed"] = pd.to_datetime(df["date_added"], format="%B %d, %Y", errors="coerce")
df["year_added"]  = df["date_added_parsed"].dt.year.astype("Int64")
df["month_added"] = df["date_added_parsed"].dt.month.astype("Int64")
df["month_name"]  = df["date_added_parsed"].dt.strftime("%B")

# Validate: how many parsed successfully?
parse_fail = df["date_added_parsed"].isna() & ~df["date_added_missing"]
print(f"date_added parse failures (non-null original): {parse_fail.sum()}")

# ── 7. Release-to-add lag ─────────────────────────────────────────────────────
# years_to_add = year the title was added to Netflix - its original release year
# This is a catalogue metric only. It does NOT indicate when Netflix signed a deal.
df["years_to_add"] = df["year_added"] - df["release_year"]

# Flag implausible values
df["lag_flag"] = "ok"
df.loc[df["years_to_add"] < 0, "lag_flag"]  = "negative_lag"      # added before release (data error)
df.loc[df["years_to_add"] > 50, "lag_flag"] = "very_old_title"    # legacy content (expected for pre-1970s)
df.loc[df["years_to_add"].isna(), "lag_flag"] = "missing_date"

lag_issues = df[df["lag_flag"] != "ok"][["show_id","title","type","release_year","year_added","years_to_add","lag_flag"]]
print(f"\nLag flag summary:\n{df['lag_flag'].value_counts().to_string()}")
print(f"\nNegative lag rows (data quality issues):\n{lag_issues[lag_issues['lag_flag']=='negative_lag'].to_string()}")

# ── 8. Parse duration into separate numeric measures ─────────────────────────
# Movies → movie_duration_min (integer)
# TV Shows → tv_seasons (integer)
# Keep original 'duration' column untouched for reference

movie_mask  = df["type"] == "Movie"
tvshow_mask = df["type"] == "TV Show"

df["movie_duration_min"] = np.nan
df["tv_seasons"]         = np.nan

df.loc[movie_mask,  "movie_duration_min"] = (
    df.loc[movie_mask, "duration"]
    .str.extract(r"(\d+)")[0]
    .astype(float)
)
df.loc[tvshow_mask, "tv_seasons"] = (
    df.loc[tvshow_mask, "duration"]
    .str.extract(r"(\d+)")[0]
    .astype(float)
)

print(f"\nMovie duration stats (min):\n{df['movie_duration_min'].describe()}")
print(f"\nTV show season stats:\n{df['tv_seasons'].describe()}")

# ── 9. Standardise rating groups ─────────────────────────────────────────────
# Map to four broad maturity buckets for dashboard use
rating_map = {
    "G"       : "Kids",
    "TV-Y"    : "Kids",
    "TV-Y7"   : "Kids",
    "TV-Y7-FV": "Kids",
    "PG"      : "Family",
    "TV-G"    : "Family",
    "TV-PG"   : "Family",
    "PG-13"   : "Teen",
    "TV-14"   : "Teen",
    "R"       : "Adult",
    "TV-MA"   : "Adult",
    "NC-17"   : "Adult",
    "NR"      : "Unrated",
    "UR"      : "Unrated",
}
df["rating_group"] = df["rating"].map(rating_map).fillna("Unrated")

# ── 10. Duplicates check ──────────────────────────────────────────────────────
dup_title_type = df.duplicated(subset=["title", "type"])
print(f"\nDuplicate (title+type) rows: {dup_title_type.sum()}")
# 0 duplicates — no action needed

# ── 11. Build bridge table: title ↔ genre ────────────────────────────────────
# 'listed_in' contains comma-separated genre tags (e.g. "Dramas, International Movies")
# Each row becomes one record per genre → enables correct distinct-title counts in Power BI

genre_rows = []
for _, row in df.iterrows():
    if pd.notna(row["listed_in"]):
        genres = [g.strip() for g in row["listed_in"].split(",")]
        for genre in genres:
            genre_rows.append({"show_id": row["show_id"], "genre": genre})

bridge_genre = pd.DataFrame(genre_rows)
bridge_genre["genre_id"] = bridge_genre["genre"].factorize()[0] + 1
print(f"\nGenre bridge rows: {len(bridge_genre)}")
print(f"Unique genres: {bridge_genre['genre'].nunique()}")
print(f"Top 10 genres:\n{bridge_genre['genre'].value_counts().head(10).to_string()}")

# ── 12. Build bridge table: title ↔ producing country ────────────────────────
# 'country' contains comma-separated producing countries
# 'Unknown' rows are included with the country="Unknown" label so row counts stay consistent

country_rows = []
for _, row in df.iterrows():
    if pd.notna(row["country"]):
        countries = [c.strip() for c in row["country"].split(",")]
        for country in countries:
            if country:
                country_rows.append({"show_id": row["show_id"], "country": country})

bridge_country = pd.DataFrame(country_rows)
print(f"\nCountry bridge rows: {len(bridge_country)}")
print(f"Unique producing countries: {bridge_country['country'].nunique()}")
print(f"Top 10 producing countries:\n{bridge_country['country'].value_counts().head(10).to_string()}")

# ── 13. Final clean titles table ──────────────────────────────────────────────
# Select and order columns for the fact table
clean_cols = [
    "show_id", "type", "title", "director", "cast",
    "country", "country_raw", "country_missing",
    "date_added", "date_added_parsed", "year_added", "month_added", "month_name",
    "date_added_missing",
    "release_year", "years_to_add", "lag_flag",
    "rating", "rating_missing", "rating_group",
    "duration", "movie_duration_min", "tv_seasons", "duration_missing",
    "listed_in", "description"
]
df_clean = df[clean_cols].copy()

print(f"\nCleaned table shape: {df_clean.shape}")

# ── 14. Validation checks ─────────────────────────────────────────────────────
print("\n=== VALIDATION ===")
print(f"Total titles: {len(df_clean)}")
print(f"Movies: {(df_clean['type']=='Movie').sum()}")
print(f"TV Shows: {(df_clean['type']=='TV Show').sum()}")
print(f"Unique show_ids: {df_clean['show_id'].nunique()}")
print(f"Year_added range: {df_clean['year_added'].min()} – {df_clean['year_added'].max()}")
print(f"Titles with valid year_added: {df_clean['year_added'].notna().sum()}")
print(f"Distinct genres in bridge: {bridge_genre['genre'].nunique()}")
print(f"Distinct countries in bridge (excl Unknown): {bridge_country[bridge_country['country']!='Unknown']['country'].nunique()}")

# Verify movie/TV duration separation
assert df_clean.loc[df_clean["type"]=="Movie", "tv_seasons"].isna().all(), "TV seasons leaked into movies"
assert df_clean.loc[df_clean["type"]=="TV Show", "movie_duration_min"].isna().all(), "Movie mins leaked into TV shows"
print("Duration separation: PASS")

# ── 15. Save outputs ──────────────────────────────────────────────────────────
clean_path   = os.path.join(OUT, "netflix_titles_clean.csv")
genre_path   = os.path.join(OUT, "bridge_title_genre.csv")
country_path = os.path.join(OUT, "bridge_title_country.csv")

df_clean.to_csv(clean_path,   index=False, encoding="utf-8-sig")
bridge_genre.to_csv(genre_path,   index=False, encoding="utf-8-sig")
bridge_country.to_csv(country_path, index=False, encoding="utf-8-sig")

print(f"\nSaved: {clean_path}")
print(f"Saved: {genre_path}")
print(f"Saved: {country_path}")

# ── 16. Data dictionary ───────────────────────────────────────────────────────
data_dict = [
    # ── Titles fact table ──
    ("netflix_titles_clean", "show_id",             "str",   "Unique title ID (s1 to s8807), assigned by Netflix/Kaggle"),
    ("netflix_titles_clean", "type",                "str",   "'Movie' or 'TV Show'"),
    ("netflix_titles_clean", "title",               "str",   "Title name"),
    ("netflix_titles_clean", "director",            "str",   "Director(s); 'Unknown' where missing (2,634 rows)"),
    ("netflix_titles_clean", "cast",                "str",   "Lead cast; 'Unknown' where missing (825 rows)"),
    ("netflix_titles_clean", "country",             "str",   "Primary producing/originating country; 'Unknown' for 831 rows. NOT viewer availability."),
    ("netflix_titles_clean", "country_raw",         "str",   "Original multi-value country string (comma-separated); see bridge_title_country for one-row-per-country"),
    ("netflix_titles_clean", "country_missing",     "bool",  "True if country was null in raw data"),
    ("netflix_titles_clean", "date_added",          "str",   "Raw string from source, e.g. 'September 25, 2021'"),
    ("netflix_titles_clean", "date_added_parsed",   "date",  "Parsed date; null for 10 rows where raw was missing"),
    ("netflix_titles_clean", "year_added",          "Int64", "Calendar year the title was added to Netflix"),
    ("netflix_titles_clean", "month_added",         "Int64", "Calendar month number (1–12)"),
    ("netflix_titles_clean", "month_name",          "str",   "Month name, e.g. 'January'"),
    ("netflix_titles_clean", "date_added_missing",  "bool",  "True if date_added was null in raw data (10 rows)"),
    ("netflix_titles_clean", "release_year",        "int",   "Original release year of the title"),
    ("netflix_titles_clean", "years_to_add",        "float", "year_added minus release_year. Measures time from release to Netflix addition. Does NOT indicate licensing date."),
    ("netflix_titles_clean", "lag_flag",            "str",   "'ok', 'negative_lag' (data error), 'very_old_title' (>50 yr lag), or 'missing_date'"),
    ("netflix_titles_clean", "rating",              "str",   "Maturity rating (TV-MA, PG-13, etc.). 4 rows filled as NR."),
    ("netflix_titles_clean", "rating_missing",      "bool",  "True if rating was null in raw data"),
    ("netflix_titles_clean", "rating_group",        "str",   "Broad bucket: Kids / Family / Teen / Adult / Unrated"),
    ("netflix_titles_clean", "duration",            "str",   "Original duration string, e.g. '90 min' or '2 Seasons'"),
    ("netflix_titles_clean", "movie_duration_min",  "float", "Runtime in minutes for Movies; null for TV Shows"),
    ("netflix_titles_clean", "tv_seasons",          "float", "Season count for TV Shows; null for Movies"),
    ("netflix_titles_clean", "duration_missing",    "bool",  "True if duration was null in raw data (3 rows)"),
    ("netflix_titles_clean", "listed_in",           "str",   "Raw multi-value genre tags; see bridge_title_genre for one-row-per-genre"),
    ("netflix_titles_clean", "description",         "str",   "Short synopsis"),
    # ── Genre bridge ──
    ("bridge_title_genre",   "show_id",             "str",   "FK to netflix_titles_clean.show_id"),
    ("bridge_title_genre",   "genre",               "str",   "Single genre label, e.g. 'Dramas'"),
    ("bridge_title_genre",   "genre_id",            "int",   "Surrogate key for the genre"),
    # ── Country bridge ──
    ("bridge_title_country", "show_id",             "str",   "FK to netflix_titles_clean.show_id"),
    ("bridge_title_country", "country",             "str",   "Single producing country name. 'Unknown' rows included."),
]

dd = pd.DataFrame(data_dict, columns=["table", "column", "dtype", "description"])
dd_path = os.path.join(OUT, "data_dictionary.csv")
dd.to_csv(dd_path, index=False, encoding="utf-8-sig")
print(f"Saved: {dd_path}")

print("\n✓ Cleaning complete.")
