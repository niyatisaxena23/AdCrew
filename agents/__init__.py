from agents.product_analysis_agent import ProductAnalysisAgent
from agents.audience_agent import AudienceAgent
from agents.copywriting_agent import CopywritingAgent
from agents.social_media_agent import SocialMediaAgent
from agents.creative_director_agent import CreativeDirectorAgent
from agents.video_agent import VideoAgent
from agents.quality_agent import QualityAgent

# Execution order == workflow order
PIPELINE = [ProductAnalysisAgent(), AudienceAgent(), CopywritingAgent(), SocialMediaAgent(),
            CreativeDirectorAgent(), VideoAgent(), QualityAgent()]
AGENTS_BY_KEY = {a.key: a for a in PIPELINE}
