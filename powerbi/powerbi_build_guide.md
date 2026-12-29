# Power BI Build Guide — Netflix Content Strategy Analytics
## Data Model, DAX Measures & 3-Page Dashboard

> **Important:** Power BI `.pbix` files cannot be created programmatically.
> This guide gives you exact, step-by-step instructions to build the full model
> from the cleaned CSV files produced by the Python script.
> Every measure, layout decision and formatting instruction is documented here.

---

## STEP 1: Import Data

**Home → Get Data → Text/CSV** — import these three files:

| Load As | File |
|---------|------|
| `Titles` | `data/cleaned/netflix_titles_clean.csv` |
| `BridgeGenre` | `data/cleaned/bridge_title_genre.csv` |
| `BridgeCountry` | `data/cleaned/bridge_title_country.csv` |

**Power Query transformations** (Apply before closing):

### Titles table
- `year_added` → change type to **Whole Number** (not Decimal)
- `month_added` → **Whole Number**
- `release_year` → **Whole Number**
- `movie_duration_min` → **Decimal Number**
- `tv_seasons` → **Whole Number**
- `years_to_add` → **Decimal Number**
- `date_added_parsed` → **Date**
- Filter out rows where `type` is not "Movie" or "TV Show" (sanity check — should be 0 rows)

### BridgeGenre table
- Keep all three columns: `show_id`, `genre`, `genre_id`

### BridgeCountry table
- Keep both columns: `show_id`, `country`

---

## STEP 2: Build the Data Model

Go to **Model view**.

**Create these relationships (all Many-to-One, single direction):**

```
Titles.show_id  ──→  BridgeGenre.show_id    (1:Many, active)
Titles.show_id  ──→  BridgeCountry.show_id  (1:Many, active)
```

No date dimension table is strictly required — `year_added` and `month_added`
integer columns in `Titles` are sufficient for the three pages. If you want
month-ordering slicers, add a small Date table (instructions below).

**Optional Date dimension table:**
In Power Query → New Source → Enter Data:

| MonthNum | MonthName | Quarter |
|----------|-----------|---------|
| 1 | January | Q1 |
| 2 | February | Q1 |
| ... | ... | ... |
| 12 | December | Q4 |

Relate: `Titles.month_added` → `DateDim.MonthNum` (Many-to-One).

---

## STEP 3: DAX Measures

Create a dedicated table: **Modeling → New Table** → `_Measures` (empty table as a container).

Paste each measure into **Modeling → New Measure**, selecting `_Measures` as the home table.

---

### CORE COUNTING MEASURES
*(Use these everywhere — they always give distinct title counts)*

```dax
-- Total number of distinct titles currently in view
Total Titles =
DISTINCTCOUNT( Titles[show_id] )
```

```dax
-- Movies only
Total Movies =
CALCULATE(
    DISTINCTCOUNT( Titles[show_id] ),
    Titles[type] = "Movie"
)
```

```dax
-- TV Shows only
Total TV Shows =
CALCULATE(
    DISTINCTCOUNT( Titles[show_id] ),
    Titles[type] = "TV Show"
)
```

```dax
-- Producing countries with known country (excludes Unknown)
Distinct Countries =
CALCULATE(
    DISTINCTCOUNT( BridgeCountry[country] ),
    BridgeCountry[country] <> "Unknown"
)
```

---

### RATIO MEASURES

```dax
Movie % =
DIVIDE(
    [Total Movies],
    [Total Titles],
    0
) * 100
```

```dax
TV Show % =
DIVIDE(
    [Total TV Shows],
    [Total Titles],
    0
) * 100
```

---

### DURATION MEASURES

```dax
-- Median movie runtime in minutes (excludes TV Shows and nulls)
Median Movie Duration =
CALCULATE(
    MEDIANX( Titles, Titles[movie_duration_min] ),
    Titles[type] = "Movie",
    NOT ISBLANK( Titles[movie_duration_min] )
)
```

```dax
-- Median TV Show season count
Median TV Seasons =
CALCULATE(
    MEDIANX( Titles, Titles[tv_seasons] ),
    Titles[type] = "TV Show",
    NOT ISBLANK( Titles[tv_seasons] )
)
```

---

### RELEASE-TO-ADD LAG MEASURES

```dax
-- Median release-to-add lag (excludes data errors and missing dates)
Median Lag Years =
CALCULATE(
    MEDIANX( Titles, Titles[years_to_add] ),
    Titles[lag_flag] = "ok",
    NOT ISBLANK( Titles[years_to_add] )
)
```

