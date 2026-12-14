"""Small helpers shared by the agents' demo-mode generators."""
import re


def split_items(text: str, limit: int = 8) -> list[str]:
    parts = re.split(r"[\n;•]+|,(?![^()]*\))", text or "")
    items = [p.strip(" -•\t") for p in parts if p and p.strip(" -•\t")]
    return items[:limit]


def to_hashtag(phrase: str) -> str:
    words = re.findall(r"[A-Za-z0-9]+", phrase or "")
    return "#" + "".join(w.capitalize() for w in words) if words else ""


def make_hashtags(*phrases: str, n: int = 8) -> list[str]:
    seen, out = set(), []
    for p in phrases:
        h = to_hashtag(p)
        if h and h.lower() not in seen and len(h) <= 30:
            seen.add(h.lower())
            out.append(h)
    return out[:n]


def trim(text: str, n: int) -> str:
    text = (text or "").strip()
    if len(text) <= n:
        return text
    return text[: n - 1].rsplit(" ", 1)[0].rstrip(",;:.") + "…"
