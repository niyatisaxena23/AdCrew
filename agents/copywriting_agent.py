from agents.base import BaseAgent, brief, dump, revision_note
from services.text_utils import make_hashtags, split_items

HEADLINES = {
    "Professional": ["{name}: {benefit}", "Built for {audience}. Delivered by {name}.", "{name} — a smarter choice in {category}",
                     "Meet {name}: {feature}", "Raise your standard with {name}"],
    "Funny": ["{name} walked in and everything got easier", "Your {category} just got an upgrade (you're welcome)",
              "{name}: because {benefit} shouldn't be hard", "Plot twist: {feature}", "Less stress, more {name}"],
    "Emotional": ["Because you deserve {benefit}", "{name}: made for moments that matter",
                  "For everyone who ever wished for {benefit}", "Feel the difference with {name}", "Your story, made better by {name}"],
    "Luxury": ["{name}. Refined in every detail.", "The art of {benefit}", "Where {category} becomes an experience",
               "{name} — {feature}", "For those who notice the difference"],
    "Friendly": ["Say hi to {name} 👋", "{name}: {benefit}, made simple", "Hey {audience} — this one's for you",
                 "Meet your new favourite {category}", "{feature}? Yes please."],
    "Persuasive": ["Get {benefit} with {name} — today", "Why settle? Choose {name}", "{name}: the smart upgrade for {audience}",
                   "Don't miss {name}", "{feature}. {benefit}. Start now."],
}
CTAS = {"Sales": ["Shop now", "Order today", "Get yours now", "Buy {name}"],
        "Brand Awareness": ["Discover {name}", "Learn more", "Meet {name}", "See what's new"],
        "Engagement": ["Tell us what you think", "Share with a friend", "Join the conversation", "Tag someone who needs this"],
        "Product Launch": ["Be among the first", "Pre-order now", "Join the launch", "Get early access"]}


class CopywritingAgent(BaseAgent):
    key = "copy"
    name = "Advertisement Copywriting Agent"
    description = "Writes the description, headlines, slogans, captions, calls-to-action and hashtags."
    icon = "pen-line"
    schema = {"product_description": "", "headlines": [], "slogans": [], "captions": [], "ctas": [], "hashtags": []}
    system = ("You are an award-winning advertising copywriter. Write persuasive, original, on-brand copy that "
              "matches the requested tone and objective and speaks directly to the audience.")

    def build_prompt(self, state):
        return (f"{brief(state['input'])}{revision_note(state['input'])}\n"
                f"Product analysis:\n{dump(state['product_analysis'])}\n\nAudience analysis:\n{dump(state['audience'])}\n\n"
                "Return JSON with keys:\n"
                '{"product_description": "80-120 word marketing description", "headlines": ["5 headlines"],'
                ' "slogans": ["5 slogans/taglines"], "captions": ["3 promotional captions of different lengths"],'
                ' "ctas": ["5 calls-to-action"], "hashtags": ["10 hashtags starting with #"]}')

    def demo(self, state):
        i, pa = state["input"], state["product_analysis"]
        feats, bens = pa["key_features"] or ["quality you can feel"], pa["benefits"] or ["a better everyday experience"]
        ctx = dict(name=i["product_name"], benefit=bens[0].rstrip("."), feature=feats[0].rstrip("."),
                   audience=i["customer_type"].lower(), category=i["category"].lower())
        price = f" Starting at {i['price']}." if i.get("price") else ""
        desc = (f"{i['product_name']} brings {', '.join(f.lower() for f in feats[:3])} to {i['customer_type'].lower()}s in "
                f"{i['location']}. {i['description'].rstrip('.')}. The result: {bens[0].lower().rstrip('.')}.{price}")
        return {
            "product_description": desc,
            "headlines": [t.format(**ctx) for t in HEADLINES[i["tone"]]],
            "slogans": [f"{ctx['name']}. {ctx['benefit'].capitalize()}.", f"Made for {ctx['audience']}s.",
                        f"{ctx['feature'].capitalize()}, every day.", f"Choose {ctx['name']}.", f"{ctx['category'].capitalize()}, reimagined."],
            "captions": [f"{ctx['name']} is here — {ctx['benefit']}.",
                         f"{ctx['feature'].capitalize()}. {ctx['benefit'].capitalize()}. That's {ctx['name']}.{price}",
                         f"Looking for {ctx['category']} that fits your life? {desc}"],
            "ctas": [c.format(**ctx) for c in CTAS[i["objective"]]] + [f"Visit us in {i['location']}"],
            "hashtags": make_hashtags(i["product_name"], i["category"], *split_items(i["interests"], 4),
                                      i["objective"], i["customer_type"], i["location"], "NewArrival", "MustHave", n=10),
        }

    def summarize(self, out):
        return f"{len(out['headlines'])} headlines, {len(out['slogans'])} slogans, {len(out['captions'])} captions"
