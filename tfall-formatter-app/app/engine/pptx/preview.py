import argparse, html, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from brand import HEX


def esc(s):
    return html.escape("" if s is None else str(s))


def render_bullets(items):
    out = ["<ul class='bullets'>"]
    for it in items or []:
        if isinstance(it, dict):
            out.append(f"<li>{esc(it.get('text', ''))}")
            if it.get("sub"):
                out.append(render_bullets(it["sub"]))
            out.append("</li>")
        else:
            out.append(f"<li>{esc(it)}</li>")
    out.append("</ul>")
    return "".join(out)


def render_column(col):
    if col is None:
        return ""
    if isinstance(col, str):
        return f"<p>{esc(col)}</p>"
    parts = []
    if col.get("heading"):
        parts.append(f"<h3>{esc(col['heading'])}</h3>")
    if col.get("body"):
        parts.append(f"<p>{esc(col['body'])}</p>")
    if col.get("bullets"):
        parts.append(render_bullets(col["bullets"]))
    if col.get("image"):
        parts.append(f"<div class='img-ph'>[image: {esc(col['image'])}]</div>")
    return "".join(parts)


def render_slide(slide, idx):
    layout = slide.get("layout", "one_column")
    title = esc(slide.get("title", ""))
    body = ""
    if layout == "title":
        body = (f"<div class='title-slide'><div class='accent-bar'></div>"
                f"<h1>{esc(slide.get('title', ''))}</h1>"
                f"<div class='subtitle'>{esc(slide.get('subtitle', ''))}</div>"
                f"<div class='date'>{esc(slide.get('date', ''))}</div></div>")
    elif layout == "table_of_contents":
        rows = []
        for e in slide.get("entries", []):
            if isinstance(e, dict):
                rows.append(f"<div class='toc-row'><span>{esc(e.get('label', ''))}</span>"
                            f"<span class='page'>{esc(e.get('page', ''))}</span></div>")
            else:
                rows.append(f"<div class='toc-row'><span>{esc(e)}</span></div>")
        body = f"<h2>{title}</h2><div class='toc'>{''.join(rows)}</div>"
    elif layout == "section_divider":
        body = (f"<div class='section-slide'><div class='accent-bar'></div>"
                f"<h1 class='section-title'>{esc(slide.get('title', ''))}</h1></div>")
    elif layout == "one_column":
        body = f"<h2>{title}</h2>"
        if slide.get("bullets"):
            body += render_bullets(slide["bullets"])
        elif slide.get("body"):
            body += f"<p>{esc(slide['body'])}</p>"
    elif layout == "one_column_with_subtitle":
        body = f"<h2>{title}</h2><div class='sub'>{esc(slide.get('subtitle', ''))}</div>"
        if slide.get("bullets"):
            body += render_bullets(slide["bullets"])
        elif slide.get("body"):
            body += f"<p>{esc(slide['body'])}</p>"
    elif layout in ("two_column", "two_column_asymmetric"):
        ratio = slide.get("ratio", 0.5 if layout == "two_column" else 0.62)
        body = (f"<h2>{title}</h2><div class='cols' style='grid-template-columns:"
                f"{int(ratio*100)}% {int((1-ratio)*100)}%;'>"
                f"<div>{render_column(slide.get('left'))}</div>"
                f"<div>{render_column(slide.get('right'))}</div></div>")
    elif layout in ("three_column", "four_column"):
        n = 3 if layout == "three_column" else 4
        cols = slide.get("columns", [])
        cells = "".join(f"<div>{render_column(cols[i] if i < len(cols) else None)}</div>"
                        for i in range(n))
        sub = (f"<div class='sub'>{esc(slide['subtitle'])}</div>"
               if slide.get("subtitle") else "")
        body = (f"<h2>{title}</h2>{sub}<div class='cols' "
                f"style='grid-template-columns:repeat({n},1fr);'>{cells}</div>")
    elif layout == "quote":
        body = (f"<div class='quote-slide'><div class='quote-mark'>“</div>"
                f"<div class='quote-text'>{esc(slide.get('quote', ''))}</div>"
                f"<div class='attribution'>— {esc(slide.get('attribution', ''))}</div></div>")
    elif layout == "numbers":
        sub = (f"<div class='sub'>{esc(slide['subtitle'])}</div>"
               if slide.get("subtitle") else "")
        rows = "".join(
            f"<div class='num-row'><div class='big-num'>{esc(it.get('number', ''))}</div>"
            f"<div class='num-text'>{esc(it.get('text', ''))}</div></div>"
            for it in slide.get("items", []))
        body = f"<h2>{title}</h2>{sub}<div class='numbers'>{rows}</div>"
    elif layout == "wide_photo":
        cap = (f"<div class='cap'>{esc(slide['caption'])}</div>"
               if slide.get("caption") else "")
        bod = (f"<p class='body'>{esc(slide['body'])}</p>"
               if slide.get("body") else "")
        img = esc(slide.get("image", "no image"))
        body = f"<h2>{title}</h2><div class='wide-img'>[image: {img}]</div>{cap}{bod}"
    elif layout == "full_bleed_photo":
        cap = (f"<div class='cap'>{esc(slide['caption'])}</div>"
               if slide.get("caption") else "")
        body = (f"<div class='full-img'>[image: {esc(slide.get('image', 'no image'))}]"
                f"<div class='overlay'><div class='ov-title'>{esc(slide.get('title', ''))}</div>"
                f"{cap}</div></div>")
    elif layout == "portraits":
        cards = []
        for p in slide.get("people", []):
            cards.append(f"<div class='portrait'><div class='portrait-img'>[photo]</div>"
                         f"<div class='portrait-name'>{esc(p.get('name', ''))}</div>"
                         f"<div class='portrait-role'>{esc(p.get('role', ''))}</div></div>")
        body = f"<h2>{title}</h2><div class='portraits'>{''.join(cards)}</div>"
    elif layout == "table":
        headers = "".join(f"<th>{esc(h)}</th>" for h in slide.get("headers", []))
        rows = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>"
                       for row in slide.get("rows", []))
        sub = (f"<div class='sub'>{esc(slide['subtitle'])}</div>"
               if slide.get("subtitle") else "")
        body = (f"<h2>{title}</h2>{sub}<table class='data'><thead>"
                f"<tr>{headers}</tr></thead><tbody>{rows}</tbody></table>")
    elif layout == "thank_you":
        body = (f"<div class='thanks'><h1>{esc(slide.get('title', 'Thank you'))}</h1>"
                f"<div class='url'>{esc(slide.get('url', ''))}</div>"
                f"<div class='ty-body'>{esc(slide.get('body', ''))}</div></div>")
    else:
        body = f"<h2>{title}</h2><p>(unknown: {esc(layout)})</p>"
    return f"<section class='slide' data-layout='{esc(layout)}'><div class='slide-frame'>{body}</div><div class='slide-label'>#{idx} · {esc(layout)}</div></section>"


