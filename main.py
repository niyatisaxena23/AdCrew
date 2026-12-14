"""FastAPI entry point:  uvicorn main:app --reload --port 8000"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import database as db
from config import settings
from routes import agents, campaign

app = FastAPI(title="AI-Based Product Advertisement Generator", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_methods=["*"], allow_headers=["*"])
db.init_db()
app.include_router(campaign.router)
app.include_router(agents.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


# Optional: serve the production frontend build (frontend/dist) from the same server, with SPA fallback.
_dist = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if _dist.exists():
    from fastapi.responses import FileResponse, JSONResponse

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path.startswith(("api/", "assets/")):
            return JSONResponse({"detail": "Not found"}, status_code=404)
        f = (_dist / path).resolve()
        if path and f.is_file() and _dist in f.parents:
            return FileResponse(f)
        return FileResponse(_dist / "index.html")
