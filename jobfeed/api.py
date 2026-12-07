"""Serve job searches through FastAPI."""

import argparse
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from jobfeed.feed import load, search


JOBS_PATH = Path(__file__).resolve().parents[1] / "data" / "jobs.json"
app = FastAPI(title="Job Feed")


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")


@app.get("/jobs")
def get_jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    """Return matching jobs newest first."""
    return search(load(JOBS_PATH), city=city, role_contains=q, fresher_only=fresher_only)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
