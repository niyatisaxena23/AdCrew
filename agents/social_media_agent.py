from agents.base import BaseAgent, _coerce, brief, dump, revision_note
from services.text_utils import make_hashtags, trim

PLATFORM_RULES = {
    "Instagram": "Hook in the first line, 60-150 words, emojis welcome, line breaks, 8-12 hashtags at the end.",
    "Facebook": "Conversational promotional copy, 40-100 words, ends with an engagement question and a clear CTA, 0-3 hashtags.",
    "LinkedIn": "Professional, informative, business value first, 100-200 words, short paragraphs, 3-5 hashtags, no slang.",
    "YouTube": "Provide a video TITLE (max 100 chars) and a DESCRIPTION (first 2 lines are the hook, then details and CTA), 3-5 hashtags.",
    "X": "A single post of at most 270 characters including hashtags (1-2 hashtags).",
    "WhatsApp": "Concise message under 400 characters, friendly, one emoji max per line, direct CTA, include a [link] placeholder.",
}
PLATFORM_LIMITS = {"X": 280, "Instagram": 2200, "WhatsApp": 1000, "Facebook": 63000, "LinkedIn": 3000, "YouTube": 5000}
FIELDS = {"title": "", "post": "", "hashtags": [], "cta": "", "notes": ""}


class SocialMediaAgent(BaseAgent):
    key = "social"
    name = "Social Media Optimization Agent"
    description = "Adapts the copy to each selected platform's length, tone, hashtags and format."
    icon = "share-2"
    schema = {}
    system = ("You are a social media strategist who knows each platform's format conventions and character limits. "
              "Adapt the supplied copy for every requested platform; do not just copy-paste.")

    def build_prompt(self, state):
        plats = state["input"]["platforms"]
        rules = "\n".join(f"- {p}: {PLATFORM_RULES[p]}" for p in plats)
        shape = '{"<Platform>": {"title": "YouTube only, else empty", "post": "...", "hashtags": ["#..."], "cta": "...", "notes": "format tips"}}'
        return (f"{brief(state['input'])}{revision_note(state['input'])}\n"
                f"Copy from the copywriting agent:\n{dump(state['copy'])}\n\nAudience tone: {state['audience']['recommended_tone']}\n"
                f"Platform rules:\n{rules}\n\nReturn JSON keyed by platform name ({', '.join(plats)}) in this shape:\n{shape}")

    def normalize(self, out):
        return {p: {k: _coerce(v.get(k), d) for k, d in FIELDS.items()} for p, v in out.items() if isinstance(v, dict)}

    def run(self, state):
        result = super().run(state)
        missing = [p for p in state["input"]["platforms"] if p not in result]
        if missing:
            from services.llm import LLMError
            raise LLMError(f"Social agent omitted platforms: {', '.join(missing)}")
        return {p: result[p] for p in state["input"]["platforms"]}

    def demo(self, state):
        i, c = state["input"], state["copy"]
        name, head = i["product_name"], c["headlines"][0]
        head = head if head[-1] in ".!?" else head + "."
        cta = c["ctas"][0]
        tags = c["hashtags"]
        cap = c["captions"][0]
        feats = state["product_analysis"]["key_features"][:3]
        builders = {
            "Instagram": lambda: dict(post=f"{head} ✨\n\n{cap}\n\n{c['captions'][1]}\n\n👉 {cta}", hashtags=tags[:10], cta=cta,
                                      notes="Pair with a square or 4:5 product visual; put hashtags after a line break."),
            "Facebook": lambda: dict(post=f"{head}\n\n{c['captions'][2]}\n\nWhat would you use {name} for? Tell us below 👇\n{cta}!",
                                     hashtags=tags[:2], cta=cta, notes="Use a link preview or single image; keep the question to drive comments."),
            "LinkedIn": lambda: dict(post=f"{name}: {state['product_analysis']['summary']}\n\nWhat stands out:\n" +
                                     "\n".join(f"• {f}" for f in feats) + f"\n\n{cta} to learn more.", hashtags=tags[:4], cta=cta,
                                     notes="Business tone; consider a document carousel or short video."),
            "YouTube": lambda: dict(title=trim(f"{name} — {head.rstrip('.')}", 100),
                                    post=f"{cap}\n\nIn this video: what {name} is, who it's for, and why it matters.\n\n{cta}.",
                                    hashtags=tags[:4], cta=cta, notes="Title ≤100 chars; first two description lines show in search."),
            "X": lambda: dict(post=trim(f"{head} {cta}.", 240) + " " + " ".join(tags[:2]), hashtags=tags[:2], cta=cta,
                              notes="Under 280 characters including hashtags."),
            "WhatsApp": lambda: dict(post=f"Hi! 👋 {head}\n{cap}\n{cta}: [link]", hashtags=[], cta=cta,
                                     notes="Keep it short; add the real link before sending."),
        }
        return {p: {**FIELDS, **builders[p]()} for p in i["platforms"]}

    def summarize(self, out):
        return "Optimised for " + ", ".join(out.keys())
