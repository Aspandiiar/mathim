from pathlib import Path
from uuid import UUID

from mathim_engine.config import settings


def get_video_path(
    job_id: UUID,
    attempt: int,
) -> Path | None:

    if attempt < 0:
        return None

    output_dir = settings.output_dir.resolve()

    path = (
        output_dir
        / str(job_id)
        / f"attempt-{attempt}"
        / "GeneratedScene.mp4"
    )

    if not path.resolve().is_relative_to(output_dir):
        return None

    if path.is_symlink():
        return None

    if not path.is_file():
        return None

    if path.stat().st_size == 0:
        return None

    return path