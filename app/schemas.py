from pydantic import BaseModel, Field

class BrandIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    audience: str = ""
    offer: str = ""
    positioning: str = ""
    voice: str = ""
    pillars: list[str] = Field(default_factory=list)

class BrandOut(BrandIn):
    id: int
    class Config: from_attributes = True

class IdeaIn(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    hook: str = ""
    format: str = ""
    funnel_stage: str = ""
    pillar: str = ""
    cta: str = ""

class IdeaOut(IdeaIn):
    id: int
    brand_id: int
    class Config: from_attributes = True

class CalendarIn(BaseModel):
    days: int = Field(default=14, ge=1, le=30)
    platforms: list[str] = Field(default_factory=lambda: ["Instagram"])
    posts_per_week: int = Field(default=4, ge=1, le=14)

class ScriptIn(BaseModel):
    topic: str = Field(min_length=1)
    format: str = "Reels"
    audience: str = ""
    objective: str = "Engagement"
    tone: str = "Natural"

class InsightsIn(BaseModel):
    items: list[dict]
