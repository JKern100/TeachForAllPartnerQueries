"""Slide layout builders — TFAll-branded.

Matches the visual style of the official Teach For All Google Slides template:
- Two-tone red/grey footer with red horizontal rule + standard tagline
- Teal section dividers with huge white bold centered text
- White Thank You slide with grey all-caps title and red underlined URL
- Title slide with red serif "Teach For All" + 5 circular partner photos
- Orange titles, orange/hollow-orange bullets, Lato body
"""

from pptx.util import Inches, Pt, Emu
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

from brand import (Color, Font, Size, HEX, MARGIN_L, MARGIN_R, SLIDE_W, SLIDE_H, LOGO_PATH, FOOTER_PATH, WORLD_MAP_PATH)


# Standard TFAll tagline that appears in every content-slide footer
TAGLINE = "Developing collective leadership to ensure all children can fulfill their potential"
NETWORK_LABEL = "Teach For All | A Global Network"


def _add_blank_slide(prs):
    blank = prs.slide_layouts[6]
    return prs.slides.add_slide(blank)


def _add_text(slide, x, y, w, h, text, *, font=Font.BODY, size=Size.BODY,
              color=Color.BLACK, bold=False, italic=False, underline=False,
              align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.0,
              space_after=12):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = anchor
    lines = text.split("\n") if isinstance(text, str) else list(text)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        run = p.add_run()
        run.text = line
        run.font.name = font
        run.font.size = size
        run.font.bold = bold
        run.font.italic = italic
        run.font.underline = underline
        run.font.color.rgb = color
    return tb


def _set_bullet(paragraph, color_hex, *, hollow=False):
    """Apply a bullet with proper hanging indent.
    `hollow=True` produces an outlined circle (used for level-2 sub-bullets
    in the TFAll template). Default is a filled dot."""
    pPr = paragraph._p.get_or_add_pPr()
    pPr.set("marL", "228600")
    pPr.set("indent", "-228600")
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum", "a:buClr",
                "a:buSzPct", "a:buFont"):
        for elem in pPr.findall(qn(tag)):
            pPr.remove(elem)
    buClr = etree.SubElement(pPr, qn("a:buClr"))
    srgb = etree.SubElement(buClr, qn("a:srgbClr"))
    srgb.set("val", color_hex)
    buFont = etree.SubElement(pPr, qn("a:buFont"))
    buFont.set("typeface", "Arial")
    buChar = etree.SubElement(pPr, qn("a:buChar"))
    # Filled dot for level 0, hollow circle for sub-levels
    buChar.set("char", "○" if hollow else "●")


def _add_bulleted(slide, x, y, w, h, items, *, font=Font.BODY,
                  size=Size.BODY, color=Color.BLACK,
                  bullet_hex="DC9951", line_spacing=1.0, space_after=8):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)

    def _emit(items, level=0, first_para=None):
        for idx, item in enumerate(items):
            if isinstance(item, dict):
                text = item.get("text", "")
                children = item.get("sub", [])
                lvl = item.get("level", level)
            else:
                text = str(item)
                children = []
                lvl = level
            p = (first_para if (first_para is not None and idx == 0 and level == 0)
                 else tf.add_paragraph())
            first_para = None
            p.level = lvl
            p.alignment = PP_ALIGN.LEFT
            p.line_spacing = line_spacing
            p.space_after = Pt(space_after)
            _set_bullet(p, bullet_hex, hollow=(lvl > 0))
            run = p.add_run()
            run.text = text
            run.font.name = font
            run.font.size = size
            run.font.color.rgb = color
            if children:
                _emit(children, lvl + 1)

    _emit(items, first_para=tf.paragraphs[0])
    return tb


def _add_slide_title(slide, text):
    """Orange centered Montserrat Bold ~24pt title — can wrap 2 lines."""
    _add_text(slide, MARGIN_L, Inches(0.3),
              SLIDE_W - MARGIN_L - MARGIN_R, Inches(1.0),
              text, font=Font.HEADER, size=Pt(24),
              color=Color.ORANGE, bold=True,
              align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP,
              line_spacing=1.15, space_after=0)


