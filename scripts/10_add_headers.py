"""
Add a consistent Netflix-branded header to all three dashboard pages.

Header layout (y=0 to y=76):
  - Full-width charcoal background rectangle  (shape, z=-1)
  - "NETFLIX" red wordmark                     (textbox, left)
  - Main title + page subtitle                 (textbox, centre-left)
  - Red separator line                         (shape, bottom of header)

All existing visuals are shifted down by HEADER_H = 76px.
Canvas height is expanded from 720 → 820px to absorb the shift cleanly.

Operates entirely on PBIR JSON files — no live Desktop connection needed.
"""

import json
import uuid
import os
import shutil
from pathlib import Path

# ── Constants ─────────────────────────────────────────────────────────────────
HEADER_H   = 76          # px — header band height
CANVAS_W   = 1280
OLD_H      = 720
NEW_H      = OLD_H + HEADER_H + 24   # 820px; 24px breathing room at bottom

SCHEMA_VISUAL = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.7.0/schema.json"
SCHEMA_PAGE   = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"

# Colours
RED       = "#E50914"
CHARCOAL  = "#1A1A1A"
WHITE     = "#FFFFFF"
GREY      = "#B3B3B3"
SEPARATOR = "#E50914"

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE   = Path(__file__).parent.parent
PAGES  = BASE / "powerbi" / "Netflix Content Strategy.Report" / "definition" / "pages"

PAGES_INFO = {
    "0cac69c7b7b4420983ba": "Executive Content Overview",
    "2578b82435b04a64a22c": "Regional Content Intelligence",
    "041c4822c8aa42e39860": "Acquisition & Content Strategy",
}

# ── Helper: write JSON ────────────────────────────────────────────────────────
def jw(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def jread(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))

# ── Helper: colour literal ─────────────────────────────────────────────────────
def colour_expr(hex_color: str) -> dict:
    return {"solid": {"color": {"expr": {"Literal": {"Value": f"'{hex_color}'"}}}}}

# ── Build header visual: full-width background rectangle ─────────────────────
def make_bg_rect(vid: str) -> dict:
    """Charcoal full-width header background (shape/rectangle)."""
    return {
        "$schema": SCHEMA_VISUAL,
        "name": vid,
        "position": {"x": 0, "y": 0, "z": -2, "width": CANVAS_W, "height": HEADER_H,
                     "tabOrder": -2},
        "visual": {
            "visualType": "shape",
            "visualContainerObjects": {
                "background": [{"properties": {
                    "show":  {"expr": {"Literal": {"Value": "true"}}},
                    "color": colour_expr(CHARCOAL),
                    "transparency": {"expr": {"Literal": {"Value": "0.0D"}}}
                }}],
                "border": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "false"}}}
                }}],
                "shadow": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "false"}}}
                }}]
            },
            "objects": {
                "general": [{"properties": {
                    "shapeType": {"expr": {"Literal": {"Value": "'rectangle'"}}},
                    "fillColor": colour_expr(CHARCOAL),
                    "lineColor": colour_expr(CHARCOAL),
                    "lineTransparency": {"expr": {"Literal": {"Value": "100.0D"}}},
                    "fillTransparency": {"expr": {"Literal": {"Value": "0.0D"}}}
                }}]
            }
        }
    }

# ── Build header visual: red separator line ───────────────────────────────────
def make_separator(vid: str) -> dict:
    """2px-tall red line at the bottom of the header band."""
    return {
        "$schema": SCHEMA_VISUAL,
        "name": vid,
        "position": {"x": 0, "y": HEADER_H - 2, "z": 10, "width": CANVAS_W, "height": 2,
                     "tabOrder": 10},
        "visual": {
            "visualType": "shape",
            "visualContainerObjects": {
                "background": [{"properties": {
                    "show":  {"expr": {"Literal": {"Value": "true"}}},
                    "color": colour_expr(RED),
                    "transparency": {"expr": {"Literal": {"Value": "0.0D"}}}
                }}],
                "border": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "false"}}}
                }}],
                "shadow": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "false"}}}
                }}]
            },
            "objects": {
                "general": [{"properties": {
                    "shapeType": {"expr": {"Literal": {"Value": "'rectangle'"}}},
                    "fillColor": colour_expr(RED),
                    "lineColor": colour_expr(RED),
                    "lineTransparency": {"expr": {"Literal": {"Value": "0.0D"}}},
                    "fillTransparency": {"expr": {"Literal": {"Value": "0.0D"}}}
                }}]
            }
        }
    }

