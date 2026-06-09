"""Teach For All brand constants for learning-resource (.docx) documents."""

import os as _os
from docx.shared import Pt, RGBColor, Inches


PAGE_W = Inches(8.5)
PAGE_H = Inches(11)
MARGIN_L = Inches(1.0)
MARGIN_R = Inches(1.0)
MARGIN_T = Inches(1.0)
MARGIN_B = Inches(1.0)


class Color:
    DARK_GREY = RGBColor(0x4D, 0x4D, 0x4D)
    GREY      = RGBColor(0x9B, 0x9E, 0x8F)
    BLACK     = RGBColor(0x00, 0x00, 0x00)
    ORANGE    = RGBColor(0xDC, 0x99, 0x51)
    TEAL      = RGBColor(0x97, 0xC2, 0xC2)
    BEIGE     = RGBColor(0xE7, 0xE3, 0xD5)
    RED       = RGBColor(0xCE, 0x46, 0x52)
    WHITE     = RGBColor(0xFF, 0xFF, 0xFF)


HEX = {
    "dark_grey": "4D4D4D", "grey": "9B9E8F", "black": "000000",
    "orange": "DC9951", "teal": "97C2C2", "beige": "E7E3D5", "red": "CE4652",
    "white": "FFFFFF", "panel_grey": "F2F2F2", "row_alt": "F2F2F2",
}


class Font:
    HEADER = "Montserrat"
    BODY   = "Lato"
    SERIF  = "Georgia"


class Size:
    TITLE        = Pt(18)
    SUBTITLE     = Pt(14)
    H1           = Pt(12)
    H2           = Pt(10)
    BODY         = Pt(10)
    QUOTE        = Pt(18)
    QUOTE_ATTR   = Pt(11)
    PANEL_HEAD   = Pt(11)
    SWATCH_NAME  = Pt(11)
    SWATCH_HEX   = Pt(10)
    HEADER_BRAND = Pt(13)
    FOOTER       = Pt(8)


LINE_BODY = 1.15
LINE_TITLE = 1.0
SPACE_AFTER_BULLET = Pt(6)

HEADER_BRAND_BOLD = "Teach For All"
HEADER_BRAND_REST = " | A Global Network"
FOOTER_STRAPLINE = "Developing collective leadership to ensure all children can fulfill their potential"

BLOCK_TYPES = ["section", "callout", "panel", "table", "quote", "color_reference"]

_ASSETS = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "assets")


def _asset(name):
    p = _os.path.join(_ASSETS, name)
    return p if _os.path.exists(p) else None


LOGO_PATH = _asset("tfall_logo.png")
