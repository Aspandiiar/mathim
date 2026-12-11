from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class ScenePlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    explanation: str
    visual_description: str
    formulas: list[str] = Field(default_factory=list)
    duration: int = Field(gt=0, le=120)


class AnimationPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    objective: str

    difficulty: Literal[
        "beginner",
        "intermediate",
        "advanced",
    ]

    estimated_duration: int = Field(gt=0, le=300)

    scenes: list[ScenePlan] = Field(
        min_length=1,
        max_length=20,
    )