# ── Build header visual: NETFLIX wordmark textbox ─────────────────────────────
def make_wordmark(vid: str) -> dict:
    """
    'NETFLIX' in bold red at the left side of the header.
    Uses paragraphs/textRuns in the paragraphs object so the text renders
    as rich text in Power BI textbox format.
    """
    return {
        "$schema": SCHEMA_VISUAL,
        "name": vid,
        "position": {"x": 16, "y": 10, "z": 5, "width": 130, "height": 56,
                     "tabOrder": 5},
        "visual": {
            "visualType": "textbox",
            "visualContainerObjects": {
                "background": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "false"}}}
                }}],
                "border": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "false"}}}
                }}]
            },
            "objects": {
                "general": [{"properties": {
                    "paragraphs": [
                        {
                            "textRuns": [{
                                "value": "NETFLIX",
                                "textRunStyle": {
                                    "fontSize": 22,
                                    "bold": True,
                                    "fontFamily": "Segoe UI",
                                    "letterSpacing": "2",
                                    "fontColor": {"solid": {"color": RED}},
                                    "underline": False,
                                    "italic": False
                                }
                            }],
                            "paragraphStyle": {"textAlignment": "left"}
                        }
                    ]
                }}]
            }
        }
    }

# ── Build header visual: main title + subtitle textbox ────────────────────────
def make_title_block(vid: str, page_subtitle: str) -> dict:
    """
    Two-line text block:
      Line 1: "Content Strategy & Analytics"  (white, 13pt, bold)
      Line 2: page-specific subtitle           (grey,  9pt)
    """
    return {
        "$schema": SCHEMA_VISUAL,
        "name": vid,
        "position": {"x": 158, "y": 6, "z": 5, "width": 780, "height": 64,
                     "tabOrder": 5},
        "visual": {
            "visualType": "textbox",
            "visualContainerObjects": {
                "background": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "false"}}}
                }}],
                "border": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "false"}}}
                }}]
            },
            "objects": {
                "general": [{"properties": {
                    "paragraphs": [
                        {
                            "textRuns": [{
                                "value": "Content Strategy & Analytics",
                                "textRunStyle": {
                                    "fontSize": 13,
                                    "bold": True,
                                    "fontFamily": "Segoe UI",
                                    "fontColor": {"solid": {"color": WHITE}},
                                    "italic": False,
                                    "underline": False
                                }
                            }],
                            "paragraphStyle": {"textAlignment": "left"}
                        },
                        {
                            "textRuns": [{
                                "value": "Understanding Content Distribution, Acquisition Patterns & Global Catalogue Trends",
                                "textRunStyle": {
                                    "fontSize": 8,
                                    "bold": False,
                                    "fontFamily": "Segoe UI",
                                    "fontColor": {"solid": {"color": GREY}},
                                    "italic": False,
                                    "underline": False
                                }
                            }],
                            "paragraphStyle": {"textAlignment": "left"}
                        }
                    ]
                }}]
            }
        }
    }

