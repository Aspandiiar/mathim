from pathlib import Path
from unittest.mock import Mock

from sqlalchemy import select

from app.db.database import SessionLocal
from app.models.user import User
from app.models.job import (
    Job,
    JobStatus,
    JobDifficulty,
    JobDuration,
)
from app.services.job_service import ClaimedJob
from app.workers.job_worker import JobWorker

from mathim_engine.pipeline import Pipeline
from mathim_engine.schemas import AnimationPlan


pipeline = Pipeline()

# Use a previously tested animation plan
plan_path = Path.home() / "mathim-lab/outputs/plan.json"

plan = AnimationPlan.model_validate_json(
    plan_path.read_text(encoding="utf-8")
)

# Use a trusted, manually written scene
scene_path = Path.home() / "mathim-lab/scene.py"

code = scene_path.read_text(encoding="utf-8")
code = code.replace("ParabolaScene", "GeneratedScene")

pipeline.planner = Mock()
pipeline.planner.plan.return_value = plan

pipeline.coder = Mock()
pipeline.coder.generate.return_value = code

pipeline.fixer = Mock()
pipeline.fixer.fix.side_effect = RuntimeError(
    "Unexpected fixer call"
)

worker = JobWorker(pipeline)


# Create a dedicated test job
with SessionLocal() as db:
    user = db.scalar(select(User).limit(1))

    if user is None:
        raise RuntimeError("No registered users found")

    job = Job(
        user_id=user.id,
        prompt="Worker integration test: parabola",
        difficulty=JobDifficulty.BEGINNER,
        duration=JobDuration.SHORT,
        status=JobStatus.PLANNING,
    )

    db.add(job)
    db.commit()
    db.refresh(job)

    claimed = ClaimedJob(
        id=job.id,
        prompt=job.prompt,
        difficulty=job.difficulty.value,
        duration=job.duration.value,
    )


print("\n--- TEST JOB ---")
print("Job ID:", claimed.id)

worker.process_job(claimed)


# Verify the result in PostgreSQL
with SessionLocal() as db:
    job = db.get(Job, claimed.id)

    print("\n--- WORKER RESULT ---")
    print("Job ID:", job.id)
    print("Status:", job.status.value)
    print("Attempt:", job.attempt)
    print("Video URL:", job.video_url)
    print("Code saved:", job.code is not None)
    print("Error:", job.error)

    assert job.status == JobStatus.DONE
    assert job.video_url is not None
    assert job.code is not None
    assert job.error is None

    video_path = (
        pipeline.output_dir
        / str(job.id)
        / "attempt-0"
        / "GeneratedScene.mp4"
    )

    assert video_path.is_file()
    assert video_path.stat().st_size > 0

    print("Video file:", video_path)

print("\nWorker integration test: PASSED")