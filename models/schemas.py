"""Pydantic request models with input validation."""
from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator

Platform = Literal["Instagram", "Facebook", "LinkedIn", "YouTube", "X", "WhatsApp"]
Objective = Literal["Brand Awareness", "Sales", "Engagement", "Product Launch"]
Tone = Literal["Professional", "Funny", "Emotional", "Luxury", "Friendly", "Persuasive"]
ContentType = Literal["Text Advertisement", "Poster Concept", "Video Advertisement", "Complete Campaign"]
Section = Literal["product_analysis", "audience", "copy", "social", "creative", "video"]


class CampaignInput(BaseModel):
    # Product
    product_name: str = Field(min_length=1, max_length=120)
    category: str = Field(min_length=1, max_length=80)
    description: str = Field(min_length=10, max_length=3000)
    features: str = Field(default="", max_length=2000)
    benefits: str = Field(default="", max_length=2000)
    price: Optional[str] = Field(default=None, max_length=40)
    image_data: Optional[str] = Field(default=None, max_length=2_800_000)  # data URL, preview only
    # Audience
    age_group: str = Field(min_length=1, max_length=40)
    gender: Optional[str] = Field(default=None, max_length=40)
    location: str = Field(min_length=1, max_length=120)
    interests: str = Field(default="", max_length=500)
    customer_type: str = Field(min_length=1, max_length=80)
    audience_description: str = Field(default="", max_length=1500)
    # Preferences
    objective: Objective = "Sales"
    tone: Tone = "Friendly"
    language: str = Field(default="English", min_length=2, max_length=40)
    platforms: list[Platform] = Field(min_length=1)
    content_type: ContentType = "Complete Campaign"

    @field_validator("product_name", "category", "description", "age_group", "location", "customer_type")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("must not be blank")
        return v.strip()

    @field_validator("image_data")
    @classmethod
    def must_be_image(cls, v):
        if v and not v.startswith("data:image/"):
            raise ValueError("image_data must be an image data URL")
        return v


class RegenerateRequest(BaseModel):
    campaign_id: int
    section: Section
    instructions: Optional[str] = Field(default=None, max_length=500)


class CampaignUpdate(BaseModel):
    data: dict


class ImageRequest(BaseModel):
    prompt: str = Field(min_length=5, max_length=2000)
    size: str = "1024x1024"
