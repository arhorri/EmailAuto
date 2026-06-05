"""FastAPI backend for ProfMail — wraps the existing pipeline modules."""

from __future__ import annotations

import re
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE_DIR = Path(__file__).parent
INPUTS_DIR = BASE_DIR / "inputs"
OUTPUTS_DIR = BASE_DIR / "outputs"
ATTACHMENTS_DIR = BASE_DIR / "attachments"


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("ProfMail UI running at http://localhost:8000")
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateRequest(BaseModel):
    about_me: str
    cv: str
    email_template: str
    professor: str
    tips: str = ""
    analyze_only: bool = False
    no_humanize: bool = False


class SaveInputsRequest(BaseModel):
    about_me: str = ""
    cv: str = ""
    email_template: str = ""


class SendEmailRequest(BaseModel):
    to_address: str
    subject: str
    body: str
    attach_cv: bool = False
    mode: str = "send"  # "send" or "draft"


@app.post("/api/generate")
async def generate(req: GenerateRequest):
    try:
        from profmail import output, pipeline
    except EnvironmentError:
        return JSONResponse(
            status_code=500,
            content={"error": "OPENAI_API_KEY not configured. Add it to your .env file."},
        )

    inputs = {
        "about_me": req.about_me,
        "cv": req.cv,
        "email_template": req.email_template,
        "professor": req.professor,
        "tips": req.tips,
    }

    try:
        results = pipeline.run_pipeline(inputs, req.analyze_only, req.no_humanize, verbose=False)
    except RuntimeError as exc:
        return JSONResponse(
            status_code=502,
            content={"error": f"AI service error: {exc}"},
        )

    saved_to = output.save_output(results, req.professor, str(OUTPUTS_DIR))
    return {**results, "saved_to": saved_to}


@app.post("/api/save-inputs")
async def save_inputs(req: SaveInputsRequest):
    INPUTS_DIR.mkdir(exist_ok=True)
    saved: list[str] = []
    for field, filename in [
        ("about_me", "about_me.md"),
        ("cv", "cv.md"),
        ("email_template", "email_template.md"),
    ]:
        content: str = getattr(req, field)
        if content:
            (INPUTS_DIR / filename).write_text(content, encoding="utf-8")
            saved.append(filename)
    return {"saved": saved}


@app.get("/api/load-inputs")
async def load_inputs():
    result: dict[str, str] = {}
    for key in ["about_me", "cv", "email_template", "professor", "tips"]:
        path = INPUTS_DIR / f"{key}.md"
        result[key] = path.read_text(encoding="utf-8").strip() if path.exists() else ""
    return result


@app.get("/api/outputs")
async def list_outputs():
    OUTPUTS_DIR.mkdir(exist_ok=True)
    files = []
    for p in sorted(OUTPUTS_DIR.glob("*.md"), key=lambda x: x.stat().st_mtime, reverse=True):
        m = re.search(r"_(\d{8})_(\d{6})\.md$", p.name)
        date_str = ""
        if m:
            try:
                dt = datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S")
                date_str = dt.strftime("%Y-%m-%d %H:%M:%S")
            except ValueError:
                pass
        files.append({
            "name": p.name,
            "path": str(p.relative_to(BASE_DIR)),
            "date": date_str,
        })
    return {"files": files}


@app.get("/api/outputs/{filename}")
async def get_output(filename: str):
    # Reject any path traversal attempts
    if "/" in filename or "\\" in filename or filename.startswith("."):
        raise HTTPException(status_code=400, detail="Invalid filename")
    path = OUTPUTS_DIR / filename
    if not path.exists() or not path.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    return {"name": filename, "content": path.read_text(encoding="utf-8")}


@app.post("/api/upload-cv")
async def upload_cv(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")
    ATTACHMENTS_DIR.mkdir(exist_ok=True)
    data = await file.read()
    cv_path = ATTACHMENTS_DIR / "cv.pdf"
    cv_path.write_bytes(data)
    size_kb = round(len(data) / 1024, 1)
    return {"status": "uploaded", "filename": "cv.pdf", "size_kb": size_kb}


@app.get("/api/cv-status")
async def cv_status():
    cv_path = ATTACHMENTS_DIR / "cv.pdf"
    if cv_path.exists():
        size_kb = round(cv_path.stat().st_size / 1024, 1)
        return {"uploaded": True, "filename": "cv.pdf", "size_kb": size_kb}
    return {"uploaded": False}


@app.delete("/api/cv")
async def delete_cv():
    cv_path = ATTACHMENTS_DIR / "cv.pdf"
    if cv_path.exists():
        cv_path.unlink()
    return {"status": "deleted"}


@app.post("/api/send-email")
async def send_email_endpoint(req: SendEmailRequest):
    try:
        from profmail.gmail import check_gmail_configured, create_draft, send_email
    except EnvironmentError:
        return JSONResponse(
            status_code=500,
            content={"error": "OPENAI_API_KEY not configured. Add it to your .env file."},
        )

    if not check_gmail_configured():
        raise HTTPException(
            status_code=400,
            detail="Gmail not configured. Add GMAIL_ADDRESS and GMAIL_APP_PASSWORD to your .env file.",
        )

    attachment_path: str | None = None
    if req.attach_cv:
        cv_path = ATTACHMENTS_DIR / "cv.pdf"
        if not cv_path.exists():
            raise HTTPException(status_code=400, detail="No CV uploaded. Upload a PDF first.")
        attachment_path = str(cv_path)

    try:
        if req.mode == "draft":
            result = create_draft(req.to_address, req.subject, req.body, attachment_path)
        else:
            result = send_email(req.to_address, req.subject, req.body, attachment_path)
    except RuntimeError as exc:
        return JSONResponse(status_code=502, content={"error": str(exc)})

    return result


@app.get("/api/gmail-status")
async def gmail_status():
    try:
        from profmail.gmail import check_gmail_configured
    except EnvironmentError:
        return {"configured": False}
    return {"configured": check_gmail_configured()}


static_dir = BASE_DIR / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
