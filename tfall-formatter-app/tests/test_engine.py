"""Bottom-up tests: engine parity, planner schema, and route behaviour.

These do NOT make a live Anthropic API call — they exercise everything around it.
Run: python -m pytest tests/   (or: python tests/test_engine.py)
"""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.engine.docx.build_doc import build as build_doc  # noqa: E402
from app.engine.docx.parse_input import parse  # noqa: E402
from app.planner import DOC_SPEC_SCHEMA  # noqa: E402

FIX = ROOT / "fixtures"


def _doc_text(path):
    from docx import Document
    return [p.text for p in Document(str(path)).paragraphs]


def test_portugal_render_matches_expected():
    """Rendering the golden spec reproduces the expected .docx text + structure."""
    spec = json.loads((FIX / "portugal_doc_spec.json").read_text())
    out = Path(tempfile.mkdtemp()) / "portugal.docx"
    build_doc(spec, out)
    assert _doc_text(out) == _doc_text(FIX / "expected_portugal_output.docx")


def test_fixtures_validate_against_schema():
    from jsonschema import validate
    for name in ("docx_sample_spec.json", "portugal_doc_spec.json"):
        spec = json.loads((FIX / name).read_text())
        validate(instance=spec, schema=DOC_SPEC_SCHEMA)


def test_markdown_parses_into_sections():
    p = Path(tempfile.mkdtemp()) / "s.md"
    p.write_text("# Overview\nHello.\n\n## Details\n- a\n- b\n")
    parsed = parse(p)
    assert [s["heading"] for s in parsed["sections"]] == ["Overview", "Details"]


def test_missing_api_key_fails_fast():
    from fastapi.testclient import TestClient
    from app.main import app

    os.environ.pop("ANTHROPIC_API_KEY", None)
    c = TestClient(app)
    r = c.post(
        "/format",
        data={"deliverable": "document", "rewrite_level": "light_polish"},
        files={"file": ("s.md", b"# Overview\nHi.", "text/markdown")},
    )
    assert r.status_code == 502
    assert "ANTHROPIC_API_KEY" in r.json()["detail"]


def test_deck_path_returns_501():
    from fastapi.testclient import TestClient
    from app.main import app

    c = TestClient(app)
    r = c.post(
        "/format",
        data={"deliverable": "deck"},
        files={"file": ("x.md", b"# Hi", "text/markdown")},
    )
    assert r.status_code == 501


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} passed")