def _add_footer(slide, page_num=None, custom_footer=None):
    """Standard TFAll content-slide footer.

    If `assets/tfall_footer.png` exists, use the official footer strip
    (red rule + "Teach For All | A Global Network" + tagline baked in)
    and only overlay the page number on the right.

    Otherwise, render the same content programmatically (red rule + red
    bold serif network label + grey italic tagline) as a brand-compliant
    fallback.
    """
    y_strip_top = SLIDE_H - Inches(0.52)
    y_text = SLIDE_H - Inches(0.42)

    if FOOTER_PATH and not custom_footer:
        # Use the official footer image — it already contains the rule,
        # network label, and standard tagline.
        try:
            from PIL import Image as _PILImage
            with _PILImage.open(FOOTER_PATH) as _im:
                iw, ih = _im.size
            target_w = SLIDE_W - MARGIN_L - MARGIN_R - Inches(0.6)
            target_h = Emu(int(target_w * ih / iw))
            slide.shapes.add_picture(FOOTER_PATH, MARGIN_L, y_strip_top,
                                     width=target_w, height=target_h)
        except Exception:
            slide.shapes.add_picture(FOOTER_PATH, MARGIN_L, y_strip_top,
                                     width=SLIDE_W - MARGIN_L - MARGIN_R - Inches(0.6))
    else:
        # Fallback: render the footer programmatically
        y_rule = SLIDE_H - Inches(0.5)
        rule = slide.shapes.add_connector(1, MARGIN_L, y_rule,
                                           SLIDE_W - MARGIN_R, y_rule)
        rule.line.color.rgb = Color.RED
        rule.line.width = Emu(9525)

        tb_left = slide.shapes.add_textbox(MARGIN_L, y_text,
                                            Inches(2.6), Inches(0.3))
        tf = tb_left.text_frame
        tf.word_wrap = False
        tf.margin_left = tf.margin_right = Emu(0)
        tf.margin_top = tf.margin_bottom = Emu(0)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(0)
        r1 = p.add_run()
        r1.text = "Teach For All"
        r1.font.name = Font.SERIF
        r1.font.size = Pt(10)
        r1.font.bold = True
        r1.font.color.rgb = Color.RED
        r2 = p.add_run()
        r2.text = " | A Global Network"
        r2.font.name = Font.SERIF
        r2.font.size = Pt(10)
        r2.font.bold = True
        r2.font.color.rgb = Color.RED

        txt = custom_footer if custom_footer else TAGLINE
        tb_mid = slide.shapes.add_textbox(MARGIN_L + Inches(2.7), y_text,
                                           Inches(6.0), Inches(0.3))
        tf = tb_mid.text_frame
        tf.word_wrap = False
        tf.margin_left = tf.margin_right = Emu(0)
        tf.margin_top = tf.margin_bottom = Emu(0)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(0)
        run = p.add_run()
        run.text = txt
        run.font.name = Font.SERIF
        run.font.size = Pt(10)
        run.font.italic = True
        run.font.color.rgb = Color.DARK_GREY

    # Page number on the right (always rendered programmatically)
    if page_num is not None:
        _add_text(slide, SLIDE_W - Inches(0.8), y_text,
                  Inches(0.5), Inches(0.3),
                  str(page_num), font=Font.SERIF, size=Pt(10),
                  color=Color.DARK_GREY, align=PP_ALIGN.RIGHT,
                  anchor=MSO_ANCHOR.TOP, space_after=0)


def _add_background(slide, color):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.line.fill.background()
    spTree = bg._element.getparent()
    spTree.remove(bg._element)
    spTree.insert(2, bg._element)
    return bg


def _add_image(slide, x, y, w, h, image_path, *, circle=False, outline=False):
    """Add an image, optionally cropped to a circle. If image_path is missing
    or fails, render a tan placeholder (circular if `circle=True`)."""
    try:
        pic = slide.shapes.add_picture(image_path, x, y, width=w, height=h)
        return pic
    except Exception:
        shape = MSO_SHAPE.OVAL if circle else MSO_SHAPE.RECTANGLE
        ph = slide.shapes.add_shape(shape, x, y, w, h)
        ph.fill.solid()
        ph.fill.fore_color.rgb = Color.TAN
        if outline:
            ph.line.color.rgb = Color.GREY
        else:
            ph.line.fill.background()
        return ph


