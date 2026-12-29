"""
Re-create all DAX measures and the Duration Bucket calculated column
in the Titles table of the Power BI semantic model.
"""

import subprocess, sys

PYTHON = sys.executable

measures = [
    ("Total Titles",
     "DISTINCTCOUNT( Titles[show_id] )",
     "#,0",
     "Total distinct titles. Always use this — never COUNT on bridge tables."),
    ("Total Movies",
     'CALCULATE( DISTINCTCOUNT( Titles[show_id] ), Titles[type] = "Movie" )',
     "#,0",
     "Movies only."),
    ("Total TV Shows",
     'CALCULATE( DISTINCTCOUNT( Titles[show_id] ), Titles[type] = "TV Show" )',
     "#,0",
     "TV Shows only."),
    ("Distinct Countries",
     'CALCULATE( DISTINCTCOUNT( BridgeCountry[country] ), BridgeCountry[country] <> "Unknown" )',
     "#,0",
     "Distinct producing countries, excluding Unknown."),
    ("Movie %",
     "DIVIDE( [Total Movies], [Total Titles], 0 ) * 100",
     '0.0"%"',
     None),
    ("TV Show %",
     "DIVIDE( [Total TV Shows], [Total Titles], 0 ) * 100",
     '0.0"%"',
     None),
    ("Median Movie Duration",
     'CALCULATE(\n    MEDIANX( Titles, Titles[movie_duration_min] ),\n    Titles[type] = "Movie",\n    NOT ISBLANK( Titles[movie_duration_min] )\n)',
     "0.0",
     "Median movie runtime in minutes. Excludes TV Shows and nulls."),
    ("Median TV Seasons",
     'CALCULATE(\n    MEDIANX( Titles, Titles[tv_seasons] ),\n    Titles[type] = "TV Show",\n    NOT ISBLANK( Titles[tv_seasons] )\n)',
     "0.0",
     "Median TV show season count."),
    ("Median Lag Years",
     'CALCULATE(\n    MEDIANX( Titles, Titles[years_to_add] ),\n    Titles[lag_flag] = "ok",\n    NOT ISBLANK( Titles[years_to_add] )\n)',
     "0.0",
     "Median release-to-add lag in years. Excludes data errors and missing dates. Catalogue timing metric only."),
    ("Avg Lag Years",
     'CALCULATE(\n    AVERAGEX( Titles, Titles[years_to_add] ),\n    Titles[lag_flag] = "ok",\n    NOT ISBLANK( Titles[years_to_add] )\n)',
     "0.0",
     "Average release-to-add lag. Compare with median to spot skew from legacy library content."),
    ("Top5 Country Titles",
     'VAR Top5 =\n    TOPN(\n        5,\n        FILTER( ALL( BridgeCountry[country] ), BridgeCountry[country] <> "Unknown" ),\n        CALCULATE( DISTINCTCOUNT( BridgeCountry[show_id] ) ),\n        DESC\n    )\nRETURN\n    CALCULATE(\n        DISTINCTCOUNT( Titles[show_id] ),\n        KEEPFILTERS( BridgeCountry[country] IN Top5 )\n    )',
     "#,0",
     "Titles from top-5 producing countries (dynamic, recalculates with slicers)."),
    ("Top5 Country Share %",
     "DIVIDE(\n    [Top5 Country Titles],\n    CALCULATE( [Total Titles], REMOVEFILTERS( BridgeCountry ) ),\n    0\n) * 100",
     '0.0"%"',
     "Share of catalogue from top 5 producing countries."),
    ("Genre Share of Year %",
     "VAR TitlesThisYear =\n    CALCULATE(\n        DISTINCTCOUNT( Titles[show_id] ),\n        ALLSELECTED( BridgeGenre[genre] )\n    )\nRETURN\n    DIVIDE( DISTINCTCOUNT( Titles[show_id] ), TitlesThisYear, 0 ) * 100",
     '0.00"%"',
     "Genre share of titles added in the filtered year. Use in a matrix: Year on rows, Genre on columns."),
    ("Selected Year Label",
     'VAR MinY = MIN( Titles[year_added] )\nVAR MaxY = MAX( Titles[year_added] )\nRETURN\n    IF( MinY = MaxY,\n        FORMAT( MinY, "0" ),\n        FORMAT( MinY, "0" ) & "\u2013" & FORMAT( MaxY, "0" )\n    )',
     None,
     "Dynamic year range label for page titles."),
]

from horizun_pbi_mcp.config import Settings
from horizun_pbi_mcp.pbip.pbip_scaffold import ActivePbip
from pathlib import Path
import os

pbip_path = Path(r"c:\Users\sjahn\Downloads\netflixdataproject\netflix-content-strategy\powerbi\Netflix Content Strategy.pbip")

# Use horizun's model_author directly
from horizun_pbi_mcp.pbip import model_author

class FakeActive:
    def __init__(self, pbip_path):
        self.pbip_path = pbip_path
        self.project_dir = pbip_path.parent
        self.report_dir = pbip_path.parent / "Netflix Content Strategy.Report"
        self.semantic_model_dir = pbip_path.parent / "Netflix Content Strategy.SemanticModel"

active = FakeActive(pbip_path)

for name, expr, fmt, desc in measures:
    try:
        result = model_author.create_measure(
            active, table="Titles", name=name, expression=expr,
            format_string=fmt, description=desc
        )
        print(f"OK: {name}")
    except Exception as e:
        print(f"ERR {name}: {e}")

# Duration Bucket calculated column
try:
    result = model_author.create_calculated_column(
        active,
        table="Titles",
        name="Duration Bucket",
        expression=(
            'IF(\n'
            '    Titles[type] <> "Movie" || ISBLANK( Titles[movie_duration_min] ), BLANK(),\n'
            '    IF( Titles[movie_duration_min] < 60,  "1. Under 60 min",\n'
            '    IF( Titles[movie_duration_min] < 90,  "2. 60-89 min",\n'
            '    IF( Titles[movie_duration_min] < 120, "3. 90-119 min",\n'
            '    IF( Titles[movie_duration_min] < 150, "4. 120-149 min",\n'
            '                                          "5. 150+ min" ) ) ) )\n'
            ')'
        ),
        data_type="string",
        summarize_by="none",
        description="Runtime bucket for movie duration chart. Blank for TV Shows.",
    )
    print("OK: Duration Bucket (calculated column)")
except Exception as e:
    print(f"ERR Duration Bucket: {e}")

print("\nDone.")