# ── Build header visual: page-specific subtitle badge ─────────────────────────
def make_page_badge(vid: str, page_subtitle: str) -> dict:
    """
    Small pill/label at the right of the header showing the page name.
    E.g. '01  Executive Content Overview'
    """
    return {
        "$schema": SCHEMA_VISUAL,
        "name": vid,
        "position": {"x": 950, "y": 18, "z": 5, "width": 314, "height": 40,
                     "tabOrder": 5},
        "visual": {
            "visualType": "textbox",
            "visualContainerObjects": {
                "background": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "color": colour_expr("#2A2A2A"),
                    "transparency": {"expr": {"Literal": {"Value": "0.0D"}}}
                }}],
                "border": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "color": colour_expr("#3A3A3A"),
                    "radius": {"expr": {"Literal": {"Value": "4.0D"}}}
                }}]
            },
            "objects": {
                "general": [{"properties": {
                    "paragraphs": [
                        {
                            "textRuns": [{
                                "value": page_subtitle,
                                "textRunStyle": {
                                    "fontSize": 10,
                                    "bold": False,
                                    "fontFamily": "Segoe UI",
                                    "fontColor": {"solid": {"color": WHITE}},
                                    "italic": False,
                                    "underline": False
                                }
                            }],
                            "paragraphStyle": {"textAlignment": "center"}
                        }
                    ]
                }}]
            }
        }
    }

# ── Shift all existing visuals down ───────────────────────────────────────────
def shift_visuals_down(visuals_dir: Path, shift: int) -> int:
    moved = 0
    for visual_folder in visuals_dir.iterdir():
        vf = visual_folder / "visual.json"
        if not vf.exists():
            continue
        v = jread(vf)
        pos = v.get("position", {})
        if pos:
            pos["y"] = round(pos.get("y", 0) + shift, 1)
            v["position"] = pos
            jw(vf, v)
            moved += 1
    return moved

# ── Expand canvas height ───────────────────────────────────────────────────────
def expand_canvas(page_json_path: Path, new_height: int) -> None:
    p = jread(page_json_path)
    p["height"] = new_height
    jw(page_json_path, p)

# ── Main: process each page ───────────────────────────────────────────────────
PAGE_SUBTITLES = {
    "0cac69c7b7b4420983ba": "Executive Content Overview",
    "2578b82435b04a64a22c": "Regional Content Intelligence",
    "041c4822c8aa42e39860": "Acquisition & Content Strategy",
}

for page_id, page_subtitle in PAGE_SUBTITLES.items():
    page_dir     = PAGES / page_id
    visuals_dir  = page_dir / "visuals"
    page_json    = page_dir / "page.json"

    print(f"\n── {page_subtitle} ──")

    # 1. Expand canvas
    expand_canvas(page_json, NEW_H)
    print(f"   Canvas: {CANVAS_W}×{NEW_H}px")

    # 2. Shift all existing visuals down
    n = shift_visuals_down(visuals_dir, HEADER_H)
    print(f"   Shifted {n} existing visuals down {HEADER_H}px")

    # 3. Inject header visuals (each gets its own stable UUID-based ID)
    seed = page_id[:8]  # keep IDs stable across re-runs for the same page

    def stable_id(suffix: str) -> str:
        return uuid.uuid5(uuid.NAMESPACE_DNS, f"{page_id}-{suffix}").hex[:20]

    bg_id    = stable_id("bg")
    sep_id   = stable_id("sep")
    wm_id    = stable_id("wm")
    title_id = stable_id("title")
    badge_id = stable_id("badge")

    visuals_to_write = [
        (bg_id,    make_bg_rect(bg_id)),
        (sep_id,   make_separator(sep_id)),
        (wm_id,    make_wordmark(wm_id)),
        (title_id, make_title_block(title_id, page_subtitle)),
        (badge_id, make_page_badge(badge_id, page_subtitle)),
    ]

    for vid, vobj in visuals_to_write:
        vpath = visuals_dir / vid / "visual.json"
        jw(vpath, vobj)
        print(f"   + {vobj['visual']['visualType']:15s}  {vid}")

print("\n✓ Headers added to all three pages.")
print(f"  Canvas size: {CANVAS_W}×{NEW_H}px on every page.")
print(f"  Header height: {HEADER_H}px  |  Separator: 2px red at y={HEADER_H-2}")
