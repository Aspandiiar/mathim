from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.job import (
    JobStatus,
    JobDifficulty,
    JobDuration,
)


class JobCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    prompt: str = Field(
        min_length=10,
        max_length=2000,
    )

    difficulty: JobDifficulty = JobDifficulty.BEGINNER
    duration: JobDuration = JobDuration.SHORT


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    prompt: str
    status: JobStatus
    difficulty: JobDifficulty
    duration: JobDuration
    attempt: int

    code: str | None
    video_url: str | None
    error: str | None

    created_at: datetime
    updated_at: datetime