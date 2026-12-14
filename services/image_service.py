"""Optional image generation through an OpenAI-compatible /images/generations endpoint."""
import httpx
from config import settings


def image_enabled() -> bool:
    return bool(settings.image_key)


def generate_image(prompt: str, size: str = "1024x1024") -> str:
    """Return a data URL or hosted URL. Raises RuntimeError with a readable message on failure."""
    if not image_enabled():
        raise RuntimeError("Image generation is not configured. Set IMAGE_API_KEY in backend/.env.")
    r = httpx.post(f"{settings.image_base}/images/generations",
                   headers={"Authorization": f"Bearer {settings.image_key}"},
                   json={"model": settings.image_model, "prompt": prompt, "size": size, "n": 1}, timeout=180)
    if r.status_code >= 400:
        raise RuntimeError(f"Image API error {r.status_code}: {r.text[:300]}")
    item = r.json()["data"][0]
    if item.get("b64_json"):
        return f"data:image/png;base64,{item['b64_json']}"
    if item.get("url"):
        return item["url"]
    raise RuntimeError("Image API returned no image")
