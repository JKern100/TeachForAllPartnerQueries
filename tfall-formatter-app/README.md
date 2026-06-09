# Teach For All Formatter

A small form-based web app: upload a source document, choose a rewrite level, and
get back a brand-compliant Teach For All learning resource (`.docx`). No chat — fill
the form, hit Start, preview, download.

```
upload + options
      │
      ▼
  parse (deterministic Python)  →  sections JSON
      │
      ▼
  plan (one Anthropic API call) →  doc-spec JSON   ← the only AI step
      │
      ▼
  build (deterministic Python)  →  .docx  +  HTML preview
```

Parsing and rendering are plain Python — fast, free, deterministic. Only the
planning step (turning parsed text + a rewrite level into a structured doc-spec)
calls a model.

## What works today

- **Document path (`.docx`)** end-to-end: PDF / DOCX / PPTX / Markdown / TXT in →
  branded learning resource out, with an inline HTML preview and a download button.
- The **deck path (`.pptx`)** is scaffolded (engine bundled) but not yet wired into
  the planner/route — `/format` returns `501` for `deliverable=deck`.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...        # required — the only external dependency
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000.

Optional: set `TFALL_PLANNER_MODEL` to override the planner model (default
`claude-sonnet-4-6`; use a stronger model for heavy reworks). Verify current model
IDs and pricing at https://docs.claude.com before shipping.

## Rewrite levels

| Value | Behaviour |
|-------|-----------|
| `keep_verbatim` | Use source text as-is, only fit to layout. |
| `light_polish` | Fix typos, tighten phrasing, keep the voice. |
| `rewrite_for_clarity` | Restructure into clear/factual/hopeful TFAll voice, preserve meaning. |
| `full_rework` | Treat the source as a brief, produce TFAll-voice content. |

## Layout

```
app/
  main.py        FastAPI app + routes (/, /format, /download/{id}, /health)
  planner.py     the one Anthropic call: sections + options -> validated doc-spec
  engine/        the bundled rendering engines (docx + pptx) — unchanged from the kit
  reference/     brand tokens + block/layout catalogs (pasted into the planner prompt)
  engine/assets/ official brand images (logo, footer, world map) — real assets only
web/
  index.html     the options form + upload UI + preview/download
fixtures/        golden specs, sample input PDF, and expected output for testing
tests/           engine parity + schema + route smoke tests
```

## Testing

```bash
python -m pytest tests/        # or: python tests/test_engine.py
```

The tests render the bundled fixture specs and assert the output matches
`fixtures/expected_portugal_output.docx`, that the fixtures validate against the
planner's JSON schema, and that the routes behave (including the fast, clear error
when `ANTHROPIC_API_KEY` is missing). They do **not** make a live API call.

## Notes carried over from the working version

- US-Letter doc size is intentional — don't "modernize" it.
- Red is reserved for the wordmark and hyperlinks; everywhere else is orange/teal/grey.
- Real partner photos only (JPEG). No stock, no AI-generated imagery — ever.
- The HTML preview approximates fonts; the actual `.docx` carries the correct font
  names (Montserrat / Lato / Georgia) and renders right in Word / Google Docs.
- Brand assets, tokens, and templates are Teach For All's, for TFAll use.
