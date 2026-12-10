from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job import Job, JobStatus
from app.schemas.job import JobCreate


def create_job(
    db: Session,
    user_id: int,
    data: JobCreate,
) -> Job:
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