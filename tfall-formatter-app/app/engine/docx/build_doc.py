import argparse, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from docx import Document
from brand import (PAGE_W, PAGE_H, MARGIN_L, MARGIN_R, MARGIN_T, MARGIN_B,
                   Font, Color, Size)
from blocks import (add_brand_header, add_footer, add_title_block, build_block)


def _set_default_style(doc):
    style = doc.styles["Normal"]
    style.font.name = Font.BODY
    style.font.size = Size.BODY
    style.font.color.rgb = Color.BLACK
    style.paragraph_format.line_spacing = 1.15


def build(spec, out_path):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = PAGE_W, PAGE_H
    sec.left_margin, sec.right_margin = MARGIN_L, MARGIN_R
    sec.top_margin, sec.bottom_margin = MARGIN_T, MARGIN_B
    _set_default_style(doc)
    add_footer(sec)
    add_brand_header(doc)
    add_title_block(doc, spec.get("title", ""), spec.get("subtitle"))
    for blk in spec.get("blocks", []):
        build_block(doc, blk)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", default=None)
    args = ap.parse_args()
    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)
    out = build(spec, args.out)
    print(f"OK  wrote {out}")
    if args.preview:
        from preview import write_preview
        print(f"OK  wrote preview {write_preview(spec, args.preview)}")


if __name__ == "__main__":
    main()
