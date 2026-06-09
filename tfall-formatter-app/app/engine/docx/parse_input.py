"""Parse a source file (.pptx, .docx, .pdf, .md, .txt) into a normalized
intermediate JSON Claude can use to plan a TFAll deck.

Output: { "format": "...", "sections": [{ "heading": "...", "content": "..." }] }

Usage:
    python parse_input.py --in INPUT --out parsed.json
"""
import argparse, json, re
from pathlib import Path


def parse_pptx(path):
    from pptx import Presentation
    prs = Presentation(str(path))
    sections = []
    for i, slide in enumerate(prs.slides, 1):
        texts, title = [], None
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for p in shape.text_frame.paragraphs:
                t = "".join(r.text for r in p.runs).strip()
                if not t:
                    continue
                if title is None and len(t) < 120 and shape.is_placeholder \
                   and shape.placeholder_format.idx == 0:
                    title = t
                else:
                    texts.append(t)
        sections.append({"source": f"slide_{i}",
                          "heading": title or f"Slide {i}",
                          "content": "\n".join(texts).strip()})
    return {"format": "pptx", "sections": sections}


def parse_docx(path):
    from docx import Document
    doc = Document(str(path))
    sections, current = [], {"heading": None, "parts": []}

    def flush():
        if current["heading"] or current["parts"]:
            sections.append({"heading": current["heading"] or "Untitled section",
                              "content": "\n".join(current["parts"]).strip()})
        current["heading"] = None
        current["parts"] = []

    for para in doc.paragraphs:
        style = (para.style.name or "").lower()
        text = para.text.strip()
        if not text:
            continue
        if style.startswith("heading") or style == "title":
            flush()
            current["heading"] = text
        else:
            current["parts"].append(text)
    flush()
    return {"format": "docx", "sections": sections}


def parse_pdf(path):
    import pdfplumber
    sections = []
    with pdfplumber.open(str(path)) as pdf:
        for i, page in enumerate(pdf.pages, 1):
            text = (page.extract_text() or "").strip()
            if not text:
                continue
            lines = text.split("\n")
            sections.append({"source": f"page_{i}",
                              "heading": lines[0][:120] if lines else f"Page {i}",
                              "content": "\n".join(lines[1:]).strip()})
    return {"format": "pdf", "sections": sections}


def parse_markdown(path):
    text = Path(path).read_text(encoding="utf-8")
    sections, current = [], {"heading": None, "parts": []}

    def flush():
        if current["heading"] or current["parts"]:
            sections.append({"heading": current["heading"] or "Untitled section",
                              "content": "\n".join(current["parts"]).strip()})
        current["heading"] = None
        current["parts"] = []

    for line in text.split("\n"):
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            flush()
            current["heading"] = m.group(2).strip()
        else:
            current["parts"].append(line)
    flush()
    return {"format": "markdown", "sections": sections}


def parse_text(path):
    text = Path(path).read_text(encoding="utf-8")
    sections = []
    for chunk in re.split(r"\n\s*\n", text):
        chunk = chunk.strip()
        if not chunk:
            continue
        lines = chunk.split("\n")
        sections.append({"heading": lines[0][:120],
                          "content": "\n".join(lines[1:]).strip()})
    return {"format": "text", "sections": sections}


DISPATCH = {".pptx": parse_pptx, ".docx": parse_docx, ".pdf": parse_pdf,
            ".md": parse_markdown, ".markdown": parse_markdown, ".txt": parse_text}


def parse(path):
    p = Path(path)
    fn = DISPATCH.get(p.suffix.lower())
    if fn is None:
        raise SystemExit(f"Unsupported extension: {p.suffix}. Supported: {sorted(DISPATCH)}")
    return fn(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    Path(args.out).write_text(
        json.dumps(parse(args.inp), indent=2, ensure_ascii=False),
        encoding="utf-8")
    print(f"OK  parsed → {args.out}")


if __name__ == "__main__":
    main()
