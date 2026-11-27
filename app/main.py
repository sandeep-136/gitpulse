import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .analytics import build_report
from .github_client import GitHubClient, GitHubError, RateLimited, UserNotFound

app = FastAPI(title="GitPulse", version="1.0.0")
STATIC_DIR = Path(__file__).resolve().parent / "static"

client = GitHubClient()


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "version": "1.0.0",
        "commit": os.environ.get("RENDER_GIT_COMMIT", "local"),
    }


@app.get("/api/analyze/{username}")
def analyze(username: str):
    username = username.strip()
    if not username or len(username) > 39:
        raise HTTPException(status_code=400, detail="Invalid GitHub username.")
    try:
        return build_report(client, username)
    except UserNotFound:
        raise HTTPException(status_code=404, detail=f"No GitHub user named '{username}'.")
    except RateLimited as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except GitHubError as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
