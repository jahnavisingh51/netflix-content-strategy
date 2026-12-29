"""
Netflix Content Strategy Analytics
Generate .pbip project (Power BI folder-based format)
======================================================
Writes a valid .pbip project that Power BI Desktop >=June 2023 opens directly.

Structure produced:
  powerbi/
    Netflix Content Strategy.pbip
    Netflix Content Strategy.Report/
      .platform
      definition.pbir
      definition/
        version.json
        report.json
        pages/
          pages.json
          <page1_id>/page.json
          <page2_id>/page.json
          <page3_id>/page.json
      StaticResources/SharedResources/BaseThemes/NetflixDark.json
    Netflix Content Strategy.SemanticModel/
      .platform
      definition.pbism
      definition/
        database.tmdl
        model.tmdl
        tables/
          Titles.tmdl
          BridgeGenre.tmdl
          BridgeCountry.tmdl
          _Measures.tmdl
          DateDim.tmdl
        relationships.tmdl
"""

import json
import uuid
import os
from pathlib import Path

BASE   = Path(__file__).parent.parent
PBIP   = BASE / "powerbi" / "Netflix Content Strategy"
NAME   = "Netflix Content Strategy"
QUOTED = f"'{NAME}'"   # TMDL requires quotes when name has spaces

# Absolute paths to cleaned CSVs (used in M queries)
CLEANED = (BASE / "data" / "cleaned").as_posix()

# ── Schema URLs ───────────────────────────────────────────────────────────────
S_PBIP    = "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json"
S_PBIR    = "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json"
S_PBISM   = "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json"
S_REPORT  = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.3.0/schema.json"
S_PAGES   = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json"
S_PAGE    = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"
S_PLAT    = "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json"
S_VER     = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json"

VERSIONS  = {"report": "3.3.0", "page": "2.1.0", "visual": "2.7.0"}

# ── Page IDs (stable so diffs are clean) ─────────────────────────────────────
P1 = "page_executive_overview"
P2 = "page_regional_intel"
P3 = "page_acq_strategy"

