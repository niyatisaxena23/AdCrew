"""Integration tests (run in demo mode so no API key is needed):  pytest -q"""
import os, tempfile, time

os.environ["LLM_PROVIDER"] = "demo"
os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")

import pytest
from fastapi.testclient import TestClient

from main import app
from services.llm import LLMError, parse_json

client = TestClient(app)

SAMPLE = {
    "product_name": "AeroBrew Portable Espresso Maker", "category": "Kitchen & Beverages",
    "description": "A hand-powered espresso maker that fits in a backpack and brews café-quality coffee anywhere.",
    "features": "Hand pump, 18 bar pressure, Aluminium body, Weighs 350g", "benefits": "Great coffee while travelling, No electricity needed, Easy to clean",
    "price": "₹3,499", "age_group": "22-35", "location": "Bengaluru, India", "interests": "travel, coffee, trekking",
    "customer_type": "Young professionals", "audience_description": "Weekend travellers who care about good coffee",
    "objective": "Sales", "tone": "Friendly", "language": "English", "platforms": ["Instagram", "X", "LinkedIn", "YouTube", "WhatsApp", "Facebook"],
    "content_type": "Complete Campaign",
}


def _generate(payload):
    run_id = client.post("/api/campaign/generate", json=payload).json()["run_id"]
    for _ in range(100):
        run = client.get(f"/api/campaign/runs/{run_id}").json()
        if run["status"] != "running":
            return run
        time.sleep(0.1)
    raise AssertionError("workflow timed out")


def test_validation_rejects_bad_input():
    bad = {**SAMPLE, "platforms": [], "description": "short"}
    assert client.post("/api/campaign/generate", json=bad).status_code == 422


def test_full_workflow_and_crud():
    run = _generate(SAMPLE)
    assert run["status"] == "completed"
    assert [a["status"] for a in run["agents"]] == ["completed"] * 7
    c = client.get(f"/api/campaigns/{run['campaign_id']}").json()
    d = c["data"]
    assert d["mode"] == "demo" and len(d["copy"]["headlines"]) >= 5
    assert set(d["social"]) == set(SAMPLE["platforms"])
    assert len(d["social"]["X"]["post"]) <= 280
    assert d["video"]["scenes"] and d["creative"]["image_prompts"] and d["qa"]["summary"]
    assert any(x["id"] == c["id"] for x in client.get("/api/campaigns").json()["campaigns"])
    # regenerate one section
    r = client.post("/api/campaign/regenerate", json={"campaign_id": c["id"], "section": "copy", "instructions": "shorter"})
    assert r.status_code == 200 and r.json()["data"]["copy"]["headlines"]
    # edit + save
    d["copy"]["slogans"][0] = "Edited slogan"
    assert client.put(f"/api/campaigns/{c['id']}", json={"data": d}).status_code == 200
    assert client.get(f"/api/campaigns/{c['id']}").json()["data"]["copy"]["slogans"][0] == "Edited slogan"
    # delete
    assert client.delete(f"/api/campaigns/{c['id']}").status_code == 200
    assert client.get(f"/api/campaigns/{c['id']}").status_code == 404


def test_content_type_skips_agents():
    run = _generate({**SAMPLE, "content_type": "Text Advertisement"})
    status = {a["key"]: a["status"] for a in run["agents"]}
    assert status["creative"] == status["video"] == "skipped" and status["qa"] == "completed"


def test_unsupported_claims_flagged():
    from agents.quality_agent import programmatic_checks
    state = {"input": SAMPLE, "copy": {"headlines": ["The #1 guaranteed espresso maker"]}, "social": {}}
    issues, claims, _ = programmatic_checks(state)
    assert "guaranteed" in claims and issues


def test_status_and_config_endpoints():
    s = client.get("/api/agents/status").json()
    assert len(s["agents"]) == 7
    assert client.get("/api/config").json()["mode"] == "demo"
    assert "total_campaigns" in client.get("/api/dashboard").json()


def test_json_parsing_and_retry_path():
    assert parse_json('```json\n{"a": 1}\n```') == {"a": 1}
    with pytest.raises(LLMError):
        parse_json("no json here")


def test_live_path_with_mocked_provider_and_retry(monkeypatch):
    """Exercises the real LLM code path (prompting, JSON parsing, normalisation, retry) without network."""
    import json
    from services import llm
    monkeypatch.setenv("LLM_PROVIDER", "anthropic")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("AGENT_MAX_RETRIES", "1")
    monkeypatch.setattr("orchestration.workflow.time.sleep", lambda s: None)
    calls = {"n": 0}
    plats = SAMPLE["platforms"]
    replies = {
        "marketing analyst": {"category": "Coffee gear", "summary": "s", "key_features": "Hand pump", "benefits": ["b"], "usps": ["u"], "marketing_points": ["m"]},
        "consumer-insights": {"segment_summary": "s", "interests": ["i"], "preferences": ["p"], "buying_behavior": "b", "pain_points": ["x"], "recommended_tone": "Friendly", "tone_rationale": "r", "strategies": ["s"]},
        "copywriter": {"product_description": "d", "headlines": ["h"], "slogans": ["s"], "captions": ["c"], "ctas": ["Buy"], "hashtags": ["#a"]},
        "social media strategist": {p: {"post": "x" * 400 if p == "X" else "hello", "hashtags": ["#a"], "cta": "Buy"} for p in plats},
        "creative director": {"concepts": [{"name": "n"}], "palette": ["#fff"], "visual_style": "v", "image_prompts": [{"label": "l", "prompt": "p", "aspect_ratio": "1:1"}], "poster_banner_concepts": []},
        "video ad producer": {"title": "t", "duration_recommendation": "30s", "scenes": [{"scene": 1}], "voiceover_script": "v", "music_style": "m", "effects": []},
        "QA editor": {"approved": True, "scores": {"grammar": 9}, "issues": [], "unsupported_claims": [], "summary": "ok",
                      "revisions": {"copy": {"headlines": ["Better headline"]}}},
    }

    def fake(system, user, max_tokens):
        calls["n"] += 1
        if calls["n"] == 1:
            return "this is not json"          # first call fails → agent retry must recover
        for k, v in replies.items():
            if k in system:
                return "```json\n" + json.dumps(v) + "\n```"
        raise AssertionError("unmatched agent prompt: " + system[:60])

    monkeypatch.setattr(llm, "_anthropic", fake)
    run = _generate(SAMPLE)
    assert run["status"] == "completed", run
    assert run["agents"][0]["attempts"] == 2
    d = client.get(f"/api/campaigns/{run['campaign_id']}").json()["data"]
    assert d["mode"] == "live" and d["product_analysis"]["key_features"] == ["Hand pump"]   # str → list coerced
    assert d["copy"]["headlines"] == ["Better headline"]                                     # QA revision applied
    assert len(d["social"]["X"]["post"]) <= 280                                             # hard limit enforced