```dax
-- Average lag (use alongside median to flag distribution skew)
Avg Lag Years =
CALCULATE(
    AVERAGEX( Titles, Titles[years_to_add] ),
    Titles[lag_flag] = "ok",
    NOT ISBLANK( Titles[years_to_add] )
)
```

---

### SOURCING CONCENTRATION MEASURES

```dax
-- Titles from the top-5 producing countries (by title count)
-- Uses TOPN to dynamically identify top 5 regardless of filter
Top5 Country Titles =
VAR Top5 =
    TOPN(
        5,
        ALLSELECTED( BridgeCountry[country] ),
        CALCULATE( DISTINCTCOUNT( BridgeCountry[show_id] ) ),
        DESC
    )
RETURN
    CALCULATE(
        DISTINCTCOUNT( Titles[show_id] ),
        KEEPFILTERS( BridgeCountry[country] IN Top5 )
    )
```

```dax
-- Share of catalogue from top 5 countries
Top5 Country Share % =
DIVIDE(
    [Top5 Country Titles],
    CALCULATE( [Total Titles], REMOVEFILTERS( BridgeCountry ) ),
    0
) * 100
```

---

### GENRE SHARE MEASURE (for genre trend charts)

```dax
-- Genre share of titles added in a given year
-- Use in a matrix with Year on rows, Genre on columns
Genre Share of Year % =
VAR TitlesThisYear =
    CALCULATE(
        DISTINCTCOUNT( Titles[show_id] ),
        ALLSELECTED( BridgeGenre[genre] )
    )
RETURN
    DIVIDE(
        DISTINCTCOUNT( Titles[show_id] ),
        TitlesThisYear,
        0
    ) * 100
```

---

### DYNAMIC TITLE MEASURES (for dashboard page titles)

```dax
-- Shows selected year range in page titles
Selected Year Label =
VAR MinY = MIN( Titles[year_added] )
VAR MaxY = MAX( Titles[year_added] )
RETURN
    IF( MinY = MaxY,
        FORMAT( MinY, "0" ),
        FORMAT( MinY, "0" ) & "–" & FORMAT( MaxY, "0" )
    )
```

---

## STEP 4: Page Formatting Setup

**File → Options and Settings → Options → Report Settings:**
- Canvas background: `#141414` (Netflix black)
- Default font: Segoe UI

**Theme colours (used consistently across all pages):**

| Token | Hex | Use |
|-------|-----|-----|
| Background | `#141414` | Canvas, card backgrounds |
| Charcoal | `#1E1E1E` | Slicer / visual backgrounds |
| Red | `#E50914` | Key KPI callouts, bar highlights |
| Light grey | `#B3B3B3` | Secondary text, gridlines |
| White | `#FFFFFF` | Primary data labels, titles |
| Red 2 | `#B81D24` | Second data series, hover |

Apply a custom theme JSON: **View → Themes → Customize current theme** — paste:

```json
{
  "name": "Netflix Dark",
  "dataColors": ["#E50914","#B81D24","#B3B3B3","#E5E5E5","#831010","#8B8B8B"],
  "background": "#141414",
  "foreground": "#FFFFFF",
  "tableAccent": "#E50914"
}
```

---

## STEP 5: Page 1 — Executive Content Overview

**Business question:** What does the catalogue look like, and how has it changed?

**Canvas size:** 1280 × 720px

### Layout (approximate positions):

```
┌─────────────────────────────────────────────────────────┐
│  [PAGE TITLE]  Netflix Content Catalogue Overview       │
│                                        [YEAR SLICER]    │
│                                        [TYPE SLICER]    │
├──────────┬──────────┬──────────┬──────────┬────────────┤
│  TOTAL   │  MOVIES  │  TV SHOWS│  COUNTRIES│   MOVIE%  │
│  TITLES  │          │          │  (known) │  vs TV%   │
│  8,807   │  6,131   │  2,676   │  122     │  70 / 30  │
├──────────┴──────────┴──────────┴──────────┴────────────┤
│                                                         │
│  [CLUSTERED BAR: Titles Added by Year, 2008–2021]       │
│   Movies (red), TV Shows (grey) stacked by year         │
│   Data label on 2021: "Partial year – Jan to Sept"      │
│                                                         │
├─────────────────────────────┬───────────────────────────┤
│                             │                           │
│  [DONUT: Movie vs TV mix]   │  [BAR: Top 15 Genres]     │
│   Movie = red               │   Sort descending         │
│   TV Show = grey            │   X axis = Distinct count │
│                             │   Red highlight top bar   │
└─────────────────────────────┴───────────────────────────┘
```

### Visuals to add:

