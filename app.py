from typing import Optional
from fastapi import FastAPI

from jobfeed.feed import load, search

app = FastAPI(title="BEEP Job Feed API")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/jobs")
def get_jobs(
    city: Optional[str] = None,
    q: Optional[str] = None,
    fresher_only: bool = True,
):
    jobs = load()
    return search(jobs, city=city, role_contains=q, fresher_only=fresher_only)
