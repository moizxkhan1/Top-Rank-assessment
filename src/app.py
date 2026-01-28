from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from .pipeline import run_analysis, run_extraction, run_full

app = FastAPI(title="TopRank Assessment API")

# CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
WEB_DIR = Path(__file__).parent.parent / "web"
if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


class DomainRequest(BaseModel):
    domain: str


class AnalyzeRequest(BaseModel):
    extraction: dict


@app.get("/")
def index():
    """Serve the web UI."""
    return FileResponse(WEB_DIR / "index.html")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/extract")
def extract(request: DomainRequest) -> dict:
    try:
        return run_extraction(request.domain)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/analyze")
def analyze(request: AnalyzeRequest) -> dict:
    try:
        return run_analysis(request.extraction)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/run")
def run(request: DomainRequest) -> dict:
    try:
        return run_full(request.domain)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