1. **Card** — `[Total Titles]` — white large font on charcoal background
2. **Card** — `[Total Movies]`
3. **Card** — `[Total TV Shows]`
4. **Card** — `[Distinct Countries]`
5. **Card** — `[Movie %]` formatted as "69.6%"
6. **Stacked Bar Chart:**
   - X axis: `year_added`
   - Y axis: `Total Titles`
   - Legend: `type`
   - Colours: Movie = `#E50914`, TV Show = `#B3B3B3`
   - Add a constant line at 2020/2021 boundary
   - Data label on 2021 bar: add text box note "2021 partial"
7. **Donut Chart:**
   - Values: `Total Titles`
   - Legend: `type`
   - Colours as above
   - Center label: `[Total Titles]`
8. **Bar Chart (horizontal):**
   - Axis: `BridgeGenre[genre]`
   - Values: `DISTINCTCOUNT(Titles[show_id])` — use measure `Total Titles`
   - Sort: Descending
   - Top N filter: 15

**Slicers (top right):**
- `Titles[year_added]` — Slider style (range: 2008–2021)
- `Titles[type]` — Dropdown or tile style

**Page title text box:** "Executive Content Overview" in white Segoe UI 20pt

---

## STEP 6: Page 2 — Regional Content Intelligence

**Business question:** Which producing countries contribute to the catalogue, and how concentrated is sourcing?

### Layout:

```
┌─────────────────────────────────────────────────────────┐
│  [PAGE TITLE]  Regional Content Intelligence            │
│                                    [COUNTRY SLICER]     │
├──────────────┬───────────────────────────────────────────┤
│              │  [TREEMAP or BAR: Country Distribution]  │
│  [DONUT or   │  Top 20 countries by title count         │
│   KPI CARD:  │  Tooltip: Country, count, % of catalogue │
│  Top 5 share]│                                          │
├──────────────┴───────────────────────────────────────────┤
│                                                         │
│  [MATRIX: Country × Genre — top 10 countries, all genres]│
│   Rows: country  Cols: genre  Values: Title count        │
│   Conditional formatting: heat map (white → red)        │
│                                                         │
├──────────────────────────┬──────────────────────────────┤
│  [100% Stacked Bar:       │  [TABLE: Content Gaps        │
│   Rating mix by country] │   country | genre | gap_pp]  │
│   Kids/Family/Teen/Adult  │   Filter: gap_pp < -5        │
└──────────────────────────┴──────────────────────────────┘
```

### Visuals to add:

1. **Card** — `[Top5 Country Share %]` — format "80.0% from top 5 countries"
2. **Bar Chart (horizontal):**
   - Axis: `BridgeCountry[country]`
   - Values: `Total Titles`
   - Tooltip: also show `Movie %`, `TV Show %`
   - Top N filter: 20, excluding "Unknown"
3. **Matrix:**
   - Rows: `BridgeCountry[country]` (Top N 10, exclude Unknown)
   - Columns: `BridgeGenre[genre]`
   - Values: `Total Titles`
   - Conditional formatting on values: white-to-red background colour scale
4. **100% Stacked Bar:**
   - Axis: `BridgeCountry[country]` (Top N 10)
   - Values: `Total Titles`
   - Legend: `Titles[rating_group]`
   - Sort by Adult % descending
5. **Table** (Content Gaps):
   - Build a calculated table in DAX using the gap logic, or pull directly from
     the SQL query 14 results exported to CSV. See DAX table below.

**Content Gap table (DAX calculated table — optional):**
```dax
-- Creates a table of potential genre gaps for top 5 countries
-- Compare each country's genre share vs global genre share
ContentGaps =
VAR GlobalTotal = COUNTROWS( BridgeGenre )
VAR GlobalGenre =
    ADDCOLUMNS(
        SUMMARIZE( BridgeGenre, BridgeGenre[genre] ),
        "GlobalPct", CALCULATE( COUNTROWS(BridgeGenre) ) / GlobalTotal * 100
    )
-- For simplicity, export query 14 output from SQL as a CSV and import it
-- as a separate table named "GapAnalysis"
RETURN GlobalGenre
```

**Easier approach:** Run SQL Query 14, export to `data/cleaned/content_gaps.csv`,
load into Power BI as a new table `ContentGaps`, and use a filtered table visual.

**Slicers:**
- `BridgeCountry[country]` — Dropdown, multi-select

**Important note visible on page (text box):**
> "Producing country = where the title was made. It does not mean the title is available in that country."

---

## STEP 7: Page 3 — Acquisition & Content Strategy

**Business question:** What patterns could inform future content sourcing?

### Layout:

