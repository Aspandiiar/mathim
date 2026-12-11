import json
import time
from uuid import UUID

from app.db.database import SessionLocal
from app.models.job import JobStatus
from app.services.job_service import get_job_by_id


TERMINAL_STATUSES = {
    JobStatus.DONE,
    JobStatus.FAILED,
}


def stream_job_events(job_id: UUID, user_id: int):
    previous_data = None

    while True:
        with SessionLocal() as db:
            job = get_job_by_id(
                db=db,
                job_id=job_id,
                user_id=user_id,
            )

            if job is None:
                yield 'event: error\ndata: {"detail":"Job not found"}\n\n'
                return

            data = {
                "id": str(job.id),
                "status": job.status.value,
                "attempt": job.attempt,
                "video_url": job.video_url,
                "error": job.error,
            }

            is_terminal = job.status in TERMINAL_STATUSES

        if data != previous_data:
            yield f"event: status\ndata: {json.dumps(data)}\n\n"
            previous_data = data
        else:
            yield ": heartbeat\n\n"

        if is_terminal:
            return

        time.sleep(1)