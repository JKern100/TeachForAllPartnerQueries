"""Block builders for TFAll learning-resource documents (python-docx)."""
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from brand import Color, Font, Size, HEX, LINE_BODY, SPACE_AFTER_BULLET, \
    HEADER_BRAND_BOLD, HEADER_BRAND_REST, FOOTER_STRAPLINE


def add_run(p, text, *, font=Font.BODY, size=Size.BODY, color=Color.BLACK,
            bold=False, italic=False, underline=False):
    r = p.add_run(text)
    r.font.name = font
    rpr = r._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(attr), font)
    r.font.size = size
    r.font.color.rgb = color
    r.font.bold = bold
    r.font.italic = italic
    r.font.underline = underline
    return r


def style_para(p, *, line=LINE_BODY, before=None, after=None, align=None):
    pf = p.paragraph_format
    pf.line_spacing = line
    if before is not None:
        pf.space_before = before
    if after is not None:
        pf.space_after = after
    if align is not None:
        p.alignment = align
    return p


def _shade(element, hex_no_hash):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_no_hash)
    element.append(shd)


def shade_cell(cell, hex_no_hash):
    _shade(cell._tc.get_or_add_tcPr(), hex_no_hash)


def set_cell_borders(cell, *, color="000000", sz=4, edges=("top", "bottom", "left", "right")):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcPr.append(borders)
    for edge in edges:
        e = borders.find(qn(f"w:{edge}"))
        if e is None:
            e = OxmlElement(f"w:{edge}")
            borders.append(e)
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), str(sz))
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), color)


def _no_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "none")
        borders.append(e)
    tblPr.append(borders)


def _add_page_field(p):
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi"):
        rf.set(qn(a), Font.SERIF)
    rpr.append(rf)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(Size.FOOTER.pt * 2)))
    rpr.append(sz)
    run.append(rpr)
    t = OxmlElement("w:t")
    t.text = "1"
    run.append(t)
    fld.append(run)
    p._p.append(fld)


def add_bullet(container, item):
    p = container.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Pt(18)
    pf.first_line_indent = Pt(-12)
    pf.line_spacing = LINE_BODY
    pf.space_after = SPACE_AFTER_BULLET
    add_run(p, "● ", font=Font.BODY, size=Size.BODY, color=Color.ORANGE)
    if isinstance(item, dict):
        if item.get("lead"):
            add_run(p, item["lead"] + " ", bold=True)
        add_run(p, item.get("text", ""))
    else:
        add_run(p, str(item))
    return p


def add_content_items(container, items):
    for it in items:
        if not isinstance(it, dict):
            p = container.add_paragraph()
            style_para(p)
            add_run(p, str(it))
            continue
        if "subheading" in it:
            h = container.add_paragraph()
            style_para(h, line=1.0, before=Pt(6), after=Pt(2))
            add_run(h, it["subheading"], font=Font.HEADER, size=Size.H2,
                    color=Color.BLACK, bold=True)
        if it.get("para"):
            p = container.add_paragraph()
            style_para(p)
            add_run(p, it["para"])
        if it.get("bullets"):
            for b in it["bullets"]:
                add_bullet(container, b)


def add_brand_header(doc):
    p = doc.add_paragraph()
    style_para(p, line=1.0, after=Pt(10))
    add_run(p, HEADER_BRAND_BOLD, font=Font.SERIF, size=Size.HEADER_BRAND,
            color=Color.RED, bold=True)
    add_run(p, HEADER_BRAND_REST, font=Font.SERIF, size=Size.HEADER_BRAND,
            color=Color.DARK_GREY)


def add_footer(section):
    p = section.footer.paragraphs[0]
    p.paragraph_format.line_spacing = 1.0
    width = section.page_width - section.left_margin - section.right_margin
    p.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
    add_run(p, HEADER_BRAND_BOLD, font=Font.SERIF, size=Size.FOOTER,
            color=Color.RED, bold=True)
    add_run(p, HEADER_BRAND_REST + "  ", font=Font.SERIF, size=Size.FOOTER,
            color=Color.DARK_GREY)
    add_run(p, FOOTER_STRAPLINE, font=Font.SERIF, size=Size.FOOTER,
            color=Color.GREY)
    add_run(p, "\t", font=Font.SERIF, size=Size.FOOTER, color=Color.GREY)
    _add_page_field(p)


def add_title_block(doc, title, subtitle=None):
    if title:
        p = doc.add_paragraph()
        style_para(p, line=1.0, after=Pt(2))
        add_run(p, title, font=Font.HEADER, size=Size.TITLE,
                color=Color.BLACK, bold=True)
    if subtitle:
        p = doc.add_paragraph()
        style_para(p, line=LINE_BODY, before=Pt(2), after=Pt(8))
        add_run(p, subtitle, font=Font.SERIF, size=Size.SUBTITLE,
                color=Color.GREY, italic=True)


def build_section(doc, blk):
    h = doc.add_paragraph()
    style_para(h, line=1.0, before=Pt(10), after=Pt(4))
    add_run(h, blk.get("heading", ""), font=Font.HEADER, size=Size.H1,
            color=Color.ORANGE, bold=True)
    add_content_items(doc, blk.get("content", []))


def _box_cell(doc):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    cell = t.cell(0, 0)
    cell.paragraphs[0].text = ""
    return t, cell