# ============================================================================
# LAYOUT BUILDERS
# ============================================================================

def title(prs, spec, footer=""):
    """Title slide — pixel-faithful match for the TFAll cover.

    Layout (top to bottom):
      - LOGO BLOCK: either the official logo image (`spec["logo"]`) OR
        a rendered "Teach For All" + "A Global Network" text logo
        (Georgia as the public Fedra Serif fallback).
      - Optional `date` line below
      - World map background (`spec["world_map"]`)
      - Row of 5 circular partner photos (`spec["images"]`)
      - Standard red footer with tagline + page number "1"

    Spec fields:
      - title       (str) text logo headline. Default: "Teach For All"
      - subtitle    (str) text logo subhead. Default: "A Global Network"
      - logo        (path) IMAGE to use instead of text logo (highest fidelity)
      - date        (str) italic grey line below the logo
      - world_map   (path) faint world map image for the middle band
      - images      (list of 5 paths) round partner photos
    """
    slide = _add_blank_slide(prs)

    logo_img = spec.get("logo") or LOGO_PATH
    if logo_img:
        # Use the official logo image directly — sized to fit the top band
        logo_w = Inches(5.5)
        logo_h = Inches(1.6)
        logo_x = (SLIDE_W - logo_w) / 2
        logo_y = Inches(0.4)
        _add_image(slide, logo_x, logo_y, logo_w, logo_h, logo_img)
        text_block_bottom = logo_y + logo_h
    else:
        # Fall back to rendered text — Georgia (public fallback for Fedra Serif)
        title_text = spec.get("title", "Teach For All")
        _add_text(slide, Inches(0.5), Inches(0.4), Inches(9.0), Inches(1.2),
                  title_text, font=Font.SERIF, size=Pt(54),
                  color=Color.RED, bold=True,
                  align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
                  line_spacing=1.05, space_after=0)
        subtitle = spec.get("subtitle", "A Global Network")
        _add_text(slide, Inches(0.5), Inches(1.5), Inches(9.0), Inches(0.6),
                  subtitle, font=Font.SERIF, size=Pt(28),
                  color=Color.DARK_GREY, italic=False, bold=False,
                  align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP,
                  line_spacing=1.0, space_after=0)
        text_block_bottom = Inches(2.1)

    # Optional date line below the logo block
    if spec.get("date"):
        _add_text(slide, Inches(0.5), text_block_bottom + Inches(0.05),
                  Inches(9.0), Inches(0.4),
                  spec["date"], font=Font.BODY, size=Pt(14),
                  color=Color.GREY, italic=True,
                  align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP,
                  space_after=0)

    # World map background — sized BY WIDTH only so the image preserves
    # its aspect ratio (forcing both width and height warps the map).
    map_img = spec.get("world_map") or WORLD_MAP_PATH
    if map_img:
        try:
            from PIL import Image as _PILImage
            with _PILImage.open(map_img) as _im:
                iw, ih = _im.size
            target_w = Inches(9.4)
            target_h = Emu(int(target_w * ih / iw))
            map_y = Inches(2.5)
            slide.shapes.add_picture(map_img, Inches(0.3), map_y,
                                     width=target_w, height=target_h)
        except Exception:
            # Fallback: width-only (still preserves aspect)
            slide.shapes.add_picture(map_img, Inches(0.3), Inches(2.5),
                                     width=Inches(9.4))
    else:
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                     Inches(0.3), Inches(2.3),
                                     Inches(9.4), Inches(3.6))
        bg.fill.solid()
        bg.fill.fore_color.rgb = Color.TAN
        try:
            sp = bg.fill._xPr
            solidFill = sp.find(qn("a:solidFill"))
            if solidFill is not None:
                clr = solidFill[0]
                alpha = etree.SubElement(clr, qn("a:alpha"))
                alpha.set("val", "40000")
        except Exception:
            pass
        bg.line.fill.background()

    # 5 circular partner photos across the middle
    images = spec.get("images", []) or [None] * 5
    images = (images + [None] * 5)[:5]
    circle_d = Inches(1.6)
    total_w = circle_d * 5 + Inches(0.25) * 4
    start_x = (SLIDE_W - total_w) / 2
    y = Inches(3.4)
    for i, img in enumerate(images):
        x = start_x + (circle_d + Inches(0.25)) * i
        _add_image(slide, x, y, circle_d, circle_d, img,
                   circle=True, outline=True)

    # Standard footer with page number 1
    custom = spec.get("footer_override") or footer
    _add_footer(slide, page_num=spec.get("page", 1),
                custom_footer=custom if custom else None)
    return slide


