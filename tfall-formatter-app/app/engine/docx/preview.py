"""Render a doc-spec to a brand-styled HTML preview."""
import argparse, json, html
from pathlib import Path

C = {"grey": "#9B9E8F", "dark_grey": "#4D4D4D", "black": "#000000",
     "orange": "#DC9951", "teal": "#97C2C2", "beige": "#E7E3D5", "red": "#CE4652",
     "panel": "#F2F2F2"}


def esc(s):
    return html.escape(str(s))


def render_bullets(items):
    lis = []
    for b in items:
        if isinstance(b, dict):
            lead = f"<strong>{esc(b['lead'])}</strong> " if b.get("lead") else ""
            lis.append(f"<li>{lead}{esc(b.get('text', ''))}</li>")
        else:
            lis.append(f"<li>{esc(b)}</li>")
    return f"<ul class='bul'>{''.join(lis)}</ul>"


def render_content(items):
    out = []
    for it in items:
        if not isinstance(it, dict):
            out.append(f"<p>{esc(it)}</p>"); continue
        if "subheading" in it:
            out.append(f"<p class='h2'>{esc(it['subheading'])}</p>")
        if it.get("para"):
            out.append(f"<p>{esc(it['para'])}</p>")
        if it.get("bullets"):
            out.append(render_bullets(it["bullets"]))
    return "".join(out)


def render_block(b):
    t = b.get("type")
    if t == "section":
        return f"<h1>{esc(b.get('heading',''))}</h1>{render_content(b.get('content', []))}"
    if t == "callout":
        return (f"<div class='callout'><p class='boxhead'>{esc(b.get('heading',''))}</p>"
                f"{render_content(b.get('content', []))}</div>")
    if t == "panel":
        bar = "bar-dark" if b.get("style") == "bar" else "bar-light"
        return (f"<div class='panel'><div class='{bar}'>{esc(b.get('heading',''))}</div>"
                f"<div class='panelbody'>{render_content(b.get('content', []))}</div></div>")
    if t == "table":
        head = "".join(f"<th>{esc(h)}</th>" for h in b.get("headers", []))
        body = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>"
                       for row in b.get("rows", []))
        return f"<table class='tbl'><tr class='thead'>{head}</tr>{body}</table>"
    if t == "quote":
        attr = ""
        if b.get("name"):
            role = f", {esc(b['role'])}" if b.get("role") else ""
            attr = f"<p class='attr'>— <strong>{esc(b['name'])}</strong>{role}</p>"
        return (f"<p class='quote'><span class='qm'>&ldquo;</span>{esc(b.get('text',''))}"
                f"<span class='qm'>&rdquo;</span></p>{attr}")
    if t == "color_reference":
        sw = [("Dove Grey","#9B9E8F"),("Charcoal Grey","#4D4D4D"),("Black","#000000"),
              ("Orange","#DC9951"),("Teal","#97C2C2"),("Beige","#E7E3D5"),("Red","#CE4652")]
        cells = "".join(
            f"<div class='sw'><div class='chip' style='background:{hx}'></div>"
            f"<div class='swname'>{esc(nm)}</div><div class='swhex'>{hx.upper()}</div></div>"
            for nm, hx in sw)
        return f"<h1>Brand color hex values</h1><div class='swgrid'>{cells}</div>"
    return f"<p style='color:red'>[unknown block: {esc(t)}]</p>"