CSS = f"""
@import url('https://fonts.googleapis.com/css2?family=Lato:ital,wght@0,400;0,700;1,400&family=Montserrat:wght@700&display=swap');
body {{ font-family: 'Lato', sans-serif; background: #f5f5f5; margin: 0; padding: 24px; color: {HEX['black']}; }}
h1.deck-title {{ font-family: 'Montserrat', sans-serif; color: {HEX['dark_grey']}; margin: 0 0 16px; }}
.meta {{ color: {HEX['grey']}; margin-bottom: 24px; font-size: 14px; }}
.slide {{ margin: 0 auto 28px; max-width: 880px; }}
.slide-label {{ font-size: 12px; color: {HEX['grey']}; margin-top: 6px; text-align: right; }}
.slide-frame {{ background: white; width: 100%; aspect-ratio: 10/7.5;
  box-shadow: 0 4px 20px rgba(0,0,0,0.08); border-radius: 6px;
  padding: 28px 36px; position: relative; overflow: hidden; box-sizing: border-box; }}
h2 {{ font-family: 'Montserrat', sans-serif; font-weight: 700; font-size: 22px;
  color: {HEX['orange']}; text-align: center; margin: 0 0 18px; }}
.sub {{ text-align: center; font-style: italic; color: {HEX['dark_grey']};
  font-size: 15px; margin-bottom: 14px; }}
p, li {{ font-size: 15px; line-height: 1.45; color: {HEX['black']}; }}
ul.bullets {{ list-style: none; padding-left: 0; margin: 0; }}
ul.bullets li {{ position: relative; padding-left: 18px; margin-bottom: 8px; }}
ul.bullets li::before {{ content: '•'; color: {HEX['orange']}; position: absolute;
  left: 0; top: 0; font-size: 18px; line-height: 1.1; }}
ul.bullets ul.bullets li::before {{ color: {HEX['dark_grey']}; }}
.cols {{ display: grid; gap: 18px; }}
h3 {{ font-family: 'Montserrat', sans-serif; font-size: 15px; color: {HEX['orange']}; margin: 0 0 8px; }}
.title-slide, .section-slide, .quote-slide, .thanks {{ height: 100%; display: flex; flex-direction: column; justify-content: center; }}
.title-slide h1 {{ font-family: 'Montserrat', sans-serif; font-size: 38px; color: {HEX['dark_grey']}; margin: 0; line-height: 1.1; }}
.title-slide .subtitle {{ font-size: 16px; color: {HEX['dark_grey']}; margin-top: 8px; }}
.title-slide .date {{ color: {HEX['grey']}; font-size: 13px; margin-top: 8px; }}
.accent-bar {{ width: 80px; height: 5px; background: {HEX['orange']}; margin-bottom: 14px; }}
.section-slide {{ background: {HEX['tan']}; margin: -28px -36px; padding: 28px 36px; height: calc(100% + 56px); }}
.section-title {{ font-family: 'Montserrat', sans-serif; font-size: 44px; color: {HEX['dark_grey']}; margin: 0; }}
.toc {{ max-width: 600px; }}
.toc-row {{ display: flex; justify-content: space-between; padding: 8px 0;
  border-bottom: 1px solid {HEX['tan']}; color: {HEX['dark_grey']}; font-size: 16px; }}
.toc-row .page {{ color: {HEX['orange']}; font-weight: 700; }}
.quote-mark {{ font-family: Georgia, serif; font-size: 100px; color: {HEX['orange']}; line-height: 1; font-style: italic; }}
.quote-text {{ font-style: italic; font-size: 24px; color: {HEX['dark_grey']}; line-height: 1.3; margin: -28px 0 12px 56px; }}
.attribution {{ color: {HEX['grey']}; margin-left: 56px; }}
.num-row {{ display: grid; grid-template-columns: 90px 1fr; align-items: center; gap: 16px; padding: 8px 0; }}
.big-num {{ font-family: 'Montserrat', sans-serif; font-size: 48px; color: {HEX['orange']}; font-weight: 700; text-align: right; line-height: 1; }}
.num-text {{ color: {HEX['black']}; }}
.img-ph, .wide-img, .full-img {{ background: {HEX['tan']}; color: {HEX['dark_grey']}; font-size: 12px; padding: 28px; text-align: center; border: 1px dashed {HEX['grey']}; display: flex; align-items: center; justify-content: center; }}
.wide-img {{ height: 220px; margin-bottom: 12px; }}
.full-img {{ position: absolute; inset: 0; border: none; }}
.full-img .overlay {{ position: absolute; bottom: 18px; left: 18px; right: 18px; background: rgba(255,255,255,0.88); padding: 12px 16px; }}
.ov-title {{ font-family: 'Montserrat', sans-serif; color: {HEX['dark_grey']}; font-weight: 700; font-size: 18px; }}
.cap {{ color: {HEX['dark_grey']}; font-size: 11px; font-style: italic; margin-top: 4px; }}
.portraits {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; }}
.portrait {{ text-align: center; }}
.portrait-img {{ background: {HEX['tan']}; height: 100px; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: {HEX['dark_grey']}; font-size: 11px; border: 1px solid {HEX['grey']}; margin: 0 auto 6px; width: 100px; }}
.portrait-name {{ font-family: 'Montserrat', sans-serif; font-weight: 700; font-size: 13px; color: {HEX['dark_grey']}; }}
.portrait-role {{ color: {HEX['grey']}; font-size: 11px; font-style: italic; }}
table.data {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
table.data th {{ background: {HEX['teal']}; color: white; padding: 8px; text-align: left; font-family: 'Montserrat', sans-serif; }}
table.data td {{ padding: 6px 8px; border-bottom: 1px solid {HEX['tan']}; }}
table.data tr:nth-child(even) td {{ background: {HEX['tan']}; }}
.thanks h1 {{ font-family: 'Montserrat', sans-serif; font-size: 60px; color: {HEX['orange']}; text-align: center; margin: 0; }}
.thanks .url {{ text-align: center; margin-top: 16px; color: {HEX['dark_grey']}; }}
.thanks .ty-body {{ text-align: center; margin-top: 12px; color: {HEX['dark_grey']}; font-style: italic; }}
"""


def render(spec):
    slides_html = "\n".join(render_slide(s, i)
                            for i, s in enumerate(spec.get("slides", []), 1))
    n = len(spec.get("slides", []))
    footer = esc(spec.get("footer", ""))
    title = esc(spec.get("title", "Teach For All deck preview"))
    return (f"<!doctype html><html><head><meta charset='utf-8'><title>{title}</title>"
            f"<style>{CSS}</style></head><body>"
            f"<h1 class='deck-title'>{title}</h1>"
            f"<div class='meta'>{n} slide(s) · footer: <em>{footer or '—'}</em></div>"
            f"{slides_html}</body></html>")


def write_preview(spec, out_path):
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(render(spec), encoding="utf-8")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)
    print(f"OK  preview at {write_preview(spec, args.out)}")


if __name__ == "__main__":
    main()
