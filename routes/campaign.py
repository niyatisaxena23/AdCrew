from fastapi import APIRouter, HTTPException

import database as db
from agents import AGENTS_BY_KEY
from models.schemas import CampaignInput, CampaignUpdate, ImageRequest, RegenerateRequest
from orchestration import workflow
from orchestration.state import tracker
from services import image_service

router = APIRouter(prefix="/api", tags=["campaigns"])


@router.post("/campaign/generate", status_code=202)
def generate(payload: CampaignInput):
    """Start the multi-agent workflow. Poll GET /api/campaign/runs/{run_id} for per-agent status."""
    return {"run_id": workflow.start_run(payload.model_dump())}


@router.get("/campaign/runs/{run_id}")
def run_status(run_id: str):
    run = tracker.get(run_id)
    if not run:
        raise HTTPException(404, "Run not found")
    return run


@router.post("/campaign/regenerate")
def regenerate(req: RegenerateRequest):
    campaign = db.get_campaign(req.campaign_id)
    if not campaign:
        raise HTTPException(404, "Campaign not found")
    try:
        new_data = workflow.regenerate_section(campaign, req.section, req.instructions)
    except workflow.AgentFailure as e:
        raise HTTPException(502, str(e)) from e
    db.update_campaign(req.campaign_id, new_data)
    db.log_activity("regenerated", f"“{campaign['name']}”: regenerated {AGENTS_BY_KEY[req.section].name}")
    return {"data": new_data}


@router.post("/campaign/image")
def generate_image(req: ImageRequest):
    try:
        return {"image": image_service.generate_image(req.prompt, req.size)}
    except RuntimeError as e:
        raise HTTPException(503, str(e)) from e


@router.get("/campaigns")
def list_campaigns(search: str = ""):
    return {"campaigns": db.list_campaigns(search)}


@router.get("/campaigns/{cid}")
def get_campaign(cid: int):
    c = db.get_campaign(cid)
    if not c:
        raise HTTPException(404, "Campaign not found")
    return c


@router.put("/campaigns/{cid}")
def update_campaign(cid: int, body: CampaignUpdate):
    if not db.update_campaign(cid, body.data):
        raise HTTPException(404, "Campaign not found")
    return {"ok": True}


@router.delete("/campaigns/{cid}")
def delete_campaign(cid: int):
    c = db.get_campaign(cid)
    if not c or not db.delete_campaign(cid):
        raise HTTPException(404, "Campaign not found")
    db.log_activity("deleted", f"Campaign “{c['name']}” deleted")
    return {"ok": True}
