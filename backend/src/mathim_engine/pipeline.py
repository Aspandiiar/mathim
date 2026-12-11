import uuid

from typing import Callable
from pathlib import Path
from dataclasses import dataclass

from mathim_engine.config import settings
from mathim_engine.llm import LLMClient
from mathim_engine.schemas import AnimationPlan

from mathim_engine.agents.planner import Planner
from mathim_engine.agents.coder import Coder
from mathim_engine.agents.fixer import Fixer

from mathim_engine.rendering.validator import validate_code
from mathim_engine.rendering.sandbox import SandboxRunner
from mathim_engine.rendering.inspector import Inspector
from mathim_engine.rendering.renderer import Renderer

StatusCallback = Callable[[str, int], None]

@dataclass
class PipelineResult:
    job_id: str
    success: bool
    workspace: Path
    plan: AnimationPlan | None
    code: str | None
    video_path: Path | None
    attempts: int
    error: str | None

class Pipeline:
    def __init__(self):
        self.llm = LLMClient()

        self.planner = Planner(self.llm)
        self.coder = Coder(self.llm)
        self.fixer = Fixer(self.llm)

        self.runner = SandboxRunner(
            timeout=settings.render_timeout,
        )

        self.inspector = Inspector(self.runner)
        self.renderer = Renderer(self.runner)

        self.max_retries = settings.max_retries
        self.output_dir = settings.output_dir

    def create_workspace(self, job_id: str) -> Path:
        workspace = self.output_dir / job_id
        workspace.mkdir(parents=True, exist_ok=False)

        return workspace

    def run(
        self,
        prompt: str,
        difficulty: str = "beginner",
        duration: int = 30,
        on_status: StatusCallback | None = None,
        job_id: str | None = None,
    ) -> PipelineResult:

        job_id = (
            str(uuid.UUID(job_id))
            if job_id is not None
            else str(uuid.uuid4())
        )
        workspace = self.create_workspace(job_id)

        plan = None
        code = None
        attempt = 0

        def emit(status: str):
                
            if on_status is not None:
                on_status(status, attempt)

        try:
            # 1. Planning
            emit("planning")

            plan = self.planner.plan(
                prompt=prompt,
                difficulty=difficulty,
                duration=duration,
            )

            (workspace / "plan.json").write_text(
                plan.model_dump_json(indent=4),
                encoding="utf-8",
            )

            # 2. Code generation
            emit("coding")

            code = self.coder.generate(plan)

            # 3. Validation and repair loop
            for attempt in range(self.max_retries + 1):

                error = None

                try:
                    validate_code(code)

                except ValueError as exc:
                    error = str(exc)

                if error is None:

                    # Each attempt gets a fresh directory
                    attempt_dir = workspace / f"attempt-{attempt}"
                    attempt_dir.mkdir(exist_ok=False)

                    scene_path = attempt_dir / "generated_scene.py"

                    scene_path.write_text(
                        code,
                        encoding="utf-8",
                    )

                    # 4. Inspection
                    emit("rendering")

                    inspection = self.inspector.inspect(
                        workspace=attempt_dir,
                        filename=scene_path.name,
                    )

                    if not inspection.success:
                        error = (
                            inspection.error
                            or "Inspection failed"
                        )

                    elif inspection.layout_ok is not True:
                        error = (
                            "Layout check failed or unavailable:\n"
                            + inspection.report
                        )

                    else:
                        # 5. Rendering
                        render = self.renderer.render(
                            workspace=attempt_dir,
                            filename=scene_path.name,
                        )

                        if render.success:
                            emit("done")

                            return PipelineResult(
                                job_id=job_id,
                                success=True,
                                workspace=workspace,
                                plan=plan,
                                code=code,
                                video_path=render.video_path,
                                attempts=attempt + 1,
                                error=None,
                            )

                        error = render.error or "Rendering failed"

                # 6. Retry limit
                if attempt == self.max_retries:
                    raise RuntimeError(
                        error or "Retry limit reached"
                    )

                # 7. Repair
                emit("fixing")

                code = self.fixer.fix(
                    plan=plan,
                    code=code,
                    error=error or "Unknown error",
                    attempt=attempt + 1,
                )

        except Exception as exc:
            emit("failed")

            return PipelineResult(
                job_id=job_id,
                success=False,
                workspace=workspace,
                plan=plan,
                code=code,
                video_path=None,
                attempts=attempt + 1 if code is not None else 0,
                error=str(exc),
            )
