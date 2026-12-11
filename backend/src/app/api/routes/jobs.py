from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse, RedirectResponse

from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.schemas.job import JobCreate, JobResponse
from app.services import job_service
from app.services.video_service import get_video_path
from app.models.job import JobStatus
from app.services.storage_service import StorageService
from fastapi.responses import StreamingResponse
from app.services.event_service import stream_job_events


router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"],
)


@router.post(
    "",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_job(
    data: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return job_service.create_job(
        db=db,
        user_id=current_user.id,
        data=data,
    )


@router.get("", response_model=list[JobResponse])
def get_jobs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return job_service.get_user_jobs(
        db=db,
        user_id=current_user.id,
    )


@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = job_service.get_job_by_id(
        db=db,
        job_id=job_id,
        user_id=current_user.id,
    )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )

    return job


@router.get("/{job_id}/video")
def get_job_video(
    job_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = job_service.get_job_by_id(
        db=db,
        job_id=job_id,
        user_id=current_user.id,
    )

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    if job.status != JobStatus.DONE:
        raise HTTPException(
            status_code=409,
            detail="Video is not ready",
        )

    if not job.video_key:
        # Historical jobs rendered before object storage was introduced.
        path = get_video_path(job.id, job.attempt)
        if path is not None:
            return FileResponse(path, media_type="video/mp4",
                                headers={"Cache-Control": "private, no-store"})
        raise HTTPException(
            status_code=404,
            detail="Video not found",
        )

    storage = StorageService(signing=True)

    url = storage.generate_presigned_url(
        object_key=job.video_key,
        expires_in=600,
    )

    return RedirectResponse(
        url=url,
        status_code=307,
        headers={
            "Cache-Control": "private, no-store",
        },
    )


@router.get("/{job_id}/events")
def get_job_events(
    job_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_id = current_user.id

    job = job_service.get_job_by_id(
        db=db,
        job_id=job_id,
        user_id=user_id,
    )

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    db.close()

    return StreamingResponse(
        stream_job_events(
            job_id=job_id,
            user_id=user_id,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-store",
            "X-Accel-Buffering": "no",
        },
    )