def table_of_contents(prs, spec, footer=""):
    """Table of contents — centered stack of entries.

    Each entry shows the section name in bold black serif, with the page
    number directly below in teal. Matches the brand template's ToC style.
    """
    slide = _add_blank_slide(prs)
    _add_slide_title(slide, spec.get("title", "Table of contents"))

    entries = spec.get("entries", [])
    n = max(1, len(entries))

    # Vertical space available for the entry stack
    stack_top = Inches(1.4)
    stack_bottom = SLIDE_H - Inches(0.8)
    stack_h = stack_bottom - stack_top
    row_h = Emu(int(stack_h / n))

    for i, entry in enumerate(entries):
        if isinstance(entry, dict):
            label, page = entry.get("label", ""), entry.get("page", "")
        else:
            label, page = str(entry), ""

        y = stack_top + row_h * i

        # Section title — bold black serif, centered
        _add_text(slide, Inches(0.5), y, Inches(9.0), row_h - Inches(0.25),
                  label, font=Font.SERIF, size=Pt(22),
                  color=Color.BLACK, bold=True,
                  align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM,
                  line_spacing=1.1, space_after=0)

        # Page number — teal, smaller, centered directly below
        if page != "":
            _add_text(slide, Inches(0.5), y + row_h - Inches(0.25),
                      Inches(9.0), Inches(0.25),
                      str(page), font=Font.SERIF, size=Pt(16),
                      color=Color.TEAL, bold=True,
                      align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP,
                      line_spacing=1.0, space_after=0)

    _add_footer(slide, spec.get("page"),
                custom_footer=footer if footer else None)
    return slide


def section_divider(prs, spec, footer=""):
    """Teal background, huge white bold centered title, no footer."""
    slide = _add_blank_slide(prs)
    _add_background(slide, Color.TEAL)
    _add_text(slide, Inches(0.5), Inches(2.5), Inches(9.0), Inches(2.5),
              spec.get("title", "Section"), font=Font.HEADER,
              size=Pt(60), color=Color.WHITE, bold=True,
              align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
              line_spacing=1.05, space_after=0)
    # No footer / no page number on section dividers (matches template)
    return slide


def one_column(prs, spec, footer=""):
    slide = _add_blank_slide(prs)
    _add_slide_title(slide, spec.get("title", ""))
    body_y = Inches(1.4)
    body_h = SLIDE_H - body_y - Inches(0.8)
    body_w = SLIDE_W - MARGIN_L - MARGIN_R
    if spec.get("bullets"):
        _add_bulleted(slide, MARGIN_L, body_y, body_w, body_h, spec["bullets"],
                      line_spacing=1.2, space_after=10)
    elif spec.get("body"):
        _add_text(slide, MARGIN_L, body_y, body_w, body_h, spec["body"],
                  font=Font.BODY, size=Size.BODY, color=Color.BLACK,
                  align=PP_ALIGN.LEFT, line_spacing=1.4, space_after=12)
    _add_footer(slide, spec.get("page"),
                custom_footer=footer if footer else None)
    return slide


def one_column_with_subtitle(prs, spec, footer=""):
    slide = _add_blank_slide(prs)
    _add_slide_title(slide, spec.get("title", ""))
    if spec.get("subtitle"):
        _add_text(slide, MARGIN_L, Inches(1.3),
                  SLIDE_W - MARGIN_L - MARGIN_R, Inches(0.6),
                  spec["subtitle"], font=Font.SERIF, size=Pt(16),
                  color=Color.GREY, italic=True,
                  align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP,
                  line_spacing=1.25, space_after=0)
        body_y = Inches(2.0)
    else:
        body_y = Inches(1.4)
    body_h = SLIDE_H - body_y - Inches(0.8)
    body_w = SLIDE_W - MARGIN_L - MARGIN_R
    if spec.get("bullets"):
        _add_bulleted(slide, MARGIN_L, body_y, body_w, body_h, spec["bullets"],
                      line_spacing=1.2, space_after=10)
    elif spec.get("body"):
        _add_text(slide, MARGIN_L, body_y, body_w, body_h, spec["body"],
                  font=Font.BODY, size=Size.BODY, color=Color.BLACK,
                  align=PP_ALIGN.LEFT, line_spacing=1.4, space_after=12)
    _add_footer(slide, spec.get("page"),
                custom_footer=footer if footer else None)
    return slide