CSS = f"""
body{{background:#e9e9e9;font-family:'Lato',Arial,sans-serif;margin:0;padding:30px;}}
.page{{background:#fff;max-width:720px;margin:0 auto;padding:60px;
  box-shadow:0 2px 12px rgba(0,0,0,.15);color:{C['black']};font-size:13px;line-height:1.5;}}
.brand{{font-family:Georgia,serif;font-size:17px;margin-bottom:18px;}}
.brand b{{color:{C['red']};}} .brand span{{color:{C['dark_grey']};}}
.title{{font-family:'Montserrat',Arial;font-weight:700;font-size:24px;color:{C['black']};margin:0 0 2px;}}
.subtitle{{font-family:Georgia,serif;font-style:italic;font-size:18px;color:{C['grey']};margin:0 0 14px;}}
h1{{font-family:'Montserrat',Arial;font-weight:700;font-size:15px;color:{C['orange']};margin:18px 0 6px;}}
.h2{{font-family:'Montserrat',Arial;font-weight:700;font-size:13px;color:{C['black']};margin:8px 0 2px;}}
p{{margin:6px 0;}}
ul.bul{{list-style:none;padding-left:20px;margin:6px 0;}}
ul.bul li{{position:relative;margin:0 0 6px;}}
ul.bul li:before{{content:'\\25CF';color:{C['orange']};position:absolute;left:-16px;}}
.callout{{border:1.5px solid {C['teal']};padding:12px 16px;margin:14px 0;border-radius:2px;}}
.boxhead{{font-family:'Montserrat',Arial;font-weight:700;color:{C['dark_grey']};margin:0 0 4px;}}
.panel{{margin:14px 0;}}
.bar-dark{{background:{C['dark_grey']};color:#fff;font-family:'Montserrat';font-weight:700;padding:5px 12px;font-size:12px;}}
.bar-light{{background:{C['panel']};color:{C['black']};font-family:'Montserrat';font-weight:700;padding:5px 12px;font-size:12px;}}
.panelbody{{background:{C['panel']};padding:10px 16px;}}
table.tbl{{border-collapse:collapse;width:100%;margin:14px 0;font-size:12px;}}
table.tbl td,table.tbl th{{border:1px solid {C['grey']};padding:6px 10px;}}
table.tbl .thead th{{background:{C['teal']};color:#fff;font-family:'Montserrat';font-weight:700;}}
table.tbl tr:nth-child(even) td{{background:{C['panel']};}}
.quote{{font-family:Georgia,serif;font-style:italic;font-size:22px;color:{C['orange']};text-align:center;margin:22px 0 4px;}}
.qm{{color:{C['teal']};font-weight:700;}}
.attr{{text-align:center;font-size:13px;margin:0 0 14px;}}
.swgrid{{display:flex;flex-wrap:wrap;gap:14px;margin:10px 0;}}
.sw{{width:140px;}} .chip{{height:48px;border:1px solid #ccc;}}
.swname{{font-weight:700;font-size:12px;margin-top:4px;}} .swhex{{font-size:11px;color:{C['dark_grey']};}}
.footer{{border-top:1px solid #ccc;margin-top:30px;padding-top:8px;font-family:Georgia,serif;
  font-size:10px;color:{C['grey']};display:flex;justify-content:space-between;}}
.footer b{{color:{C['red']};}}
"""


def write_preview(spec, out_path):
    blocks = "".join(render_block(b) for b in spec.get("blocks", []))
    title = esc(spec.get("title", ""))
    subtitle = (f"<div class='subtitle'>{esc(spec['subtitle'])}</div>"
                if spec.get("subtitle") else "")
    doc = f"""<!doctype html><html><head><meta charset='utf-8'>
<link href="https://fonts.googleapis.com/css2?family=Lato:ital,wght@0,400;0,700;1,400&family=Montserrat:wght@700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<div class='page'>
  <div class='brand'><b>Teach For All</b><span> | A Global Network</span></div>
  <div class='title'>{title}</div>{subtitle}
  {blocks}
  <div class='footer'><div><b>Teach For All</b> | A Global Network&nbsp;&nbsp;
    Developing collective leadership to ensure all children can fulfill their potential</div><div>1</div></div>
</div></body></html>"""
    Path(out_path).write_text(doc, encoding="utf-8")
    return Path(out_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    print(f"OK  wrote {write_preview(spec, args.out)}")


if __name__ == "__main__":
    main()
