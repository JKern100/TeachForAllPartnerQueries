import argparse, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from pptx import Presentation
from brand import SLIDE_W, SLIDE_H, LAYOUT_NAMES
from layouts import build_slide
from preview import write_preview


def build_pptx(spec, out_path):
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    footer = spec.get("footer", "")
    auto = spec.get("auto_page_numbers", True)
    for idx, sl in enumerate(spec.get("slides", []), start=1):
        if auto and sl.get("layout") not in (
            "title", "section_divider", "full_bleed_photo", "thank_you"
        ) and "page" not in sl:
            sl["page"] = idx
        build_slide(prs, sl, footer=footer)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", default=None)
    args = ap.parse_args()
    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)
    out = build_pptx(spec, args.out)
    print(f"OK  wrote {out}")
    if args.preview:
        p = write_preview(spec, args.preview)
        print(f"OK  wrote preview {p}")


if __name__ == "__main__":
    main()