def _two_columns(prs, spec, footer, left_w, right_w, gap=Inches(0.4)):
    slide = _add_blank_slide(prs)
    _add_slide_title(slide, spec.get("title", ""))
    body_y = Inches(1.4)
    body_h = SLIDE_H - body_y - Inches(0.8)
    left_x = MARGIN_L
    right_x = left_x + left_w + gap
    heading_h = Inches(0.55)

    def _render(side_x, side_w, content):
        if content is None:
            return
        if isinstance(content, dict):
            if content.get("heading"):
                _add_text(slide, side_x, body_y, side_w, heading_h,
                          content["heading"], font=Font.HEADER, size=Pt(15),
                          color=Color.DARK_GREY, bold=True,
                          align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.BOTTOM,
                          line_spacing=1.15, space_after=0)
                inner_y = body_y + heading_h + Inches(0.1)
                inner_h = body_h - heading_h - Inches(0.1)
            else:
                inner_y, inner_h = body_y, body_h
            if content.get("bullets"):
                _add_bulleted(slide, side_x, inner_y, side_w, inner_h,
                              content["bullets"], line_spacing=1.2,
                              space_after=8)
            elif content.get("body"):
                _add_text(slide, side_x, inner_y, side_w, inner_h,
                          content["body"], font=Font.BODY, size=Size.BODY,
                          color=Color.BLACK, align=PP_ALIGN.LEFT,
                          line_spacing=1.4, space_after=10)
            elif content.get("image"):
                _add_image(slide, side_x, inner_y, side_w, inner_h,
                           content["image"])
        else:
            _add_text(slide, side_x, body_y, side_w, body_h, str(content),
                      font=Font.BODY, size=Size.BODY, color=Color.BLACK,
                      align=PP_ALIGN.LEFT, line_spacing=1.4, space_after=10)

    _render(left_x, left_w, spec.get("left"))
    _render(right_x, right_w, spec.get("right"))
    _add_footer(slide, spec.get("page"),
                custom_footer=footer if footer else None)
    return slide


def two_column(prs, spec, footer=""):
    total = SLIDE_W - MARGIN_L - MARGIN_R - Inches(0.4)
    half = Emu(int(total / 2))
    return _two_columns(prs, spec, footer, half, half)


def two_column_asymmetric(prs, spec, footer=""):
    total = SLIDE_W - MARGIN_L - MARGIN_R - Inches(0.4)
    ratio = spec.get("ratio", 0.62)
    left_w = Emu(int(total * ratio))
    right_w = Emu(int(total - left_w))
    return _two_columns(prs, spec, footer, left_w, right_w)


def _n_columns(prs, spec, footer, n):
    slide = _add_blank_slide(prs)
    _add_slide_title(slide, spec.get("title", ""))
    if spec.get("subtitle"):
        _add_text(slide, MARGIN_L, Inches(1.3),
                  SLIDE_W - MARGIN_L - MARGIN_R, Inches(0.6),
                  spec["subtitle"], font=Font.SERIF, size=Pt(16),
                  color=Color.GREY, italic=True,
                  align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP,
                  line_spacing=1.25, space_after=0)
        body_y = Inches(2.1)
    else:
        body_y = Inches(1.4)
    body_h = SLIDE_H - body_y - Inches(0.8)
    gap = Inches(0.3)
    total = SLIDE_W - MARGIN_L - MARGIN_R - gap * (n - 1)
    col_w = Emu(int(total / n))
    cols = spec.get("columns", [])
    heading_h = Inches(0.9)
    body_start = body_y + heading_h
    body_remaining = body_h - heading_h
    for i in range(n):
        x = MARGIN_L + (col_w + gap) * i
        col = cols[i] if i < len(cols) else {}
        if not col:
            continue
        if col.get("heading"):
            _add_text(slide, x, body_y, col_w, heading_h,
                      col["heading"], font=Font.HEADER, size=Pt(15),
                      color=Color.ORANGE, bold=True,
                      align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM,
                      line_spacing=1.15, space_after=0)
        if col.get("body"):
            _add_text(slide, x, body_start, col_w, body_remaining,
                      col["body"], font=Font.BODY, size=Size.BODY_SMALL,
                      color=Color.BLACK, align=PP_ALIGN.CENTER,
                      line_spacing=1.35, space_after=8)
        if col.get("bullets"):
            _add_bulleted(slide, x, body_start, col_w, body_remaining,
                          col["bullets"], size=Size.BODY_SMALL,
                          line_spacing=1.2, space_after=8)
        if col.get("image"):
            _add_image(slide, x, body_start, col_w, Inches(2.0),
                       col["image"])
    _add_footer(slide, spec.get("page"),
                custom_footer=footer if footer else None)
    return slide


