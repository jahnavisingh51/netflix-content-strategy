"""
Netflix Content Strategy Analytics
Phase 3: Build SQLite Database
================================
Loads the three cleaned CSV files into a SQLite database so the
SQL analysis queries in /sql/ can be run directly.

Output: data/netflix_analysis.db
"""

import pandas as pd
import sqlite3
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED = os.path.join(BASE, "data", "cleaned")
DB_PATH = os.path.join(BASE, "data", "netflix_analysis.db")

# Load cleaned files
titles   = pd.read_csv(os.path.join(CLEANED, "netflix_titles_clean.csv"))
genres   = pd.read_csv(os.path.join(CLEANED, "bridge_title_genre.csv"))
countries = pd.read_csv(os.path.join(CLEANED, "bridge_title_country.csv"))

# Write to SQLite
conn = sqlite3.connect(DB_PATH)
titles.to_sql("titles",     conn, if_exists="replace", index=False)
genres.to_sql("title_genre",    conn, if_exists="replace", index=False)
countries.to_sql("title_country", conn, if_exists="replace", index=False)

# Verify row counts
for tbl in ["titles", "title_genre", "title_country"]:
    count = pd.read_sql(f"SELECT COUNT(*) AS n FROM {tbl}", conn).iloc[0,0]
    print(f"{tbl}: {count} rows")

conn.close()
print(f"\nDatabase saved: {DB_PATH}")
