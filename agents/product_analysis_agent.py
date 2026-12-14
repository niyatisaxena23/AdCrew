from agents.base import BaseAgent, brief, revision_note
from services.text_utils import split_items


class ProductAnalysisAgent(BaseAgent):
    key = "product_analysis"
    name = "Product Analysis Agent"
    description = "Understands the product, extracts features, benefits, USPs and key marketing points."
    icon = "package-search"
    schema = {"category": "", "summary": "", "key_features": [], "benefits": [], "usps": [], "marketing_points": []}
    system = ("You are a senior product marketing analyst. Analyse the product and extract what matters for "
              "advertising. Be specific and grounded in the supplied information.")

    def build_prompt(self, state):
        return (f"{brief(state['input'])}{revision_note(state['input'])}\n"
                "Return JSON with keys:\n"
                '{"category": "refined product category", "summary": "2-3 sentence product understanding",'
                ' "key_features": ["..."], "benefits": ["customer-facing benefits"],'
                ' "usps": ["3-4 unique selling propositions"], "marketing_points": ["4-6 key marketing points"]}')

    def demo(self, state):
        i = state["input"]
        feats, bens = split_items(i["features"]), split_items(i["benefits"])
        usps = [f"{f} — {b}" for f, b in zip(feats, bens)][:3] or (feats[:3] or [i["description"][:80]])
        return {
            "category": i["category"],
            "summary": f"{i['product_name']} is a {i['category'].lower()} offering. {i['description'][:220]}",
            "key_features": feats, "benefits": bens, "usps": usps,
            "marketing_points": (bens + feats)[:5] + ([f"Priced at {i['price']}"] if i.get("price") else []),
        }

    def summarize(self, out):
        return f"{len(out['usps'])} USPs, {len(out['key_features'])} features identified in '{out['category']}'"
