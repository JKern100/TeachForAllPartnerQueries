"""Teach For All brand constants — extracted from the official Brand Book."""

from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor


SLIDE_W = Inches(10)
SLIDE_H = Inches(7.5)
MARGIN_L = Inches(0.5)
MARGIN_R = Inches(0.5)
MARGIN_T = Inches(0.4)
MARGIN_B = Inches(0.4)
TITLE_TOP = Inches(0.4)
TITLE_HEIGHT = Inches(0.7)
TITLE_TO_BODY = Inches(0.2)


class Color:
    DARK_GREY = RGBColor(0x4D, 0x4D, 0x4D)
    GREY      = RGBColor(0x9B, 0x9E, 0x8F)
    BLACK     = RGBColor(0x00, 0x00, 0x00)
    ORANGE    = RGBColor(0xDC, 0x99, 0x51)
    TEAL      = RGBColor(0x97, 0xC2, 0xC2)
    TAN       = RGBColor(0xE7, 0xE3, 0xD5)
    RED       = RGBColor(0xCE, 0x46, 0x52)
    WHITE     = RGBColor(0xFF, 0xFF, 0xFF)


HEX = {
    "dark_grey": "#4D4D4D",
    "grey":      "#9B9E8F",
    "black":     "#000000",
    "orange":    "#DC9951",
    "teal":      "#97C2C2",
    "tan":       "#E7E3D5",
    "red":       "#CE4652",
    "white":     "#FFFFFF",
}


class Font:
    HEADER = "Montserrat"
    BODY = "Lato"
    SERIF = "Georgia"


class Size:
    TITLE         = Pt(20)
    SECTION_TITLE = Pt(40)
    SUBTITLE      = Pt(14)
    BODY          = Pt(16)
    BODY_SMALL    = Pt(14)
    BODY_MIN      = Pt(12)
    QUOTE         = Pt(28)
    BIG_NUMBER    = Pt(60)
    CAPTION       = Pt(8)
    FOOTER        = Pt(9)
    PORTRAIT_NAME = Pt(12)
    PORTRAIT_ROLE = Pt(10)


LAYOUT_NAMES = [
    "title", "table_of_contents", "section_divider",
    "one_column", "one_column_with_subtitle",
    "two_column", "two_column_asymmetric",
    "three_column", "four_column",
    "quote", "numbers",
    "wide_photo", "full_bleed_photo",
    "portraits", "table", "thank_you",
]


# ---------------------------------------------------------------------------
# Brand asset paths — auto-resolved relative to the skill folder so the
# scripts can find tfall_logo.png, tfall_footer.png, and world_map.jpeg
# without needing them passed in spec on every call.
# ---------------------------------------------------------------------------
import os as _os
_ASSETS = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "assets")

def _asset(name):
    """Return absolute path to a brand asset, or None if missing."""
    p = _os.path.join(_ASSETS, name)
    return p if _os.path.exists(p) else None

LOGO_PATH      = _asset("tfall_logo.png")
FOOTER_PATH    = _asset("tfall_footer.png")
WORLD_MAP_PATH = _asset("world_map.jpeg")