# ── Helpers ───────────────────────────────────────────────────────────────────
def jw(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def tw(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

def platform(root: Path, kind: str, display: str) -> None:
    jw(root / ".platform", {
        "$schema": S_PLAT,
        "metadata": {"type": kind, "displayName": display},
        "config": {"version": "2.0", "logicalId": str(uuid.uuid4())},
    })

# ── Root .pbip ────────────────────────────────────────────────────────────────
root = PBIP.parent
root.mkdir(parents=True, exist_ok=True)

jw(root / f"{NAME}.pbip", {
    "$schema": S_PBIP,
    "version": "1.0",
    "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
    "settings": {"enableAutoRecovery": True},
})

# ══════════════════════════════════════════════════════════════════════════════
# SEMANTIC MODEL
# ══════════════════════════════════════════════════════════════════════════════
SM = root / f"{NAME}.SemanticModel"
platform(SM, "SemanticModel", NAME)

jw(SM / "definition.pbism", {
    "$schema": S_PBISM,
    "version": "4.2",
    "settings": {}
})

DEFN = SM / "definition"
TBLS = DEFN / "tables"
TBLS.mkdir(parents=True, exist_ok=True)

# ── database.tmdl ─────────────────────────────────────────────────────────────
tw(DEFN / "database.tmdl",
   f"database {QUOTED}\n"
   "\tcompatibilityLevel: 1606\n"
   "\tcompatibilityMode: powerBI\n")

# ── model.tmdl ────────────────────────────────────────────────────────────────
tw(DEFN / "model.tmdl",
   "model Model\n"
   "\tculture: en-US\n"
   "\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
   "\tdiscourageImplicitMeasures\n\n"
   "annotation __PBI_TimeIntelligenceEnabled = 0\n")

# ── relationships.tmdl ───────────────────────────────────────────────────────
tw(DEFN / "relationships.tmdl",
"""relationship TitlesToGenre
\tfromTable: BridgeGenre
\tfromColumn: show_id
\ttoTable: Titles
\ttoColumn: show_id

relationship TitlesToCountry
\tfromTable: BridgeCountry
\tfromColumn: show_id
\ttoTable: Titles
\ttoColumn: show_id
""")

# ── Titles.tmdl ──────────────────────────────────────────────────────────────
# M query loads from local CSV. Users must update the path or use Get Data.
titles_path = (BASE / "data" / "cleaned" / "netflix_titles_clean.csv").as_posix()
tw(TBLS / "Titles.tmdl",
f"""table Titles
\tlineageTag: {uuid.uuid4()}

\tcolumn show_id
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: show_id

\tcolumn type
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: type

\tcolumn title
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: title

\tcolumn director
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: director

\tcolumn country
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: country

\tcolumn country_missing
\t\tdataType: boolean
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: country_missing

\tcolumn year_added
\t\tdataType: int64
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: year_added

\tcolumn month_added
\t\tdataType: int64
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: month_added

\tcolumn month_name
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: month_name

\tcolumn release_year
\t\tdataType: int64
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: release_year

\tcolumn years_to_add
\t\tdataType: double
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: years_to_add

\tcolumn lag_flag
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: lag_flag

\tcolumn rating
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: rating

\tcolumn rating_group
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: rating_group

\tcolumn movie_duration_min
\t\tdataType: double
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: movie_duration_min

\tcolumn tv_seasons
\t\tdataType: double
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: tv_seasons

\tcolumn listed_in
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: listed_in

\tcolumn description
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: description

\t/// Calculated column: duration bucket for movie runtime charts
\tcolumn 'Duration Bucket'
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\texpression =
\t\t\tIF(
\t\t\t    Titles[type] <> "Movie" || ISBLANK(Titles[movie_duration_min]), BLANK(),
\t\t\t    IF(Titles[movie_duration_min] < 60, "1. Under 60 min",
\t\t\t    IF(Titles[movie_duration_min] < 90, "2. 60-89 min",
\t\t\t    IF(Titles[movie_duration_min] < 120, "3. 90-119 min",
\t\t\t    IF(Titles[movie_duration_min] < 150, "4. 120-149 min",
\t\t\t       "5. 150+ min"))))
\t\t\t)

\tpartition Titles-partition
\t\tmode: import
\t\tsource
\t\t\ttype: m
\t\t\texpression =
\t\t\t\tlet
\t\t\t\t    Source = Csv.Document(
\t\t\t\t        File.Contents("{titles_path}"),
\t\t\t\t        [Delimiter=",", Columns=26, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
\t\t\t\t    ),
\t\t\t\t    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
\t\t\t\t    Typed = Table.TransformColumnTypes(Headers, {{
\t\t\t\t        {{"show_id", type text}},
\t\t\t\t        {{"type", type text}},
\t\t\t\t        {{"title", type text}},
\t\t\t\t        {{"year_added", Int64.Type}},
\t\t\t\t        {{"month_added", Int64.Type}},
\t\t\t\t        {{"release_year", Int64.Type}},
\t\t\t\t        {{"years_to_add", type number}},
\t\t\t\t        {{"movie_duration_min", type number}},
\t\t\t\t        {{"tv_seasons", type number}},
\t\t\t\t        {{"country_missing", type logical}},
\t\t\t\t        {{"rating_missing", type logical}},
\t\t\t\t        {{"date_added_missing", type logical}},
\t\t\t\t        {{"duration_missing", type logical}}
\t\t\t\t    }})
\t\t\t\tin
\t\t\t\t    Typed
""")

# ── BridgeGenre.tmdl ─────────────────────────────────────────────────────────
genre_path = (BASE / "data" / "cleaned" / "bridge_title_genre.csv").as_posix()
tw(TBLS / "BridgeGenre.tmdl",
f"""table BridgeGenre
\tlineageTag: {uuid.uuid4()}

\tcolumn show_id
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: show_id

\tcolumn genre
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: genre

\tcolumn genre_id
\t\tdataType: int64
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: genre_id

\tpartition BridgeGenre-partition
\t\tmode: import
\t\tsource
\t\t\ttype: m
\t\t\texpression =
\t\t\t\tlet
\t\t\t\t    Source = Csv.Document(
\t\t\t\t        File.Contents("{genre_path}"),
\t\t\t\t        [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
\t\t\t\t    ),
\t\t\t\t    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
\t\t\t\t    Typed = Table.TransformColumnTypes(Headers, {{
\t\t\t\t        {{"show_id", type text}},
\t\t\t\t        {{"genre", type text}},
\t\t\t\t        {{"genre_id", Int64.Type}}
\t\t\t\t    }})
\t\t\t\tin
\t\t\t\t    Typed
""")

# ── BridgeCountry.tmdl ───────────────────────────────────────────────────────
country_path = (BASE / "data" / "cleaned" / "bridge_title_country.csv").as_posix()
tw(TBLS / "BridgeCountry.tmdl",
f"""table BridgeCountry
\tlineageTag: {uuid.uuid4()}

\tcolumn show_id
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: show_id

\tcolumn country
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: country

\tpartition BridgeCountry-partition
\t\tmode: import
\t\tsource
\t\t\ttype: m
\t\t\texpression =
\t\t\t\tlet
\t\t\t\t    Source = Csv.Document(
\t\t\t\t        File.Contents("{country_path}"),
\t\t\t\t        [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
\t\t\t\t    ),
\t\t\t\t    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
\t\t\t\t    Typed = Table.TransformColumnTypes(Headers, {{
\t\t\t\t        {{"show_id", type text}},
\t\t\t\t        {{"country", type text}}
\t\t\t\t    }})
\t\t\t\tin
\t\t\t\t    Typed
""")

# ── _Measures.tmdl ───────────────────────────────────────────────────────────
tw(TBLS / "_Measures.tmdl",
f"""table _Measures
\tlineageTag: {uuid.uuid4()}

\t/// Total distinct titles — always use this, never COUNT on bridge tables
\tmeasure 'Total Titles' =
\t\tDISTINCTCOUNT( Titles[show_id] )
\t\tlineageTag: {uuid.uuid4()}
\t\tformatString: #,0

\t/// Movies only
\tmeasure 'Total Movies' =
\t\tCALCULATE(
\t\t    DISTINCTCOUNT( Titles[show_id] ),
\t\t    Titles[type] = "Movie"
\t\t)
\t\tlineageTag: {uuid.uuid4()}
\t\tformatString: #,0

\t/// TV Shows only
\tmeasure 'Total TV Shows' =
\t\tCALCULATE(
\t\t    DISTINCTCOUNT( Titles[show_id] ),
\t\t    Titles[type] = "TV Show"
\t\t)
\t\tlineageTag: {uuid.uuid4()}
\t\tformatString: #,0

\t/// Distinct producing countries (excludes Unknown)
\tmeasure 'Distinct Countries' =
\t\tCALCULATE(
\t\t    DISTINCTCOUNT( BridgeCountry[country] ),
\t\t    BridgeCountry[country] <> "Unknown"
\t\t)
\t\tlineageTag: {uuid.uuid4()}
\t\tformatString: #,0

\tmeasure 'Movie %' =
\t\tDIVIDE( [Total Movies], [Total Titles], 0 ) * 100
\t\tlineageTag: {uuid.uuid4()}
\t\tformatString: 0.0"%"

\tmeasure 'TV Show %' =
\t\tDIVIDE( [Total TV Shows], [Total Titles], 0 ) * 100
\t\tlineageTag: {uuid.uuid4()}
\t\tformatString: 0.0"%"

\t/// Median movie runtime in minutes (TV Shows excluded)
\tmeasure 'Median Movie Duration' =
\t\tCALCULATE(
\t\t    MEDIANX( Titles, Titles[movie_duration_min] ),
\t\t    Titles[type] = "Movie",
\t\t    NOT ISBLANK( Titles[movie_duration_min] )
\t\t)
\t\tlineageTag: {uuid.uuid4()}
\t\tformatString: 0.0

\t/// Median TV show season count (Movies excluded)
\tmeasure 'Median TV Seasons' =
\t\tCALCULATE(
\t\t    MEDIANX( Titles, Titles[tv_seasons] ),
\t\t    Titles[type] = "TV Show",
\t\t    NOT ISBLANK( Titles[tv_seasons] )
\t\t)
\t\tlineageTag: {uuid.uuid4()}
\t\tformatString: 0.0

\t/// Median release-to-add lag — excludes data errors (negative_lag) and missing dates
\t/// NOTE: this is a catalogue timing metric only. It does NOT reflect deal dates.
\tmeasure 'Median Lag Years' =
\t\tCALCULATE(
\t\t    MEDIANX( Titles, Titles[years_to_add] ),
\t\t    Titles[lag_flag] = "ok",
\t\t    NOT ISBLANK( Titles[years_to_add] )
\t\t)
\t\tlineageTag: {uuid.uuid4()}
\t\tformatString: 0.0

\t/// Average lag (compare with median to spot skew from legacy library content)
\tmeasure 'Avg Lag Years' =
\t\tCALCULATE(
\t\t    AVERAGEX( Titles, Titles[years_to_add] ),
\t\t    Titles[lag_flag] = "ok",
\t\t    NOT ISBLANK( Titles[years_to_add] )
\t\t)
\t\tlineageTag: {uuid.uuid4()}
\t\tformatString: 0.0

\t/// Titles from top-5 producing countries (dynamic — recalculates with slicers)
\tmeasure 'Top5 Country Titles' =
\t\tVAR Top5 =
\t\t    TOPN(
\t\t        5,
\t\t        FILTER( ALL( BridgeCountry[country] ), BridgeCountry[country] <> "Unknown" ),
\t\t        CALCULATE( DISTINCTCOUNT( BridgeCountry[show_id] ) ),
\t\t        DESC
\t\t    )
\t\tRETURN
\t\t    CALCULATE(
\t\t        DISTINCTCOUNT( Titles[show_id] ),
\t\t        KEEPFILTERS( BridgeCountry[country] IN Top5 )
\t\t    )
\t\tlineageTag: {uuid.uuid4()}
\t\tformatString: #,0

\t/// Share of catalogue from top 5 producing countries
\tmeasure 'Top5 Country Share %' =
\t\tDIVIDE(
\t\t    [Top5 Country Titles],
\t\t    CALCULATE( [Total Titles], REMOVEFILTERS( BridgeCountry ) ),
\t\t    0
\t\t) * 100
\t\tlineageTag: {uuid.uuid4()}
\t\tformatString: 0.0"%"

\t/// Genre share of titles added in the filtered year
\t/// Use in a matrix: Year on rows, Genre on columns
\tmeasure 'Genre Share of Year %' =
\t\tVAR TitlesThisYear =
\t\t    CALCULATE(
\t\t        DISTINCTCOUNT( Titles[show_id] ),
\t\t        ALLSELECTED( BridgeGenre[genre] )
\t\t    )
\t\tRETURN
\t\t    DIVIDE( DISTINCTCOUNT( Titles[show_id] ), TitlesThisYear, 0 ) * 100
\t\tlineageTag: {uuid.uuid4()}
\t\tformatString: 0.00"%"

\t/// Dynamic label for page titles showing selected year range
\tmeasure 'Selected Year Label' =
\t\tVAR MinY = MIN( Titles[year_added] )
\t\tVAR MaxY = MAX( Titles[year_added] )
\t\tRETURN
\t\t    IF( MinY = MaxY,
\t\t        FORMAT( MinY, "0" ),
\t\t        FORMAT( MinY, "0" ) & "–" & FORMAT( MaxY, "0" )
\t\t    )
\t\tlineageTag: {uuid.uuid4()}

\tpartition _Measures-partition
\t\tmode: import
\t\tsource
\t\t\ttype: m
\t\t\texpression =
\t\t\t\tTable.FromRows({{  }}, type table [_dummy = text])
""")

# ══════════════════════════════════════════════════════════════════════════════
# REPORT
# ══════════════════════════════════════════════════════════════════════════════
RPT = root / f"{NAME}.Report"
platform(RPT, "Report", NAME)

jw(RPT / "definition.pbir", {
    "$schema": S_PBIR,
    "version": "4.0",
    "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}},
})

jw(RPT / "definition" / "version.json", {
    "$schema": S_VER,
    "version": "2.0.0"
})

# ── Netflix Dark theme ────────────────────────────────────────────────────────
jw(RPT / "StaticResources" / "SharedResources" / "BaseThemes" / "NetflixDark.json", {
    "name": "NetflixDark",
    "dataColors": ["#E50914", "#B81D24", "#B3B3B3", "#E5E5E5", "#831010", "#8B8B8B",
                   "#FF6B6B", "#CC0000"],
    "background": "#141414",
    "foreground": "#FFFFFF",
    "tableAccent": "#E50914",
    "good": "#46D369",
    "neutral": "#F5A623",
    "bad": "#E50914",
    "maximum": "#E50914",
    "minimum": "#141414",
    "null": "#2A2A2A",
    "visualStyles": {
        "*": {
            "*": {
                "background": [{"color": {"solid": {"color": "#1E1E1E"}}}],
                "title": [{"fontColor": {"solid": {"color": "#FFFFFF"}},
                           "fontSize": 11}],
                "labels": [{"color": {"solid": {"color": "#B3B3B3"}}}]
            }
        }
    }
})

# ── report.json ───────────────────────────────────────────────────────────────
jw(RPT / "definition" / "report.json", {
    "$schema": S_REPORT,
    "themeCollection": {
        "baseTheme": {
            "name": "NetflixDark",
            "type": "SharedResources",
            "reportVersionAtImport": VERSIONS
        }
    },
    "resourcePackages": [{
        "name": "SharedResources",
        "type": "SharedResources",
        "items": [{
            "name": "NetflixDark",
            "path": "BaseThemes/NetflixDark.json",
            "type": "BaseTheme"
        }]
    }],
    "settings": {
        "useStylableVisualContainerHeader": True,
    }
})

# ── pages.json ────────────────────────────────────────────────────────────────
jw(RPT / "definition" / "pages" / "pages.json", {
    "$schema": S_PAGES,
    "pageOrder": [P1, P2, P3],
    "activePageName": P1,
})

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — Executive Content Overview
# ══════════════════════════════════════════════════════════════════════════════
# Visual helper: returns a minimal visual config dict
def visual(vis_type, x, y, w, h, config):
    return {
        "name": str(uuid.uuid4()).replace("-","")[:20],
        "position": {"x": x, "y": y, "width": w, "height": h,
                     "tabOrder": 1000},
        "visual": {"visualType": vis_type, **config}
    }

def card_cfg(measure_name, title, fmt=None):
    return {
        "query": {
            "queryState": {
                "Values": {"projections": [{
                    "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                         "Property": measure_name}},
                    "queryRef": f"_Measures.{measure_name}"
                }]}
            }
        },
        "vcObjects": {
            "title": [{"properties": {"text": {"expr": {"Literal": {"Value": f"'{title}'"}}}}}]
        }
    }

P1_DIR = RPT / "definition" / "pages" / P1
jw(P1_DIR / "page.json", {
    "$schema": S_PAGE,
    "name": P1,
    "displayName": "Executive Content Overview",
    "displayOption": "FitToPage",
    "width": 1280,
    "height": 720,
    "background": {"color": {"value": "#141414"}, "transparency": 0},
    "visuals": [
        # ── KPI Cards row ──────────────────────────────────────────────────
        {
            "name": "card_total_titles",
            "position": {"x": 20, "y": 60, "width": 190, "height": 90, "tabOrder": 100},
            "visual": {
                "visualType": "card",
                "query": {"queryState": {"Values": {"projections": [{
                    "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                         "Property": "Total Titles"}},
                    "queryRef": "_Measures.Total Titles"
                }]}}},
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Total Titles'"}}}}}]}
            }
        },
        {
            "name": "card_movies",
            "position": {"x": 220, "y": 60, "width": 190, "height": 90, "tabOrder": 101},
            "visual": {
                "visualType": "card",
                "query": {"queryState": {"Values": {"projections": [{
                    "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                         "Property": "Total Movies"}},
                    "queryRef": "_Measures.Total Movies"
                }]}}},
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Movies'"}}}}}]}
            }
        },
        {
            "name": "card_tvshows",
            "position": {"x": 420, "y": 60, "width": 190, "height": 90, "tabOrder": 102},
            "visual": {
                "visualType": "card",
                "query": {"queryState": {"Values": {"projections": [{
                    "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                         "Property": "Total TV Shows"}},
                    "queryRef": "_Measures.Total TV Shows"
                }]}}},
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'TV Shows'"}}}}}]}
            }
        },
        {
            "name": "card_countries",
            "position": {"x": 620, "y": 60, "width": 190, "height": 90, "tabOrder": 103},
            "visual": {
                "visualType": "card",
                "query": {"queryState": {"Values": {"projections": [{
                    "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                         "Property": "Distinct Countries"}},
                    "queryRef": "_Measures.Distinct Countries"
                }]}}},
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Producing Countries'"}}}}}]}
            }
        },
        {
            "name": "card_movie_pct",
            "position": {"x": 820, "y": 60, "width": 190, "height": 90, "tabOrder": 104},
            "visual": {
                "visualType": "card",
                "query": {"queryState": {"Values": {"projections": [{
                    "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                         "Property": "Movie %"}},
                    "queryRef": "_Measures.Movie %"
                }]}}},
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Movie Share'"}}}}}]}
            }
        },
        # ── Year slicer ────────────────────────────────────────────────────
        {
            "name": "slicer_year",
            "position": {"x": 1050, "y": 60, "width": 210, "height": 80, "tabOrder": 110},
            "visual": {
                "visualType": "slicer",
                "query": {"queryState": {"Y": {"projections": [{
                    "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                        "Property": "year_added"}},
                    "queryRef": "Titles.year_added"
                }]}}},
                "singleVisual": {"objects": {
                    "data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Between'"}}}}}]
                }}
            }
        },
        # ── Type slicer ────────────────────────────────────────────────────
        {
            "name": "slicer_type",
            "position": {"x": 1050, "y": 150, "width": 210, "height": 70, "tabOrder": 111},
            "visual": {
                "visualType": "slicer",
                "query": {"queryState": {"Y": {"projections": [{
                    "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                        "Property": "type"}},
                    "queryRef": "Titles.type"
                }]}}}
            }
        },
        # ── Stacked bar: titles added by year ──────────────────────────────
        {
            "name": "bar_yearly",
            "position": {"x": 20, "y": 165, "width": 650, "height": 240, "tabOrder": 120},
            "visual": {
                "visualType": "barChart",
                "query": {"queryState": {
                    "Category": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                             "Property": "year_added"}},
                        "queryRef": "Titles.year_added"
                    }]},
                    "Series": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                             "Property": "type"}},
                        "queryRef": "Titles.type"
                    }]},
                    "Y": {"projections": [{
                        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                             "Property": "Total Titles"}},
                        "queryRef": "_Measures.Total Titles"
                    }]}
                }},
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Titles Added by Year (2021 = Jan–Sept only)'"}}}}}]}
            }
        },
        # ── Donut: Movie vs TV mix ─────────────────────────────────────────
        {
            "name": "donut_mix",
            "position": {"x": 680, "y": 165, "width": 230, "height": 240, "tabOrder": 130},
            "visual": {
                "visualType": "donutChart",
                "query": {"queryState": {
                    "Category": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                             "Property": "type"}},
                        "queryRef": "Titles.type"
                    }]},
                    "Y": {"projections": [{
                        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                             "Property": "Total Titles"}},
                        "queryRef": "_Measures.Total Titles"
                    }]}
                }},
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Content Mix'"}}}}}]}
            }
        },
        # ── Horizontal bar: top genres ─────────────────────────────────────
        {
            "name": "bar_genres",
            "position": {"x": 20, "y": 420, "width": 1020, "height": 280, "tabOrder": 140},
            "visual": {
                "visualType": "barChart",
                "query": {"queryState": {
                    "Category": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "BridgeGenre"}},
                                             "Property": "genre"}},
                        "queryRef": "BridgeGenre.genre"
                    }]},
                    "Y": {"projections": [{
                        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                             "Property": "Total Titles"}},
                        "queryRef": "_Measures.Total Titles"
                    }]}
                }},
                "filters": [{
                    "name": "TopN_genres",
                    "filter": {
                        "TopN": {
                            "TopItems": 15,
                            "DataQueryName": "_Measures.Total Titles",
                            "GroupItems": ["BridgeGenre.genre"]
                        }
                    }
                }],
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Top 15 Genres (Distinct Title Count)'"}}}}}]}
            }
        },
        # ── Page title text ────────────────────────────────────────────────
        {
            "name": "page_title_p1",
            "position": {"x": 20, "y": 10, "width": 600, "height": 40, "tabOrder": 1},
            "visual": {
                "visualType": "textbox",
                "vcObjects": {"general": [{"properties": {
                    "paragraphs": [{"textRuns": [{
                        "value": "Executive Content Overview",
                        "textRunStyle": {"fontSize": 20, "bold": True,
                                        "fontColor": {"solid": {"color": "#FFFFFF"}}}
                    }]}]
                }}]}
            }
        },
        # ── Data note text ─────────────────────────────────────────────────
        {
            "name": "data_note_p1",
            "position": {"x": 20, "y": 695, "width": 1240, "height": 20, "tabOrder": 200},
            "visual": {
                "visualType": "textbox",
                "vcObjects": {"general": [{"properties": {
                    "paragraphs": [{"textRuns": [{
                        "value": "Dataset: Netflix catalogue snapshot ~Sept 2021 (8,807 titles). Source: Kaggle / Shivam Bansal. 'country' = producing country, not viewer location.",
                        "textRunStyle": {"fontSize": 8, "fontColor": {"solid": {"color": "#8B8B8B"}}}
                    }]}]
                }}]}
            }
        }
    ]
})

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — Regional Content Intelligence
# ══════════════════════════════════════════════════════════════════════════════
P2_DIR = RPT / "definition" / "pages" / P2
jw(P2_DIR / "page.json", {
    "$schema": S_PAGE,
    "name": P2,
    "displayName": "Regional Content Intelligence",
    "displayOption": "FitToPage",
    "width": 1280,
    "height": 720,
    "background": {"color": {"value": "#141414"}, "transparency": 0},
    "visuals": [
        # ── Page title ─────────────────────────────────────────────────────
        {
            "name": "page_title_p2",
            "position": {"x": 20, "y": 10, "width": 700, "height": 40, "tabOrder": 1},
            "visual": {
                "visualType": "textbox",
                "vcObjects": {"general": [{"properties": {
                    "paragraphs": [{"textRuns": [{
                        "value": "Regional Content Intelligence",
                        "textRunStyle": {"fontSize": 20, "bold": True,
                                        "fontColor": {"solid": {"color": "#FFFFFF"}}}
                    }]}]
                }}]}
            }
        },
        # ── Country note ───────────────────────────────────────────────────
        {
            "name": "country_note",
            "position": {"x": 20, "y": 55, "width": 700, "height": 20, "tabOrder": 2},
            "visual": {
                "visualType": "textbox",
                "vcObjects": {"general": [{"properties": {
                    "paragraphs": [{"textRuns": [{
                        "value": "⚠ Producing country = where the title was made. It does NOT mean the title is available in that country.",
                        "textRunStyle": {"fontSize": 9, "italic": True,
                                        "fontColor": {"solid": {"color": "#F5A623"}}}
                    }]}]
                }}]}
            }
        },
        # ── KPI: Top5 share ────────────────────────────────────────────────
        {
            "name": "card_top5_share",
            "position": {"x": 20, "y": 80, "width": 220, "height": 100, "tabOrder": 100},
            "visual": {
                "visualType": "card",
                "query": {"queryState": {"Values": {"projections": [{
                    "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                         "Property": "Top5 Country Share %"}},
                    "queryRef": "_Measures.Top5 Country Share %"
                }]}}},
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Top 5 Countries Share'"}}}}}]}
            }
        },
        # ── Country slicer ─────────────────────────────────────────────────
        {
            "name": "slicer_country",
            "position": {"x": 1050, "y": 60, "width": 210, "height": 150, "tabOrder": 110},
            "visual": {
                "visualType": "slicer",
                "query": {"queryState": {"Y": {"projections": [{
                    "field": {"Column": {"Expression": {"SourceRef": {"Entity": "BridgeCountry"}},
                                        "Property": "country"}},
                    "queryRef": "BridgeCountry.country"
                }]}}}
            }
        },
        # ── Horizontal bar: country distribution ───────────────────────────
        {
            "name": "bar_countries",
            "position": {"x": 250, "y": 80, "width": 500, "height": 300, "tabOrder": 120},
            "visual": {
                "visualType": "barChart",
                "query": {"queryState": {
                    "Category": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "BridgeCountry"}},
                                             "Property": "country"}},
                        "queryRef": "BridgeCountry.country"
                    }]},
                    "Y": {"projections": [{
                        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                             "Property": "Total Titles"}},
                        "queryRef": "_Measures.Total Titles"
                    }]}
                }},
                "filters": [{
                    "name": "excl_unknown",
                    "filter": {"Not": {"filter": {"Comparison": {
                        "ComparisonKind": 0,
                        "Left": {"Column": {"Expression": {"SourceRef": {"Entity": "BridgeCountry"}},
                                            "Property": "country"}},
                        "Right": {"Literal": {"Value": "'Unknown'"}}
                    }}}}
                }],
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Top 20 Producing Countries'"}}}}}]}
            }
        },
        # ── Matrix: country × genre ────────────────────────────────────────
        {
            "name": "matrix_country_genre",
            "position": {"x": 20, "y": 390, "width": 760, "height": 310, "tabOrder": 130},
            "visual": {
                "visualType": "tableEx",
                "query": {"queryState": {
                    "Rows": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "BridgeCountry"}},
                                             "Property": "country"}},
                        "queryRef": "BridgeCountry.country"
                    }]},
                    "Columns": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "BridgeGenre"}},
                                             "Property": "genre"}},
                        "queryRef": "BridgeGenre.genre"
                    }]},
                    "Values": {"projections": [{
                        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                             "Property": "Total Titles"}},
                        "queryRef": "_Measures.Total Titles"
                    }]}
                }},
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Country × Genre Matrix (Top 10 Countries)'"}}}}}]}
            }
        },
        # ── 100% stacked bar: rating mix by country ────────────────────────
        {
            "name": "bar_rating_country",
            "position": {"x": 790, "y": 390, "width": 470, "height": 310, "tabOrder": 140},
            "visual": {
                "visualType": "hundredPercentStackedBarChart",
                "query": {"queryState": {
                    "Category": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "BridgeCountry"}},
                                             "Property": "country"}},
                        "queryRef": "BridgeCountry.country"
                    }]},
                    "Series": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                             "Property": "rating_group"}},
                        "queryRef": "Titles.rating_group"
                    }]},
                    "Y": {"projections": [{
                        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                             "Property": "Total Titles"}},
                        "queryRef": "_Measures.Total Titles"
                    }]}
                }},
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Maturity Rating Mix by Country'"}}}}}]}
            }
        },
        # ── Data note ──────────────────────────────────────────────────────
        {
            "name": "data_note_p2",
            "position": {"x": 20, "y": 700, "width": 1240, "height": 15, "tabOrder": 200},
            "visual": {
                "visualType": "textbox",
                "vcObjects": {"general": [{"properties": {
                    "paragraphs": [{"textRuns": [{
                        "value": "831 titles have no country recorded (shown as 'Unknown') and are excluded from country analyses. Genre gaps are hypotheses only — no demand data available.",
                        "textRunStyle": {"fontSize": 8, "fontColor": {"solid": {"color": "#8B8B8B"}}}
                    }]}]
                }}]}
            }
        }
    ]
})

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — Acquisition & Content Strategy
# ══════════════════════════════════════════════════════════════════════════════
P3_DIR = RPT / "definition" / "pages" / P3
jw(P3_DIR / "page.json", {
    "$schema": S_PAGE,
    "name": P3,
    "displayName": "Acquisition & Content Strategy",
    "displayOption": "FitToPage",
    "width": 1280,
    "height": 720,
    "background": {"color": {"value": "#141414"}, "transparency": 0},
    "visuals": [
        # ── Page title ─────────────────────────────────────────────────────
        {
            "name": "page_title_p3",
            "position": {"x": 20, "y": 10, "width": 700, "height": 40, "tabOrder": 1},
            "visual": {
                "visualType": "textbox",
                "vcObjects": {"general": [{"properties": {
                    "paragraphs": [{"textRuns": [{
                        "value": "Acquisition & Content Strategy",
                        "textRunStyle": {"fontSize": 20, "bold": True,
                                        "fontColor": {"solid": {"color": "#FFFFFF"}}}
                    }]}]
                }}]}
            }
        },
        # ── Year slicer ────────────────────────────────────────────────────
        {
            "name": "slicer_year_p3",
            "position": {"x": 1050, "y": 60, "width": 210, "height": 70, "tabOrder": 110},
            "visual": {
                "visualType": "slicer",
                "query": {"queryState": {"Y": {"projections": [{
                    "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                        "Property": "year_added"}},
                    "queryRef": "Titles.year_added"
                }]}}},
                "singleVisual": {"objects": {
                    "data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Between'"}}}}}]
                }}
            }
        },
        # ── Type slicer ────────────────────────────────────────────────────
        {
            "name": "slicer_type_p3",
            "position": {"x": 1050, "y": 140, "width": 210, "height": 70, "tabOrder": 111},
            "visual": {
                "visualType": "slicer",
                "query": {"queryState": {"Y": {"projections": [{
                    "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                        "Property": "type"}},
                    "queryRef": "Titles.type"
                }]}}}
            }
        },
        # ── Bar: Release-to-add lag by genre ──────────────────────────────
        {
            "name": "bar_lag_genre",
            "position": {"x": 20, "y": 60, "width": 500, "height": 300, "tabOrder": 120},
            "visual": {
                "visualType": "barChart",
                "query": {"queryState": {
                    "Category": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "BridgeGenre"}},
                                             "Property": "genre"}},
                        "queryRef": "BridgeGenre.genre"
                    }]},
                    "Y": {"projections": [{
                        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                             "Property": "Median Lag Years"}},
                        "queryRef": "_Measures.Median Lag Years"
                    }]}
                }},
                "filters": [{
                    "name": "excl_missing_lag",
                    "filter": {"Not": {"filter": {"Comparison": {
                        "ComparisonKind": 0,
                        "Left": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                            "Property": "lag_flag"}},
                        "Right": {"Literal": {"Value": "'ok'"}}
                    }}}}
                }],
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Release-to-Add Lag by Genre (Median Years)'"}}}}}]}
            }
        },
        # ── Line chart: genre share by year ───────────────────────────────
        {
            "name": "line_genre_share",
            "position": {"x": 530, "y": 60, "width": 500, "height": 300, "tabOrder": 130},
            "visual": {
                "visualType": "lineChart",
                "query": {"queryState": {
                    "Category": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                             "Property": "year_added"}},
                        "queryRef": "Titles.year_added"
                    }]},
                    "Series": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "BridgeGenre"}},
                                             "Property": "genre"}},
                        "queryRef": "BridgeGenre.genre"
                    }]},
                    "Y": {"projections": [{
                        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                             "Property": "Genre Share of Year %"}},
                        "queryRef": "_Measures.Genre Share of Year %"
                    }]}
                }},
                "filters": [{
                    "name": "excl_2021",
                    "filter": {"Not": {"filter": {"Comparison": {
                        "ComparisonKind": 0,
                        "Left": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                            "Property": "year_added"}},
                        "Right": {"Literal": {"Value": "2021L"}}
                    }}}}
                }],
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Genre Share of Annual Additions (2014–2020, excl. 2021)'"}}}}}]}
            }
        },
        # ── Bar: movie duration distribution ─────────────────────────────
        {
            "name": "bar_duration",
            "position": {"x": 20, "y": 375, "width": 380, "height": 250, "tabOrder": 140},
            "visual": {
                "visualType": "columnChart",
                "query": {"queryState": {
                    "Category": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                             "Property": "Duration Bucket"}},
                        "queryRef": "Titles.Duration Bucket"
                    }]},
                    "Y": {"projections": [{
                        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                             "Property": "Total Movies"}},
                        "queryRef": "_Measures.Total Movies"
                    }]}
                }},
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Movie Runtime Distribution'"}}}}}]}
            }
        },
        # ── Bar: TV seasons ───────────────────────────────────────────────
        {
            "name": "bar_seasons",
            "position": {"x": 420, "y": 375, "width": 380, "height": 250, "tabOrder": 150},
            "visual": {
                "visualType": "columnChart",
                "query": {"queryState": {
                    "Category": {"projections": [{
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                             "Property": "tv_seasons"}},
                        "queryRef": "Titles.tv_seasons"
                    }]},
                    "Y": {"projections": [{
                        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}},
                                             "Property": "Total TV Shows"}},
                        "queryRef": "_Measures.Total TV Shows"
                    }]}
                }},
                "filters": [{
                    "name": "max_10_seasons",
                    "filter": {"LessThanOrEqual": {
                        "Left": {"Column": {"Expression": {"SourceRef": {"Entity": "Titles"}},
                                            "Property": "tv_seasons"}},
                        "Right": {"Literal": {"Value": "10D"}}
                    }}
                }],
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'TV Show Season Count Distribution'"}}}}}]}
            }
        },
        # ── Table: opportunity summary ─────────────────────────────────────
        {
            "name": "table_opps",
            "position": {"x": 820, "y": 375, "width": 440, "height": 250, "tabOrder": 160},
            "visual": {
                "visualType": "tableEx",
                "query": {"queryState": {
                    "Values": {"projections": [
                        {"field": {"Column": {"Expression": {"SourceRef": {"Entity": "OpportunitySummary"}},
                                             "Property": "Theme"}},
                         "queryRef": "OpportunitySummary.Theme"},
                        {"field": {"Column": {"Expression": {"SourceRef": {"Entity": "OpportunitySummary"}},
                                             "Property": "Signal"}},
                         "queryRef": "OpportunitySummary.Signal"},
                        {"field": {"Column": {"Expression": {"SourceRef": {"Entity": "OpportunitySummary"}},
                                             "Property": "Limitation"}},
                         "queryRef": "OpportunitySummary.Limitation"}
                    ]}
                }},
                "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": "'Content Opportunity Hypotheses'"}}}}}]}
            }
        },
        # ── Lag metric note ────────────────────────────────────────────────
        {
            "name": "lag_note",
            "position": {"x": 20, "y": 630, "width": 1240, "height": 20, "tabOrder": 200},
            "visual": {
                "visualType": "textbox",
                "vcObjects": {"general": [{"properties": {
                    "paragraphs": [{"textRuns": [{
                        "value": "Release-to-add lag = year added to Netflix minus original release year. It measures catalogue timing only — NOT when Netflix signed a licensing or acquisition deal.",
                        "textRunStyle": {"fontSize": 8, "italic": True,
                                        "fontColor": {"solid": {"color": "#F5A623"}}}
                    }]}]
                }}]}
            }
        },
        {
            "name": "data_note_p3",
            "position": {"x": 20, "y": 700, "width": 1240, "height": 15, "tabOrder": 201},
            "visual": {
                "visualType": "textbox",
                "vcObjects": {"general": [{"properties": {
                    "paragraphs": [{"textRuns": [{
                        "value": "2021 excluded from genre share trend (partial year — Jan to Sept only). 14 rows with negative lag (data errors) excluded from lag charts.",
                        "textRunStyle": {"fontSize": 8, "fontColor": {"solid": {"color": "#8B8B8B"}}}
                    }]}]
                }}]}
            }
        }
    ]
})

