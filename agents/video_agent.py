from agents.base import BaseAgent, brief, dump, revision_note


class VideoAgent(BaseAgent):
    key = "video"
    name = "Video Advertisement Agent"
    description = "Writes the video script: scenes, voiceover, music, transitions and duration."
    icon = "clapperboard"
    schema = {"title": "", "duration_recommendation": "", "scenes": [], "voiceover_script": "", "music_style": "", "effects": []}
    system = ("You are a video ad producer and scriptwriter. Create a tight short-form promotional video plan "
              "with scene-by-scene visuals and voiceover.")

    def build_prompt(self, state):
        return (f"{brief(state['input'])}{revision_note(state['input'])}\n"
                f"Product analysis:\n{dump(state['product_analysis'])}\n\nAudience:\n{dump(state['audience'])}\n\n"
                f"Copy:\n{dump({k: state['copy'][k] for k in ('headlines', 'slogans', 'ctas')})}\n\n"
                f"Creative direction:\n{dump(state.get('creative') or 'not requested')}\n\n"
                "Return JSON with keys:\n"
                '{"title": "", "duration_recommendation": "e.g. 30 seconds, with reasoning", "scenes": [{"scene": 1, "duration": "0-5s",'
                ' "visual": "", "voiceover": "", "transition": ""}] (4-6 scenes), "voiceover_script": "full voiceover text",'
                ' "music_style": "", "effects": ["visual effects/transitions"]}')

    def demo(self, state):
        i, pa, c = state["input"], state["product_analysis"], state["copy"]
        name = i["product_name"]
        pain = state["audience"]["pain_points"][0] if state["audience"]["pain_points"] else "an everyday challenge"
        ben = pa["benefits"][0] if pa["benefits"] else "a better experience"
        feat = pa["key_features"][0] if pa["key_features"] else name
        plan = [("0-5s", f"Close-up of the problem: {pain}", f"{pain}.", "Quick cut"),
                ("5-12s", f"Product reveal: {name} on a clean background", f"Meet {name}.", "Slide-in"),
                ("12-20s", f"Showcase of {feat}", f"{feat}.", "Match cut"),
                ("20-26s", f"{i['customer_type']} enjoying {ben}", f"{ben.capitalize()}.", "Cross-dissolve"),
                ("26-30s", f"Logo, slogan “{c['slogans'][0]}”, CTA “{c['ctas'][0]}”", f"{c['slogans'][0]} {c['ctas'][0]}.", "Fade out")]
        scenes = [{"scene": n + 1, "duration": d, "visual": v, "voiceover": vo, "transition": t} for n, (d, v, vo, t) in enumerate(plan)]
        music = {"Luxury": "Slow, cinematic ambient", "Funny": "Playful upbeat pop", "Emotional": "Warm piano and strings",
                 "Professional": "Modern corporate", "Friendly": "Light acoustic pop", "Persuasive": "Energetic electronic"}[i["tone"]]
        return {"title": f"{name} — {c['headlines'][0]}", "duration_recommendation": "30 seconds (15 s cut-down for Stories/Reels)",
                "scenes": scenes, "voiceover_script": " ".join(s["voiceover"] for s in scenes), "music_style": music,
                "effects": ["Kinetic text for the headline", "Soft zoom on product shots", "Brand-colour end card"]}

    def summarize(self, out):
        return f"{len(out['scenes'])} scenes, {out['duration_recommendation'][:30]}"
