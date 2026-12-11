from pathlib import Path

from mathim_engine.llm import LLMClient
from mathim_engine.schemas import AnimationPlan
from mathim_engine.rendering.sanitizer import sanitize_code


class Fixer:
    def __init__(self, llm: LLMClient):
        self.llm = llm

        prompt_path = (
            Path(__file__).resolve().parents[1]
            / "prompts"
            / "fixer.md"
        )

        self.system_prompt = prompt_path.read_text(
            encoding="utf-8"
        )

    def fix(
        self,
        plan: AnimationPlan,
        code: str,
        error: str,
        attempt: int = 1,
    ) -> str:

        user_prompt = f"""
Repair attempt:
{attempt}

Original animation plan:
{plan.model_dump_json(indent=2)}

Current Python source code:
{code}

Error report:
{error[:12000]}

Return the complete corrected Python source code.
"""

        response = self.llm.generate(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
        )

        return sanitize_code(response)