def three_column(prs, spec, footer=""):
    return _n_columns(prs, spec, footer, 3)


def four_column(prs, spec, footer=""):
    return _n_columns(prs, spec, footer, 4)


def quote(prs, spec, footer=""):
    """Quote slide — orange title at top, huge grey body text filling slide.
    No decorative quote mark (template doesn't use one)."""
    slide = _add_blank_slide(prs)
    if spec.get("title"):
        _add_slide_title(slide, spec["title"])
        body_y = Inches(1.4)
    else:
        body_y = Inches(0.8)
    body_h = SLIDE_H - body_y - Inches(1.0)

    # Huge grey body text — fills the slide
    _add_text(slide, Inches(0.8), body_y, Inches(8.4), body_h,
              spec.get("quote", ""), font=Font.HEADER, size=Pt(32),
              color=Color.GREY, bold=True, italic=False,
              align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
              line_spacing=1.25, space_after=8)
    if spec.get("attribution"):
        _add_text(slide, Inches(0.8), SLIDE_H - Inches(1.0),
                  Inches(8.4), Inches(0.4),
                  "— " + spec["attribution"], font=Font.BODY,
                  size=Pt(13), color=Color.DARK_GREY, italic=True,
                  align=PP_ALIGN.CENTER, space_after=0)
    _add_footer(slide, spec.get("page"),
                custom_footer=footer if footer else None)
    return slide


def numbers(prs, spec, footer=""):
    slide = _add_blank_slide(prs)
    _add_slide_title(slide, spec.get("title", ""))
    if spec.get("subtitle"):
        _add_text(slide, MARGIN_L, Inches(1.3),
                  SLIDE_W - MARGIN_L - MARGIN_R, Inches(0.5),
                  spec["subtitle"], font=Font.SERIF, size=Pt(16),
                  color=Color.GREY, italic=True,
                  align=PP_ALIGN.CENTER, space_after=0)
        body_y = Inches(2.0)
    else:
        body_y = Inches(1.5)
    body_h = SLIDE_H - body_y - Inches(0.8)
    items = spec.get("items", [])
    n = max(1, len(items))
    row_h = Emu(int(body_h / n))
    num_col_x = Inches(0.5)
    num_col_w = Inches(2.8)
    txt_col_x = Inches(3.5)
    txt_col_w = Inches(6.0)
    for i, item in enumerate(items):
        y = body_y + row_h * i
        num_str = str(item.get("number", ""))
        if len(num_str) <= 4 and any(ch.isdigit() for ch in num_str):
            num_size = Pt(60)
        elif len(num_str) <= 6:
            num_size = Pt(40)
        else:
            num_size = Pt(28)
        _add_text(slide, num_col_x, y, num_col_w, row_h,
                  num_str, font=Font.HEADER,
                  size=num_size, color=Color.ORANGE, bold=True,
                  align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE,
                  space_after=0)
        _add_text(slide, txt_col_x, y, txt_col_w, row_h,
                  str(item.get("text", "")), font=Font.BODY,
                  size=Size.BODY, color=Color.BLACK, align=PP_ALIGN.LEFT,
                  anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.3, space_after=0)
    _add_footer(slide, spec.get("page"),
                custom_footer=footer if footer else None)
    return slide


