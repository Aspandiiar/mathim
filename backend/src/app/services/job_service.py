from uuid import UUID

from datetime import datetime, timedelta, timezone
from sqlalchemy import func, select
from fastapi import HTTPException
from app.core.config import settings
from app.models.user import User
from sqlalchemy.orm import Session
from dataclasses import dataclass

from app.models.job import Job, JobStatus
from app.schemas.job import JobCreate


def create_job(
    db: Session,
    user_id: int,
    data: JobCreate,
) -> Job:
    # Serialize concurrent submissions from the same account.
    db.scalar(select(User.id).where(User.id == user_id).with_for_update())
    recent = datetime.now(timezone.utc) - timedelta(days=1)
    active, daily = db.execute(
        select(
            func.count().filter(Job.status.not_in([JobStatus.DONE, JobStatus.FAILED])),
            func.count().filter(Job.created_at >= recent),
        ).where(Job.user_id == user_id)
    ).one()
    if active >= settings.active_job_limit or daily >= settings.daily_job_limit:
        raise HTTPException(429, "Generation limit reached. Try again later.")
    job = Job(
        user_id=user_id,
        prompt=data.prompt,
        difficulty=data.difficulty,
        duration=data.duration,
        status=JobStatus.QUEUED,
    )

    db.add(job)
    db.commit()
    db.refresh(job)

    return job


def get_user_jobs(
    db: Session,
    user_id: int,
) -> list[Job]:
    stmt = (
        select(Job)
        .where(Job.user_id == user_id)
        .order_by(Job.created_at.desc())
    )

    return list(db.scalars(stmt).all())


def get_job_by_id(
    db: Session,
    job_id: UUID,
    user_id: int,
) -> Job | None:
    stmt = select(Job).where(
        Job.id == job_id,
        Job.user_id == user_id,
    )

    return db.scalar(stmt)


@dataclass(frozen=True)
class ClaimedJob:
    id: UUID
    prompt: str
    difficulty: str
    duration: str


def claim_next_job(db: Session) -> ClaimedJob | None:
    stmt = (
        select(Job)
        .where(Job.status == JobStatus.QUEUED)
        .order_by(Job.created_at.asc(), Job.id.asc())
        .with_for_update(skip_locked=True)
        .limit(1)
    )

    job = db.scalar(stmt)

    if job is None:
        db.rollback()
        return None

    job.status = JobStatus.PLANNING

    claimed = ClaimedJob(
        id=job.id,
        prompt=job.prompt,
        difficulty=job.difficulty.value,
        duration=job.duration.value,
    )

    db.commit()

    return claimed

def update_job_progress(
    db: Session,
    job_id: UUID,
    status: JobStatus,
    attempt: int,
) -> None:
    job = db.get(Job, job_id)

    if job is None:
        raise ValueError("Job not found")

    job.status = status
    job.attempt = attempt

    db.commit()


def finish_job(
    db: Session,
    job_id: UUID,
    success: bool,
    code: str | None,
    video_url: str | None,
    error: str | None,
    attempt: int,
    video_key: str | None = None,
) -> None:
    job = db.get(Job, job_id)

    if job is None:
        raise ValueError("Job not found")

    job.status = (
        JobStatus.DONE if success else JobStatus.FAILED
    )

    job.code = code
    job.video_url = video_url
    job.video_key = video_key
    job.error = error
    job.attempt = attempt

    db.commit()