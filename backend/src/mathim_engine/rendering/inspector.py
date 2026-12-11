import re

from dataclasses import dataclass
from pathlib import Path

from mathim_engine.rendering.sandbox import SandboxRunner


@dataclass
class InspectionResult:
    success: bool
    duration: float | None
    plays: int | None
    layout_ok: bool | None
    storyboard: Path | None
    report: str
    error: str | None
    elapsed_time: float


class Inspector:
    def __init__(self, runner: SandboxRunner):
        self.runner = runner

    def inspect(
        self,
        workspace: Path,
        filename: str = "scene.py",
    ) -> InspectionResult:

        result = self.runner.run(
            workspace=workspace,
            action="inspect",
            filename=filename,
        )

        report = result.stdout

        duration_match = re.search(
            r"(\d+(?:\.\d+)?)\s*s,\s*(\d+)\s+plays?",
            report,
        )

        duration = (
            float(duration_match.group(1))
            if duration_match else None
        )

        plays = (
            int(duration_match.group(2))
            if duration_match else None
        )

        layout_match = re.search(
            r"^layout:\s*(.+)$",
            report,
            re.MULTILINE,
        )

        layout_ok = None

        if layout_match:
            layout_ok = (
                "no problems" in layout_match.group(1).lower()
            )

        storyboard_match = re.search(
            r"^storyboard:\s*(.+)$",
            report,
            re.MULTILINE,
        )

        storyboard = None

        if storyboard_match:
            name = storyboard_match.group(1).strip()

            if Path(name).name == name:
                path = workspace / name

                if path.is_file() and not path.is_symlink():
                    storyboard = path

        return InspectionResult(
            success=result.success,
            duration=duration,
            plays=plays,
            layout_ok=layout_ok,
            storyboard=storyboard,
            report=report,
            error=(
                None if result.success
                else result.stderr or result.stdout
            ),
            elapsed_time=result.elapsed_time,
        )