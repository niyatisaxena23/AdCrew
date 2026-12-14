from fastapi import APIRouter

import database as db
from agents import PIPELINE
from config import settings
from orchestration.state import tracker
from services import image_service

router = APIRouter(prefix="/api", tags=["agents"])


@router.get("/agents/status")
def agents_status():
    stats = db.agent_stats()
    return {
        "agents": [{"key": a.key, "name": a.name, "description": a.description, "icon": a.icon, "order": n + 1,
                    "stats": stats.get(a.key, {"runs": 0, "completed": 0, "failed": 0, "avg_duration_ms": None})}
                   for n, a in enumerate(PIPELINE)],
        "active_runs": tracker.active(),
    }


@router.get("/config")
def config():
    provider = settings.active_provider()
    return {"mode": "demo" if provider == "demo" else "live", "provider": provider, "model": settings.active_model(),
            "requested_provider": settings.requested_provider, "image_generation": image_service.image_enabled()}


@router.get("/dashboard")
def dashboard():
    return {"total_campaigns": db.count_campaigns(), "recent": db.list_campaigns()[:5], "activity": db.recent_activity()}