```
┌─────────────────────────────────────────────────────────┐
│  [PAGE TITLE]  Acquisition & Content Strategy           │
│                               [YEAR SLICER] [TYPE SLICER]│
├──────────────────────────┬──────────────────────────────┤
│  [BAR: Median lag years  │  [LINE/AREA: Genre share     │
│   by genre — Movies]     │   per year 2014–2020]        │
│  Sorted descending       │   Pick top 8 genres          │
│  Colour by lag range     │                              │
│  Label: "Release-to-     │                              │
│  Add Lag (Median Years)" │                              │
├──────────────────────────┴──────────────────────────────┤
│  [BAR: Movie duration distribution]  [BAR: TV seasons]  │
│  X: duration bucket                  X: season count    │
│  Y: title count                      Y: show count      │
├─────────────────────────────────────────────────────────┤
│  [TABLE: Content Opportunity Summary]                   │
│  Columns: Theme | Signal | Evidence | Limitation        │
│  5 rows from SQL Query 15 output                        │
└─────────────────────────────────────────────────────────┘
```

### Visuals to add:

1. **Bar Chart (horizontal) — Movies lag:**
   - Axis: `BridgeGenre[genre]`
   - Values: `Median Lag Years`
   - Filter: `Titles[type] = "Movie"`, `Titles[lag_flag] = "ok"`
   - Sort: Descending
   - Title: "Release-to-Add Lag — Movies (Median Years)"

2. **Bar Chart (horizontal) — TV lag:**
   - Same as above with `type = "TV Show"`
   - Title: "Release-to-Add Lag — TV Shows (Median Years)"
   - Or place both on the same visual with type as legend

3. **Line Chart — Genre share over time:**
   - X axis: `Titles[year_added]` (range 2014–2020)
   - Y axis: `Genre Share of Year %`
   - Legend: `BridgeGenre[genre]`
   - Filter to top 8 genres by overall title count
   - Add a slicer to select genres
   - X axis label: "Note: 2021 excluded (partial year)"

4. **Bar Chart — Movie duration:**
   - Create a calculated column in Titles:
     ```dax
     Duration Bucket =
     IF( Titles[type] <> "Movie" || ISBLANK( Titles[movie_duration_min] ), BLANK(),
     IF( Titles[movie_duration_min] < 60, "Under 60 min",
     IF( Titles[movie_duration_min] < 90, "60–89 min",
     IF( Titles[movie_duration_min] < 120, "90–119 min",
     IF( Titles[movie_duration_min] < 150, "120–149 min", "150+ min" ) ) ) ) )
     ```
   - X axis: `Duration Bucket`, Y axis: `Total Movies`
   - Sort: Under 60 → 150+

5. **Bar Chart — TV seasons:**
   - X axis: `Titles[tv_seasons]` (whole number), Y axis: `Total TV Shows`
   - Filter: `type = "TV Show"`, `tv_seasons <= 10`

6. **Table — Opportunity summary:**
   - Import `sql/opportunity_summary.csv` (export query 15 from Python — see script below)
   - Columns: Theme, Signal, Evidence, Limitation
   - Wrap text on; row height auto; white text on charcoal background

**Slicers:**
- `Titles[year_added]` — Range slider
- `Titles[type]` — Tile

---

## STEP 8: Cross-Page Design Rules

1. Every page has a consistent **header band** (charcoal `#1E1E1E`, height ~50px)
   with the page title in white Segoe UI 20pt Bold.
2. All cards use the same 120×80px card visual with charcoal background,
   red accent line at top, white metric value, grey label below.
3. Bar chart bars are `#E50914` for primary series, `#B3B3B3` for secondary.
4. All chart backgrounds: `#1E1E1E`. All axis text: `#B3B3B3`. All titles: `#FFFFFF`.
5. Gridlines: very light grey `#2A2A2A`.
6. Page navigation buttons: add three bookmark buttons at the bottom of each page
   linking to Page 1, 2, 3.

---

## STEP 9: Tooltips

Add tooltips to the country map/bar:
- Create a Tooltip page (canvas size 320×240, tooltip enabled)
- Add: Country name, title count, top genre, % movies vs TV

---

## STEP 10: Final Validation Checklist

- [ ] Total Titles card shows 8,807
- [ ] Movies = 6,131, TV Shows = 2,676
- [ ] `Top5 Country Share %` ≈ 80% (US+India+UK+Canada+France of known-country titles)
- [ ] 2021 bar is visually distinct / annotated as partial
- [ ] Filtering by "Movie" in a type slicer removes all TV Show rows from every visual
- [ ] Matrix (country × genre) uses DISTINCT title counts, not sum of genre bridge rows
- [ ] Duration bucket chart shows 90–119 min as the largest bucket (~50%)
- [ ] TV seasons chart shows 1 season as dominant (~67%)
- [ ] No negative lag values appear in lag charts (lag_flag filter is applied)
