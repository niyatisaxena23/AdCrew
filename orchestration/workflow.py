"""LangGraph orchestrator.

Graph:  product_analysis → audience → copy → social → creative → video → qa → END
Each node wraps one agent with: skip rules, status tracking, retry with backoff and error handling.
"""
import threading
import time

from langgraph.graph import END, StateGraph

import database as db
from agents import AGENTS_BY_KEY, PIPELINE
from config import settings
from orchestration.state import CampaignState, tracker
from services import llm

# Which agents each content type skips
SKIPS = {"Text Advertisement": {"creative", "video"}, "Poster Concept": {"video"},
         "Video Advertisement": {"creative"}, "Complete Campaign": set()}
NON_CRITICAL = {"qa"}   # a QA failure degrades gracefully instead of failing the campaign


class AgentFailure(Exception):
    pass


def execute_agent(agent, state: dict, run_id: str | None = None) -> dict:
    """Run one agent with retries. Returns the state update. Shared by the graph and by 'regenerate'."""
    attempts = settings.max_retries + 1
    last_err = None
    for attempt in range(1, attempts + 1):
        started = time.time()
        if run_id:
            tracker.update(run_id, agent.key, status="processing", progress=15, attempts=attempt, error=None)
        try:
            out = agent.run(state)
            ms = int((time.time() - started) * 1000)
            db.log_agent_run(agent.key, "completed", ms)
            if run_id:
                tracker.update(run_id, agent.key, status="completed", progress=100, summary=agent.summarize(out), duration_ms=ms)
            return agent.post_update(state, out)
        except Exception as e:  # noqa: BLE001 — any agent error is retried
            last_err = e
            db.log_agent_run(agent.key, "failed", int((time.time() - started) * 1000))
            if run_id:
                tracker.update(run_id, agent.key, error=f"Attempt {attempt}/{attempts}: {e}", progress=5)
            if attempt < attempts:
                time.sleep(min(2 ** attempt, 8) if not llm.is_demo() else 0)
    if agent.key in NON_CRITICAL:
        out = {**agent.normalize({}), "summary": f"QA unavailable: {last_err}", "approved": False}
        if run_id:
            tracker.update(run_id, agent.key, status="failed", progress=100, summary="QA failed — campaign returned unreviewed", error=str(last_err))
        return {agent.key: out}
    if run_id:
        tracker.update(run_id, agent.key, status="failed", progress=100, error=str(last_err))
    raise AgentFailure(f"{agent.name} failed after {attempts} attempts: {last_err}")


def _make_node(agent):
    def node(state: CampaignState):
        run_id = state["run_id"]
        if agent.key in SKIPS.get(state["input"]["content_type"], set()):
            tracker.update(run_id, agent.key, status="skipped", progress=100, summary="Not needed for this content type")
            return {"agent_log": [{"agent": agent.key, "event": "skipped"}]}
        update = execute_agent(agent, state, run_id)
        update["agent_log"] = [{"agent": agent.key, "event": "completed"}]
        return update
    return node


def build_graph():
    g = StateGraph(CampaignState)
    for a in PIPELINE:
        g.add_node(a.key, _make_node(a))
    g.set_entry_point(PIPELINE[0].key)
    for a, b in zip(PIPELINE, PIPELINE[1:]):
        g.add_edge(a.key, b.key)
    g.add_edge(PIPELINE[-1].key, END)
    return g.compile()


_graph = build_graph()


def assemble(state: dict) -> dict:
    """Final campaign document stored in the database."""
    return {
        "mode": "demo" if llm.is_demo() else "live", "provider": settings.active_provider(), "model": settings.active_model(),
        "product_analysis": state.get("product_analysis", {}), "audience": state.get("audience", {}), "copy": state.get("copy", {}),
        "social": state.get("social", {}), "creative": state.get("creative", {}), "video": state.get("video", {}), "qa": state.get("qa", {}),
    }


def _run(run_id: str, inp: dict):
    try:
        final = _graph.invoke({"run_id": run_id, "input": inp, "agent_log": []})
        data = assemble(final)
        cid = db.save_campaign(inp["product_name"], data["mode"], inp, data)
        db.log_activity("created", f"Campaign “{inp['product_name']}” generated ({data['mode']} mode)")
        tracker.finish(run_id, campaign_id=cid)
    except Exception as e:  # noqa: BLE001
        db.log_activity("failed", f"Campaign “{inp.get('product_name', '?')}” failed: {e}")
        tracker.finish(run_id, error=str(e))


def start_run(inp: dict) -> str:
    run_id = tracker.create(PIPELINE)
    threading.Thread(target=_run, args=(run_id, inp), daemon=True).start()
    return run_id


def regenerate_section(campaign: dict, section: str, instructions: str | None) -> dict:
    """Re-run a single agent against the saved campaign state; returns the updated campaign data."""
    agent = AGENTS_BY_KEY[section]
    data = campaign["data"]
    inp = {**campaign["input"], "revision_note": instructions} if instructions else dict(campaign["input"])
    state = {"input": inp, "agent_log": [], **{k: data.get(k, {}) for k in ("product_analysis", "audience", "copy", "social", "creative", "video", "qa")}}
    update = execute_agent(agent, state)
    update.pop("agent_log", None)
    new = {**data, **update}
    # Keep downstream content consistent with platform rules after regenerating copy/social.
    if section in ("copy", "social"):
        qa_update = AGENTS_BY_KEY["qa"].post_update({**state, **update}, {**data.get("qa", {}), "revisions": {}})
        new["copy"], new["social"] = qa_update["copy"], qa_update["social"]
    new["mode"] = "demo" if llm.is_demo() else "live"
    return new