def wide_photo(prs, spec, footer=""):
    slide = _add_blank_slide(prs)
    _add_slide_title(slide, spec.get("title", ""))
    img_y, img_h = Inches(1.4), Inches(4.0)
    img_w = SLIDE_W - MARGIN_L - MARGIN_R
    if spec.get("image"):
        _add_image(slide, MARGIN_L, img_y, img_w, img_h, spec["image"])
    else:
        ph = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, MARGIN_L, img_y,
                                     img_w, img_h)
        ph.fill.solid()
        ph.fill.fore_color.rgb = Color.TAN
        ph.line.fill.background()
    if spec.get("caption"):
        _add_text(slide, MARGIN_L, img_y + img_h + Inches(0.1), img_w,
                  Inches(0.4), spec["caption"], font=Font.BODY,
                  size=Pt(10), color=Color.DARK_GREY, italic=True,
                  align=PP_ALIGN.LEFT, space_after=0)
    if spec.get("body"):
        _add_text(slide, MARGIN_L, img_y + img_h + Inches(0.6), img_w,
                  Inches(0.8), spec["body"], font=Font.BODY,
                  size=Pt(13), color=Color.BLACK,
                  align=PP_ALIGN.LEFT, line_spacing=1.4, space_after=8)
    _add_footer(slide, spec.get("page"),
                custom_footer=footer if footer else None)
    return slide


def full_bleed_photo(prs, spec, footer=""):
    slide = _add_blank_slide(prs)
    if spec.get("image"):
        _add_image(slide, 0, 0, SLIDE_W, SLIDE_H, spec["image"])
    else:
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
        bg.fill.solid()
        bg.fill.fore_color.rgb = Color.TAN
        bg.line.fill.background()
    if spec.get("title") or spec.get("caption"):
        overlay = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5),
                                          Inches(5.8), Inches(9.0), Inches(1.3))
        overlay.fill.solid()
        overlay.fill.fore_color.rgb = Color.WHITE
        overlay.line.fill.background()
        if spec.get("title"):
            _add_text(slide, Inches(0.7), Inches(5.9), Inches(8.6),
                      Inches(0.6), spec["title"], font=Font.HEADER,
                      size=Pt(22), color=Color.DARK_GREY, bold=True,
                      align=PP_ALIGN.LEFT, space_after=0)
        if spec.get("caption"):
            _add_text(slide, Inches(0.7), Inches(6.55), Inches(8.6),
                      Inches(0.5), spec["caption"], font=Font.BODY,
                      size=Pt(10), color=Color.DARK_GREY,
                      italic=True, align=PP_ALIGN.LEFT, space_after=0)
    return slide


def portraits(prs, spec, footer=""):
    slide = _add_blank_slide(prs)
    _add_slide_title(slide, spec.get("title", ""))
    people = spec.get("people", [])
    cols = spec.get("cols", min(5, max(1, len(people))))
    rows = (len(people) + cols - 1) // cols if people else 1
    grid_x = Inches(0.5)
    grid_y = Inches(1.5)
    grid_w = SLIDE_W - Inches(1.0)
    grid_h = SLIDE_H - grid_y - Inches(0.8)
    cell_w = Emu(int(grid_w / max(1, cols)))
    cell_h = Emu(int(grid_h / max(1, rows)))
    for i, person in enumerate(people):
        r, c = i // cols, i % cols
        cx, cy = grid_x + cell_w * c, grid_y + cell_h * r
        img_h = Emu(int(cell_h * 0.60))
        img_w = Emu(int(cell_w * 0.70))
        img_x = cx + (cell_w - img_w) / 2
        img_y = cy + Inches(0.05)
        _add_image(slide, img_x, img_y, img_w, img_h, person.get("image"),
                   circle=True, outline=True)
        _add_text(slide, cx, cy + img_h + Inches(0.1), cell_w, Inches(0.3),
                  person.get("name", ""), font=Font.HEADER,
                  size=Pt(12), bold=True, color=Color.DARK_GREY,
                  align=PP_ALIGN.CENTER, space_after=0)
        _add_text(slide, cx, cy + img_h + Inches(0.42), cell_w, Inches(0.3),
                  person.get("role", ""), font=Font.BODY,
                  size=Pt(10), color=Color.GREY, italic=True,
                  align=PP_ALIGN.CENTER, space_after=0)
    _add_footer(slide, spec.get("page"),
                custom_footer=footer if footer else None)
    return slide


