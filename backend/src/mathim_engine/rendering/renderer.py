import re

from dataclasses import dataclass
from pathlib import Path

from mathim_engine.rendering.sandbox import SandboxRunner


@dataclass
class RenderResult:
    success: bool
    video_path: Path | None
    duration: float | None
    width: int | None
    height: int | None
    fps: int | None
    file_size: int | None
    report: str
    error: str | None
    elapsed_time: float


class Renderer:
    def __init__(self, runner: SandboxRunner):
        self.runner = runner

    def render(
        self,
        workspace: Path,
        filename: str = "scene.py",
    ) -> RenderResult:

        workspace = workspace.resolve()

        result = self.runner.run(
            workspace=workspace,
            action="render",
            filename=filename,
        )

        report = result.stdout

        match = re.search(
            r"^([\w.-]+\.mp4)\s+"
            r"(\d+(?:\.\d+)?)\s*s,\s*"
            r"(\d+)x(\d+)\s+at\s+(\d+)\s*fps",
            report,
            re.MULTILINE,
        )

        video_path = None
        duration = None
        width = None
        height = None
        fps = None
        file_size = None

        if result.success and match:
            candidate = workspace / match.group(1)

            if (
                candidate.is_file()
                and not candidate.is_symlink()
                and candidate.stat().st_size > 0
            ):
                video_path = candidate
                duration = float(match.group(2))
                width = int(match.group(3))
                height = int(match.group(4))
                fps = int(match.group(5))
                file_size = candidate.stat().st_size

        success = result.success and video_path is not None

        error = None

        if not result.success:
            error = result.stderr or result.stdout or "Render failed"

        elif video_path is None:
            error = "Valid output video not found"

        return RenderResult(
            success=success,
            video_path=video_path,
            duration=duration,
            width=width,
            height=height,
            fps=fps,
            file_size=file_size,
            report=report,
            error=error,
            elapsed_time=result.elapsed_time,
        )