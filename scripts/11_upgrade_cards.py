"""
Replace all 'card' visuals with 'cardVisual' (new Cards visual).
cardVisual renders the number immediately on data load, supports
explicit value/label colour, and shows a data bar accent strip.

Each card keeps its exact position, measure binding and title.
The new format writes the measure into the 'Values' role
and applies Netflix-dark styling.
"""

import json
import uuid
from pathlib import Path

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.7.0/schema.json"

BASE   = Path(__file__).parent.parent
PAGES  = BASE / "powerbi" / "Netflix Content Strategy.Report" / "definition" / "pages"

# Netflix colours
RED      = "#E50914"
CHARCOAL = "#1E1E1E"
WHITE    = "#FFFFFF"
GREY     = "#B3B3B3"

def jread(p): return json.loads(p.read_text(encoding="utf-8"))
def jwrite(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def lit(val):
    return {"expr": {"Literal": {"Value": f"'{val}'"}}}

def colour(hex_col):
    return {"solid": {"color": lit(hex_col)}}

def make_card_visual(name, position, entity, prop, title_text):
    """cardVisual PBIR format with explicit styling."""
    return {
        "$schema": SCHEMA,
        "name": name,
        "position": position,
        "visual": {
            "visualType": "cardVisual",
            "query": {
                "queryState": {
                    "Values": {
                        "projections": [{
                            "field": {
                                "Measure": {
                                    "Expression": {"SourceRef": {"Entity": entity}},
                                    "Property": prop
                                }
                            },
                            "queryRef": f"{entity}.{prop}",
                            "nativeQueryRef": prop
                        }]
                    }
                }
            },
            "drillFilterOtherVisuals": True,
            "visualContainerObjects": {
                "title": [{"properties": {
                    "text": lit(title_text),
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "fontSize": {"expr": {"Literal": {"Value": "10D"}}},
                    "bold": {"expr": {"Literal": {"Value": "false"}}},
                    "fontColor": {"solid": {"color": lit(GREY)}},
                    "alignment": {"expr": {"Literal": {"Value": "'center'"}}}
                }}],
                "background": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "color": {"solid": {"color": lit(CHARCOAL)}},
                    "transparency": {"expr": {"Literal": {"Value": "0.0D"}}}
                }}],
                "border": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "color": {"solid": {"color": lit("#2A2A2A")}},
                    "radius": {"expr": {"Literal": {"Value": "6.0D"}}}
                }}]
            },
            "objects": {
                # callout value — the big number
                "calloutValue": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "color": {"solid": {"color": lit(WHITE)}},
                    "fontSize": {"expr": {"Literal": {"Value": "22D"}}},
                    "bold": {"expr": {"Literal": {"Value": "true"}}},
                    "fontFamily": {"expr": {"Literal": {"Value": "'Segoe UI'"}}}
                }}],
                # accent bar at top of card
                "divider": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "color": {"solid": {"color": lit(RED)}},
                    "width": {"expr": {"Literal": {"Value": "2D"}}}
                }}],
                # category label below the number
                "labels": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "false"}}}
                }}]
            }
        }
    }

# ── Card definitions: (page_id, visual_id, entity, property, display_title, pos) ──
CARDS = [
    # Page 1 — Executive Content Overview
    ("0cac69c7b7b4420983ba", "07cef597c73642df88cb",
     "Titles", "Total Titles",       "Total Titles",
     {"x":16.0,  "y":92.0,  "z":0.0, "width":237.0, "height":130.0, "tabOrder":0.0}),
    ("0cac69c7b7b4420983ba", "50d63ad3976b48819bee",
     "Titles", "Total Movies",       "Movies",
     {"x":269.0, "y":92.0,  "z":1.0, "width":237.0, "height":130.0, "tabOrder":1.0}),
    ("0cac69c7b7b4420983ba", "098512cd79d44b359a55",
     "Titles", "Total TV Shows",     "TV Shows",
     {"x":522.0, "y":92.0,  "z":2.0, "width":237.0, "height":130.0, "tabOrder":2.0}),
    ("0cac69c7b7b4420983ba", "784f1da73c5447f6a49a",
     "Titles", "Distinct Countries", "Producing Countries",
     {"x":774.0, "y":92.0,  "z":3.0, "width":237.0, "height":130.0, "tabOrder":3.0}),
    ("0cac69c7b7b4420983ba", "986cdbc3fe6345de9533",
     "Titles", "Movie %",            "Movie Share",
     {"x":1027.0,"y":92.0,  "z":4.0, "width":237.0, "height":130.0, "tabOrder":4.0}),
    # Page 2 — Regional Content Intelligence
    ("2578b82435b04a64a22c", "815f2af299b24013b47e",
     "Titles", "Top5 Country Share %",  "Top 5 Countries Share",
     {"x":16.0,  "y":92.0,  "z":0.0, "width":405.0, "height":130.0, "tabOrder":0.0}),
    ("2578b82435b04a64a22c", "13e710fa6fe8446e8696",
     "Titles", "Distinct Countries",    "Distinct Producing Countries",
     {"x":437.0, "y":92.0,  "z":1.0, "width":405.0, "height":130.0, "tabOrder":1.0}),
    ("2578b82435b04a64a22c", "6c6b45bf1b11439b92fa",
     "Titles", "Total Titles",          "Total Titles",
     {"x":859.0, "y":92.0,  "z":2.0, "width":405.0, "height":130.0, "tabOrder":2.0}),
    # Page 3 — Acquisition & Content Strategy
    ("041c4822c8aa42e39860", "d53fddd4cf8e47a4921d",
     "Titles", "Median Lag Years",      "Median Release-to-Add Lag (Yrs)",
     {"x":16.0,  "y":92.0,  "z":0.0, "width":300.0, "height":130.0, "tabOrder":0.0}),
    ("041c4822c8aa42e39860", "358c98675b634b59a478",
     "Titles", "Avg Lag Years",         "Avg Release-to-Add Lag (Yrs)",
     {"x":332.0, "y":92.0,  "z":1.0, "width":300.0, "height":130.0, "tabOrder":1.0}),
    ("041c4822c8aa42e39860", "c8f1891f68cc4be1923a",
     "Titles", "Median Movie Duration", "Median Movie Duration (Min)",
     {"x":648.0, "y":92.0,  "z":2.0, "width":300.0, "height":130.0, "tabOrder":2.0}),
    ("041c4822c8aa42e39860", "8de4b2b233234a7e8e8b",
     "Titles", "Median TV Seasons",     "Median TV Show Seasons",
     {"x":964.0, "y":92.0,  "z":3.0, "width":300.0, "height":130.0, "tabOrder":3.0}),
]

for page_id, vis_id, entity, prop, title, pos in CARDS:
    vpath = PAGES / page_id / "visuals" / vis_id / "visual.json"
    new_v = make_card_visual(vis_id, pos, entity, prop, title)
    jwrite(vpath, new_v)
    print(f"✓ {page_id[:8]}…  [{title}]  →  cardVisual")

print(f"\nUpgraded {len(CARDS)} cards to cardVisual.")