# ── Add OpportunitySummary table to SemanticModel ─────────────────────────────
opp_path = (BASE / "data" / "cleaned" / "opportunity_summary.csv").as_posix()
tw(TBLS / "OpportunitySummary.tmdl",
f"""table OpportunitySummary
\tlineageTag: {uuid.uuid4()}

\tcolumn Theme
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: Theme

\tcolumn Signal
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: Signal

\tcolumn Evidence
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: Evidence

\tcolumn 'Possible Action'
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: Possible Action

\tcolumn Limitation
\t\tdataType: string
\t\tlineageTag: {uuid.uuid4()}
\t\tsummarizeBy: none
\t\tsourceColumn: Limitation

\tpartition OpportunitySummary-partition
\t\tmode: import
\t\tsource
\t\t\ttype: m
\t\t\texpression =
\t\t\t\tlet
\t\t\t\t    Source = Csv.Document(
\t\t\t\t        File.Contents("{opp_path}"),
\t\t\t\t        [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
\t\t\t\t    ),
\t\t\t\t    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
\t\t\t\t    Typed = Table.TransformColumnTypes(Headers, {{
\t\t\t\t        {{"Theme", type text}},
\t\t\t\t        {{"Signal", type text}},
\t\t\t\t        {{"Evidence", type text}},
\t\t\t\t        {{"Possible Action", type text}},
\t\t\t\t        {{"Limitation", type text}}
\t\t\t\t    }})
\t\t\t\tin
\t\t\t\t    Typed
""")

print("✓ .pbip project written successfully")
print(f"\nProject root: {root}")
print("\nFiles created:")
for f in sorted(root.rglob("*")):
    if f.is_file():
        rel = f.relative_to(root)
        print(f"  {rel}")
