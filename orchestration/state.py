"""Shared workflow state (LangGraph) and the thread-safe run tracker the frontend polls."""
import copy
import operator
import threading
import time
import uuid
from typing import Annotated, TypedDict


class CampaignState(TypedDict, total=False):
    """Shared state passed between agents. Each agent reads earlier outputs and writes its own key."""
    run_id: str
    input: dict
    product_analysis: dict
    audience: dict
    copy: dict
    social: dict
    creative: dict
    video: dict
    qa: dict
    agent_log: Annotated[list, operator.add]   # append-only trace of agent messages


class RunTracker:
    def __init__(self):
        self._runs: dict[str, dict] = {}
        self._lock = threading.Lock()

    def create(self, agents) -> str:
        run_id = uuid.uuid4().hex[:12]
        with self._lock:
            self._runs[run_id] = {
                "run_id": run_id, "status": "running", "created_at": time.time(), "campaign_id": None, "error": None,
                "agents": [{"key": a.key, "name": a.name, "description": a.description, "icon": a.icon, "status": "waiting",
                            "progress": 0, "summary": "", "error": None, "attempts": 0, "duration_ms": None} for a in agents],
            }
        return run_id

    def update(self, run_id: str, key: str, **fields):
        with self._lock:
            for a in self._runs[run_id]["agents"]:
                if a["key"] == key:
                    a.update(fields)

    def finish(self, run_id: str, campaign_id=None, error=None):
        with self._lock:
            r = self._runs[run_id]
            r["status"] = "failed" if error else "completed"
            r["campaign_id"], r["error"] = campaign_id, error

    def get(self, run_id: str):
        with self._lock:
            return copy.deepcopy(self._runs.get(run_id))

    def active(self):
        with self._lock:
            return [copy.deepcopy(r) for r in self._runs.values() if r["status"] == "running"]


tracker = RunTracker()
