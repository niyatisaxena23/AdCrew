"""Quality Assurance Agent: rule-based checks (hard facts) + LLM review (language, consistency, relevance)."""
import copy as _copy
import re

from agents.base import BaseAgent, brief, dump
from agents.social_media_agent import PLATFORM_LIMITS
from services.text_utils import trim

RISKY = re.compile(r"\b(guarantee[d]?|100%|#1|number one|best in the world|cures?|miracle|risk-free|no side effects|clinically proven|"
                   r"award[- ]winning|world'?s best)\b", re.I)


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)


def programmatic_checks(state: dict):
    """Deterministic checks: unsupported absolute claims and platform limits. Returns (issues, claims, social_fixes)."""
    inp = state["input"]
    source = " ".join(str(inp.get(k, "")) for k in ("description", "features", "benefits")).lower()
    issues, claims, fixes = [], [], {}
    for where, obj in (("copy", state.get("copy")), ("social", state.get("social"))):
        for text in _strings(obj or {}):
            for m in RISKY.finditer(text):
                term = m.group(0).lower()
                if term not in source and term not in claims:
                    claims.append(term)
                    issues.append({"severity": "high", "location": where, "problem": f"Unsupported claim “{term}” — not in the product information.",
                                   "fix": "Remove or rephrase unless you can substantiate it."})
    for plat, v in (state.get("social") or {}).items():
        limit = PLATFORM_LIMITS.get(plat)
        post = v.get("post", "")
        text = post if plat != "X" else post
        if limit and len(text) > limit:
            issues.append({"severity": "medium", "location": f"social.{plat}", "problem": f"Post is {len(text)} characters; {plat} allows {limit}.",
                           "fix": "Trimmed automatically."})
            fixes.setdefault(plat, {})["post"] = trim(text, limit)
        if plat == "YouTube" and len(v.get("title", "")) > 100:
            issues.append({"severity": "low", "location": "social.YouTube", "problem": "Title exceeds 100 characters.", "fix": "Trimmed automatically."})
            fixes.setdefault(plat, {})["title"] = trim(v["title"], 100)
    return issues, claims, fixes


class QualityAgent(BaseAgent):
    key = "qa"
    name = "Quality Assurance Agent"
    description = "Reviews everything: grammar, consistency, audience fit, unsupported claims, platform rules."
    icon = "shield-check"
    schema = {"approved": False, "scores": {}, "issues": [], "unsupported_claims": [], "summary": "", "revisions": {}, "auto_fixes": []}
    system = ("You are a meticulous advertising QA editor and compliance reviewer. Check grammar, factual consistency with "
              "the product information, audience relevance, unsupported or exaggerated claims and platform requirements. "
              "Fix problems by supplying corrected replacement values.")

    def build_prompt(self, state):
        issues, claims, _ = programmatic_checks(state)
        subject = {k: state.get(k) for k in ("copy", "social", "video") if state.get(k)}
        return (f"{brief(state['input'])}\n\nProduct analysis:\n{dump(state['product_analysis'])}\n\nAudience:\n{dump(state['audience'])}\n\n"
                f"Content to review:\n{dump(subject)}\n\nAutomated pre-checks found:\n{dump(issues)}\n\n"
                "Return JSON with keys:\n"
                '{"approved": true|false (after your revisions), "scores": {"grammar": 0-10, "consistency": 0-10, "audience_fit": 0-10, "claim_safety": 0-10, "platform_fit": 0-10},'
                ' "issues": [{"severity": "high|medium|low", "location": "e.g. copy.headlines[2]", "problem": "", "fix": ""}],'
                ' "unsupported_claims": ["..."], "summary": "2-3 sentence verdict",'
                ' "revisions": {"copy": {"<field>": <full corrected value>}, "social": {"<Platform>": {"<field>": <full corrected value>}}}}\n'
                "Only include revisions for fields that actually need changing.")

    def demo(self, state):
        issues, claims, _ = programmatic_checks(state)
        return {"approved": not claims, "scores": {"grammar": None, "consistency": None, "audience_fit": None,
                                                   "claim_safety": max(0, 10 - 3 * len(claims)),
                                                   "platform_fit": max(0, 10 - 2 * sum(1 for i in issues if i["location"].startswith("social")))},
                "issues": issues, "unsupported_claims": claims,
                "summary": "Demo mode: only rule-based checks ran (unsupported claims, platform length limits). "
                           "Grammar, consistency and audience-fit review need a live LLM.", "revisions": {}}

    def post_update(self, state, out):
        copy_, social = _copy.deepcopy(state["copy"]), _copy.deepcopy(state.get("social") or {})
        rev = out.get("revisions") or {}
        applied = []
        for field, val in (rev.get("copy") or {}).items():
            if field in copy_ and type(copy_[field]) is type(val):
                copy_[field] = val
                applied.append(f"copy.{field}")
        for plat, fields in (rev.get("social") or {}).items():
            if plat in social and isinstance(fields, dict):
                for f, val in fields.items():
                    if f in social[plat] and type(social[plat][f]) is type(val):
                        social[plat][f] = val
                        applied.append(f"social.{plat}.{f}")
        # Hard guarantees: enforce platform limits even if the LLM missed them.
        _, _, fixes = programmatic_checks({**state, "copy": copy_, "social": social})
        for plat, fields in fixes.items():
            social[plat].update(fields)
            applied += [f"social.{plat}.{f}" for f in fields]
        out["auto_fixes"] = applied
        return {"qa": out, "copy": copy_, "social": social}

    def summarize(self, out):
        s = "approved" if out.get("approved") else "needs attention"
        return f"{len(out['issues'])} issue(s) found, {len(out['auto_fixes'])} fix(es) applied — {s}"