def build_callout(doc, blk):
    t, cell = _box_cell(doc)
    set_cell_borders(cell, color=HEX["teal"], sz=8)
    first = cell.paragraphs[0]
    style_para(first, line=1.0, after=Pt(2))
    add_run(first, blk.get("heading", ""), font=Font.HEADER, size=Size.H2,
            color=Color.DARK_GREY, bold=True)
    add_content_items(cell, blk.get("content", []))
    doc.add_paragraph()


def build_panel(doc, blk):
    style = blk.get("style", "light")
    bar_fill = HEX["dark_grey"] if style == "bar" else HEX["panel_grey"]
    head_color = Color.WHITE if style == "bar" else Color.BLACK
    t = doc.add_table(rows=2, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    _no_table_borders(t)
    head_cell = t.cell(0, 0)
    shade_cell(head_cell, bar_fill)
    hp = head_cell.paragraphs[0]
    style_para(hp, line=1.0, before=Pt(1), after=Pt(1))
    add_run(hp, blk.get("heading", ""), font=Font.HEADER, size=Size.PANEL_HEAD,
            color=head_color, bold=True)
    body_cell = t.cell(1, 0)
    shade_cell(body_cell, HEX["panel_grey"])
    body_cell.paragraphs[0].text = ""
    add_content_items(body_cell, blk.get("content", []))
    doc.add_paragraph()


def set_table_grid(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:color"), HEX["grey"])
        borders.append(e)
    tblPr.append(borders)


def build_table(doc, blk):
    headers = blk.get("headers", [])
    rows = blk.get("rows", [])
    ncols = len(headers) if headers else (len(rows[0]) if rows else 1)
    t = doc.add_table(rows=0, cols=ncols)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_grid(t)
    if headers:
        hr = t.add_row()
        for j, htext in enumerate(headers):
            c = hr.cells[j]
            shade_cell(c, HEX["teal"])
            p = c.paragraphs[0]
            style_para(p, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER if j > 0 else None)
            add_run(p, str(htext), font=Font.HEADER, size=Size.BODY,
                    color=Color.WHITE, bold=True)
    for i, row in enumerate(rows):
        r = t.add_row()
        for j, val in enumerate(row):
            c = r.cells[j]
            if i % 2 == 1:
                shade_cell(c, HEX["row_alt"])
            p = c.paragraphs[0]
            style_para(p, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER if j > 0 else None)
            add_run(p, str(val))
    doc.add_paragraph()


def build_quote(doc, blk):
    p = doc.add_paragraph()
    style_para(p, line=LINE_BODY, before=Pt(10), after=Pt(2),
               align=WD_ALIGN_PARAGRAPH.CENTER)
    add_run(p, "“ ", font=Font.SERIF, size=Size.QUOTE, color=Color.TEAL, bold=True)
    add_run(p, blk.get("text", ""), font=Font.SERIF, size=Size.QUOTE,
            color=Color.ORANGE, italic=True)
    add_run(p, " ”", font=Font.SERIF, size=Size.QUOTE, color=Color.TEAL, bold=True)
    name = blk.get("name")
    if name:
        a = doc.add_paragraph()
        style_para(a, line=1.0, before=Pt(2), after=Pt(8),
                   align=WD_ALIGN_PARAGRAPH.CENTER)
        add_run(a, "— ", size=Size.QUOTE_ATTR)
        add_run(a, name, size=Size.QUOTE_ATTR, bold=True)
        if blk.get("role"):
            add_run(a, ", " + blk["role"], size=Size.QUOTE_ATTR)


def build_color_reference(doc, blk):
    swatches = [
        ("Dove Grey", "9B9E8F"), ("Charcoal Grey", "4D4D4D"), ("Black", "000000"),
        ("Orange", "DC9951"), ("Teal", "97C2C2"), ("Beige", "E7E3D5"), ("Red", "CE4652"),
    ]
    h = doc.add_paragraph()
    style_para(h, line=1.0, before=Pt(10), after=Pt(4))
    add_run(h, "Brand color hex values", font=Font.HEADER, size=Size.H1,
            color=Color.ORANGE, bold=True)
    ncols = 4
    import math
    nrows = math.ceil(len(swatches) / ncols)
    t = doc.add_table(rows=nrows * 2, cols=ncols)
    _no_table_borders(t)
    for idx, (nm, hx) in enumerate(swatches):
        r, c = divmod(idx, ncols)
        swatch_cell = t.cell(r * 2, c)
        shade_cell(swatch_cell, hx)
        swatch_cell.paragraphs[0].text = ""
        add_run(swatch_cell.paragraphs[0], " ", size=Pt(14))
        label_cell = t.cell(r * 2 + 1, c)
        lp = label_cell.paragraphs[0]
        style_para(lp, line=1.0, after=Pt(0))
        add_run(lp, nm, font=Font.BODY, size=Size.SWATCH_NAME, bold=True)
        lp2 = label_cell.add_paragraph()
        style_para(lp2, line=1.0, after=Pt(6))
        add_run(lp2, "#" + hx.upper(), font=Font.BODY, size=Size.SWATCH_HEX,
                color=Color.DARK_GREY)
    doc.add_paragraph()


DISPATCH = {
    "section": build_section,
    "callout": build_callout,
    "panel": build_panel,
    "table": build_table,
    "quote": build_quote,
    "color_reference": build_color_reference,
}


def build_block(doc, blk):
    fn = DISPATCH.get(blk.get("type"))
    if fn is None:
        raise ValueError(f"Unknown block type: {blk.get('type')!r}. Known: {sorted(DISPATCH)}")
    fn(doc, blk)