def table(prs, spec, footer=""):
    slide = _add_blank_slide(prs)
    _add_slide_title(slide, spec.get("title", ""))
    if spec.get("subtitle"):
        _add_text(slide, MARGIN_L, Inches(1.3),
                  SLIDE_W - MARGIN_L - MARGIN_R, Inches(0.5),
                  spec["subtitle"], font=Font.SERIF, size=Pt(16),
                  color=Color.GREY, italic=True,
                  align=PP_ALIGN.CENTER, space_after=0)
        tab_y = Inches(2.0)
    else:
        tab_y = Inches(1.5)
    headers = spec.get("headers", [])
    rows = spec.get("rows", [])
    if not headers:
        return slide
    n_cols, n_rows = len(headers), len(rows) + 1
    tab_w = SLIDE_W - MARGIN_L - MARGIN_R
    tab_h = Inches(min(5.0, 0.4 * n_rows + 0.4))
    shape = slide.shapes.add_table(n_rows, n_cols, MARGIN_L, tab_y,
                                    tab_w, tab_h)
    tbl = shape.table
    for ci, h in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.text = ""
        p = cell.text_frame.paragraphs[0]
        run = p.add_run()
        run.text = h
        run.font.name = Font.HEADER
        run.font.size = Pt(12)
        run.font.bold = True
        run.font.color.rgb = Color.WHITE
        cell.fill.solid()
        cell.fill.fore_color.rgb = Color.TEAL
    for ri, row in enumerate(rows):
        for ci in range(n_cols):
            val = row[ci] if ci < len(row) else ""
            cell = tbl.cell(ri + 1, ci)
            cell.text = ""
            p = cell.text_frame.paragraphs[0]
            run = p.add_run()
            run.text = str(val)
            run.font.name = Font.BODY
            run.font.size = Pt(11)
            run.font.color.rgb = Color.BLACK
            cell.fill.solid()
            cell.fill.fore_color.rgb = Color.TAN if ri % 2 else Color.WHITE
    _add_footer(slide, spec.get("page"),
                custom_footer=footer if footer else None)
    return slide


def thank_you(prs, spec, footer=""):
    """White background, huge grey ALL-CAPS 'THANK YOU', red underlined URL."""
    slide = _add_blank_slide(prs)
    title_text = spec.get("title", "Thank you").upper()
    _add_text(slide, Inches(0.5), Inches(2.5), Inches(9.0), Inches(1.8),
              title_text, font=Font.HEADER, size=Pt(80),
              color=Color.GREY, bold=True, align=PP_ALIGN.CENTER,
              anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    if spec.get("url"):
        _add_text(slide, Inches(0.5), Inches(4.6), Inches(9.0), Inches(0.5),
                  spec["url"], font=Font.SERIF, size=Pt(20),
                  color=Color.RED, italic=True, underline=True,
                  align=PP_ALIGN.CENTER, space_after=0)
    if spec.get("body"):
        _add_text(slide, Inches(0.5), Inches(5.3), Inches(9.0), Inches(0.8),
                  spec["body"], font=Font.SERIF, size=Pt(14),
                  color=Color.GREY, italic=True,
                  align=PP_ALIGN.CENTER, space_after=0)
    _add_footer(slide, spec.get("page"),
                custom_footer=footer if footer else None)
    return slide


BUILDERS = {
    "title": title, "table_of_contents": table_of_contents,
    "section_divider": section_divider, "one_column": one_column,
    "one_column_with_subtitle": one_column_with_subtitle,
    "two_column": two_column, "two_column_asymmetric": two_column_asymmetric,
    "three_column": three_column, "four_column": four_column,
    "quote": quote, "numbers": numbers, "wide_photo": wide_photo,
    "full_bleed_photo": full_bleed_photo, "portraits": portraits,
    "table": table, "thank_you": thank_you,
}


def build_slide(prs, slide_spec, footer=""):
    layout = slide_spec.get("layout", "one_column")
    builder = BUILDERS.get(layout)
    if builder is None:
        raise ValueError(f"Unknown layout: {layout}")
    return builder(prs, slide_spec, footer=footer)
