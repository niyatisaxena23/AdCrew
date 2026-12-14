from agents.base import BaseAgent, brief, dump, revision_note
from services.text_utils import split_items

TONE_RATIONALE = {
    "Professional": "credibility and clarity build trust with this audience",
    "Funny": "humour makes the ad memorable and shareable",
    "Emotional": "story-led messaging connects with personal motivations",
    "Luxury": "understated, aspirational language signals quality",
    "Friendly": "a warm, conversational voice feels approachable",
    "Persuasive": "clear benefits and urgency drive action",
}


class AudienceAgent(BaseAgent):
    key = "audience"
    name = "Target Audience Agent"
    description = "Profiles the selected audience: interests, behaviour, pain points, tone and strategy."
    icon = "users"
    schema = {"segment_summary": "", "interests": [], "preferences": [], "buying_behavior": "",
              "pain_points": [], "recommended_tone": "", "tone_rationale": "", "strategies": []}
    system = ("You are a consumer-insights strategist. Build an actionable profile of the target audience "
              "for this product and recommend how to speak to them.")

    def build_prompt(self, state):
        return (f"{brief(state['input'])}{revision_note(state['input'])}\n"
                f"Product analysis from the previous agent:\n{dump(state['product_analysis'])}\n\n"
                "Return JSON with keys:\n"
                '{"segment_summary": "...", "interests": ["..."], "preferences": ["..."],'
                ' "buying_behavior": "how they research and decide", "pain_points": ["..."],'
                ' "recommended_tone": "tone name", "tone_rationale": "why", "strategies": ["4-5 advertising strategies"]}')

    def demo(self, state):
        i = state["input"]
        interests = split_items(i["interests"]) or ["value for money", "convenience"]
        who = f"{i['customer_type']} aged {i['age_group']} in {i['location']}"
        return {
            "segment_summary": f"{who}. {i['audience_description']}".strip(),
            "interests": interests,
            "preferences": ["Clear, honest product information", "Social proof and easy next steps",
                            f"Content in {i['language']}"],
            "buying_behavior": f"{i['customer_type']} audiences typically compare options on social platforms before buying.",
            "pain_points": [f"Unsure whether {i['product_name']} fits their needs",
                            "Too many similar products to choose from", "Wants clear value for the price"],
            "recommended_tone": i["tone"],
            "tone_rationale": f"{i['tone']} tone: {TONE_RATIONALE.get(i['tone'], 'it fits the audience')}.",
            "strategies": [f"Lead with the main benefit for {interests[0]}", "Use a single, clear call-to-action",
                           f"Tailor each platform to how {i['age_group']} users browse",
                           f"Align creative with the '{i['objective']}' objective"],
        }

    def summarize(self, out):
        return f"{len(out['pain_points'])} pain points, tone: {out['recommended_tone']}"
