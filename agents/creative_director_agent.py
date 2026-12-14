from agents.base import BaseAgent, brief, dump, revision_note

PALETTES = {"Professional": ["#1E3A8A", "#3B82F6", "#F8FAFC", "#0F172A"], "Funny": ["#7C3AED", "#F59E0B", "#FDF2F8", "#1F2937"],
            "Emotional": ["#9333EA", "#F472B6", "#FFF7ED", "#312E81"], "Luxury": ["#0F0A1F", "#C4B5FD", "#F5F3FF", "#7C3AED"],
            "Friendly": ["#6366F1", "#38BDF8", "#FFFFFF", "#1E1B4B"], "Persuasive": ["#4F46E5", "#EC4899", "#FFFFFF", "#111827"]}


class CreativeDirectorAgent(BaseAgent):
    key = "creative"
    name = "Creative Director Agent"
    description = "Designs visual concepts, palettes, layouts and ready-to-use image-generation prompts."
    icon = "palette"
    schema = {"concepts": [], "palette": [], "visual_style": "", "image_prompts": [], "poster_banner_concepts": []}
    system = ("You are an advertising creative director. Develop distinctive visual concepts and write detailed "
              "text-to-image prompts (subject, composition, lighting, colour, style, aspect ratio). Do not put "
              "long text inside the image.")

    def build_prompt(self, state):
        return (f"{brief(state['input'])}{revision_note(state['input'])}\n"
                f"Product analysis:\n{dump(state['product_analysis'])}\n\nAudience:\n{dump(state['audience'])}\n\n"
                f"Headlines/slogans:\n{dump({k: state['copy'][k] for k in ('headlines', 'slogans')})}\n\n"
                "Return JSON with keys:\n"
                '{"concepts": [{"name": "", "idea": "", "layout": "", "product_placement": "", "lighting": "", "background": ""}] (3 concepts),'
                ' "palette": ["4-5 hex colours"], "visual_style": "...",'
                ' "image_prompts": [{"label": "", "prompt": "detailed prompt", "aspect_ratio": "1:1|4:5|16:9|9:16"}] (4 prompts),'
                ' "poster_banner_concepts": [{"format": "Poster|Web banner|Story", "description": ""}] (3)}')

    def demo(self, state):
        i, pa, c = state["input"], state["product_analysis"], state["copy"]
        name, cat = i["product_name"], i["category"].lower()
        palette = PALETTES[i["tone"]]
        style = f"{i['tone'].lower()} {cat} advertising, clean composition, premium commercial photography"
        hero = pa["usps"][0] if pa["usps"] else name
        return {
            "palette": palette, "visual_style": style,
            "concepts": [
                {"name": "Hero Product", "idea": f"{name} centred as the hero, headline: “{c['headlines'][0]}”.",
                 "layout": "Product centre-right, headline top-left, CTA bottom", "product_placement": "Large, slightly angled, sharp focus",
                 "lighting": "Soft key light with a gentle rim light", "background": f"Smooth gradient using {palette[0]} and {palette[1]}"},
                {"name": "In Real Life", "idea": f"{i['customer_type']} using {name} in a {i['location']} setting.",
                 "layout": "Rule of thirds, product in the lower-right third", "product_placement": "In use, in the person's hands",
                 "lighting": "Natural daylight, warm tones", "background": "Lifestyle scene relevant to " + (i['interests'] or cat)},
                {"name": "Benefit Spotlight", "idea": f"Visual metaphor for: {hero}.", "layout": "Split layout: benefit icon left, product right",
                 "product_placement": "Floating with subtle shadow", "lighting": "High-contrast studio lighting", "background": f"Flat {palette[2]} with {palette[1]} accents"},
            ],
            "image_prompts": [
                {"label": "Hero shot", "prompt": f"Professional commercial photograph of {name}, a {cat}, centred on a smooth {palette[0]} to {palette[1]} gradient background, soft key light with rim light, sharp focus, generous negative space for headline, premium advertising style, ultra detailed", "aspect_ratio": "1:1"},
                {"label": "Lifestyle", "prompt": f"{i['customer_type']} aged {i['age_group']} using {name} in a bright, natural setting in {i['location']}, candid lifestyle photography, warm daylight, shallow depth of field, {i['tone'].lower()} mood", "aspect_ratio": "4:5"},
                {"label": "Banner", "prompt": f"Wide web banner background for {name} ({cat}), {palette[0]} and {palette[1]} colour palette, abstract geometric shapes, product on the right third, empty left side for copy, modern, clean", "aspect_ratio": "16:9"},
                {"label": "Story", "prompt": f"Vertical mobile story ad for {name}: product close-up, bold colour blocking in {palette[1]}, dynamic angle, studio lighting, space at top and bottom for text", "aspect_ratio": "9:16"},
            ],
            "poster_banner_concepts": [
                {"format": "Poster", "description": f"Large product hero with the headline “{c['headlines'][0]}” and CTA “{c['ctas'][0]}” in a bottom bar."},
                {"format": "Web banner", "description": f"Left: slogan “{c['slogans'][0]}”. Right: product on gradient. CTA button in {palette[1]}."},
                {"format": "Story", "description": "Three swipe frames: problem → product → offer with CTA sticker."},
            ],
        }

    def summarize(self, out):
        return f"{len(out['concepts'])} concepts, {len(out['image_prompts'])} image prompts"
