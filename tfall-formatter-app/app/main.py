"""Teach For All Formatter — FastAPI app.

Flow (document path): upload + options -> parse (deterministic) -> plan (one AI
call) -> build .docx (deterministic) -> return HTML preview + a download link.

The deck path is scaffolded but returns 501 until the planner/deck wiring lands.
"""
import os
import shutil
import tempfile
import uuid
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse

from app.engine.docx.parse_input import DISPATCH as DOCX_DISPATCH, parse as parse_doc
from app.engine.docx.build_doc import build as build_doc
from app.engine.docx.preview import write_preview as write_doc_preview
from app.planner import plan_doc

app = FastAPI(title="Teach For All Formatter")

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
SUPPORTED_EXT = set(DOCX_DISPATCH)  # {.pptx, .docx, .pdf, .md, .markdown, .txt}
VALID_REWRITE = {"keep_verbatim", "light_polish", "rewrite_for_clarity", "full_rework"}

# Built outputs live in temp dirs keyed by job id, streamed back via /download.
_JOBS: dict[str, dict] = {}


@app.get("/", response_class=HTMLResponse)
def index():
    return (WEB_DIR / "index.html").read_text(encoding="utf-8")


@app.post("/format")
async def format_doc(
    file: UploadFile,
    deliverable: str = Form("document"),  # document | deck
    rewrite_level: str = Form("light_polish"),
    title: str = Form(""),
    subtitle: str = Form(""),
    notes: str = Form(""),
):
    if deliverable == "deck":
        raise HTTPException(
            status_code=501,
            detail="The deck (.pptx) path is not wired yet. Choose 'document'.",
        )
    if rewrite_level not in VALID_REWRITE:
        raise HTTPException(status_code=400, detail=f"Unknown rewrite_level: {rewrite_level}")

    ext = Path(file.filename or "").suffix.lower()
    if ext not in SUPPORTED_EXT:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Supported: {sorted(SUPPORTED_EXT)}",
        )

    tmp = tempfile.mkdtemp(prefix="tfall_")
    src = os.path.join(tmp, file.filename)
    with open(src, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        parsed = parse_doc(src)["sections"]
    except Exception as e:  # parser raises SystemExit on unsupported ext, etc.
        shutil.rmtree(tmp, ignore_errors=True)
        raise HTTPException(status_code=400, detail=f"Could not parse source: {e}")

    try:
        spec = plan_doc(parsed, rewrite_level, title, subtitle, notes)
    except RuntimeError as e:
        shutil.rmtree(tmp, ignore_errors=True)
        # Missing API key / planner failure -> clear, fast error.
        raise HTTPException(status_code=502, detail=str(e))

    out_name = (title or spec.get("title") or "tfall-resource").strip() or "tfall-resource"
    out_path = os.path.join(tmp, "output.docx")
    build_doc(spec, out_path)

    preview_path = os.path.join(tmp, "preview.html")
    write_doc_preview(spec, preview_path)
    preview_html = Path(preview_path).read_text(encoding="utf-8")

    job_id = uuid.uuid4().hex
    _JOBS[job_id] = {"path": out_path, "filename": f"{out_name}.docx", "dir": tmp}

    return JSONResponse(
        {
            "job_id": job_id,
            "filename": f"{out_name}.docx",
            "download_url": f"/download/{job_id}",
            "preview_html": preview_html,
        }
    )


@app.get("/download/{job_id}")
def download(job_id: str):
    job = _JOBS.get(job_id)
    if not job or not os.path.exists(job["path"]):
        raise HTTPException(status_code=404, detail="Output not found or expired.")
    return FileResponse(
        job["path"],
        filename=job["filename"],
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


@app.get("/health")
def health():
    return {"ok": True, "anthropic_key_set": bool(os.environ.get("ANTHROPIC_API_KEY"))}
