import logging
import time

from app.db.database import SessionLocal
from app.models.job import JobStatus
from app.models.user import User
from app.services.job_service import (
    claim_next_job,
    update_job_progress,
    finish_job,
    ClaimedJob,
)
from app.services.storage_service import StorageService
from mathim_engine.pipeline import Pipeline


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

logger = logging.getLogger(__name__)


DURATION_SECONDS = {
    "short": 15,
    "medium": 30,
    "long": 60,
}


class JobWorker:
    def __init__(self, pipeline: Pipeline):
        self.pipeline = pipeline
        self.storage = StorageService()

    def claim_job(self) -> ClaimedJob | None:
        with SessionLocal() as db:
            return claim_next_job(db)

    def process_job(self, job: ClaimedJob) -> None:
        logger.info("Processing job %s", job.id)

        current_attempt = 0

        def on_status(status: str, attempt: int):
            nonlocal current_attempt

            current_attempt = attempt

            logger.info(
                "Job %s | %s | attempt=%s",
                job.id,
                status,
                attempt,
            )

            if status in {"done", "failed"}:
                return

            with SessionLocal() as db:
                update_job_progress(
                    db=db,
                    job_id=job.id,
                    status=JobStatus(status),
                    attempt=attempt,
                )

        try:
            result = self.pipeline.run(
                job_id=str(job.id),
                prompt=job.prompt,
                difficulty=job.difficulty,
                duration=DURATION_SECONDS[job.duration],
                on_status=on_status,
            )

            success = (
                result.success
                and result.video_path is not None
            )

            video_key = None

            if success:
                on_status("uploading", current_attempt)

                video_key = self.storage.upload_video(
                    file_path=result.video_path,
                    object_key=f"jobs/{job.id}/video.mp4",
                )

            with SessionLocal() as db:
                finish_job(
                    db=db,
                    job_id=job.id,
                    success=success,
                    code=result.code,
                    video_url=(
                        f"/jobs/{job.id}/video"
                        if success else None
                    ),
                    video_key=video_key,
                    error=(
                        None if success
                        else result.error or "Generation failed"
                    ),
                    attempt=current_attempt,
                )

            logger.info(
                "Job %s finished | success=%s",
                job.id,
                success,
            )

        except Exception:
            logger.exception("Job %s failed", job.id)

            with SessionLocal() as db:
                finish_job(
                    db=db,
                    job_id=job.id,
                    success=False,
                    code=None,
                    video_url=None,
                    error="Internal generation error",
                    attempt=current_attempt,
                )

    def run_forever(self):
        logger.info("Mathim Worker started")

        while True:
            try:
                job = self.claim_job()

                if job is None:
                    time.sleep(2)
                    continue

                self.process_job(job)

            except Exception:
                logger.exception("Worker error")
                time.sleep(5)


if __name__ == "__main__":
    JobWorker(Pipeline()).run_forever()
