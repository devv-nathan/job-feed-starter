"""Small FastAPI service exposing the fresher job feed."""
import json
import os
from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query

from jobfeed.feed import load, search

DEFAULT_DATA_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"

app = FastAPI(title="Pehla Kadam Job Feed API", version="1.0.0")


def get_jobs() -> list[dict]:
    """Load job posts from JSON, raising clean HTTP errors on failure."""
    data_path = Path(os.environ.get("JOBS_DATA_PATH", DEFAULT_DATA_PATH))
    try:
        jobs = load(data_path)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail="Job feed data file not found.") from exc
    except (json.JSONDecodeError, OSError) as exc:
        raise HTTPException(status_code=500, detail="Job feed data could not be loaded.") from exc

    if not isinstance(jobs, list):
        raise HTTPException(status_code=500, detail="Invalid job feed format: expected a list.")
    return jobs


@app.get("/")
def root():
    return {
        "service": "Pehla Kadam Job Feed API",
        "endpoints": {"jobs": "/jobs", "health": "/health", "docs": "/docs"},
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/jobs")
def list_jobs(
    city: Optional[str] = Query(
        default=None,
        max_length=100,
        description="Filter by city (case-insensitive, aliases supported)",
    ),
    q: Optional[str] = Query(
        default=None,
        max_length=100,
        description="Case-insensitive substring match on job title",
    ),
    fresher_only: bool = Query(
        default=True,
        description="Only return fresher-eligible posts (0-1 min years)",
    ),
    jobs: list[dict] = Depends(get_jobs),
):
    return search(jobs, city=city, role_contains=q, fresher_only=fresher_only)
