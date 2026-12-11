import uuid
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    Uuid,
    Enum as SQLEnum,
)

from typing import TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.user import User

class JobStatus(str, Enum):
    QUEUED = "queued"
    PLANNING = "planning"
    CODING = "coding"
    RENDERING = "rendering"
    FIXING = "fixing"
    DONE = "done"
    FAILED = "failed"
    UPLOADING = "uploading"

class JobDifficulty(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class JobDuration(str, Enum):
    SHORT = "short"
    MEDIUM = "medium"
    LONG = "long"

class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )

    prompt: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    status: Mapped[JobStatus] = mapped_column(
        SQLEnum(
            JobStatus,
            name="job_status",
            values_callable=lambda enum: [e.value for e in enum],
        ),
        default=JobStatus.QUEUED,
        nullable=False,
    )

    difficulty: Mapped[JobDifficulty] = mapped_column(
        SQLEnum(
            JobDifficulty,
            name="job_difficulty",
            values_callable=lambda enum: [e.value for e in enum],
        ),
        nullable=False,
    )

    duration: Mapped[JobDuration] = mapped_column(
        SQLEnum(
            JobDuration,
            name="job_duration",
            values_callable=lambda enum: [e.value for e in enum],
        ),
        nullable=False,
    )

    attempt: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    code: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    video_url: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True,
    )

    error: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user: Mapped["User"] = relationship(
        back_populates="jobs",
    )

    video_key: Mapped[str | None] = mapped_column(
        String(1024),
        nullable=True,
    )