from pathlib import Path

from mathim_engine.llm import LLMClient
from mathim_engine.schemas import AnimationPlan
from mathim_engine.rendering.sanitizer import sanitize_code

class Coder:
    def __init__(self, llm: LLMClient):
        self.llm = llm

        prompt_path = (
            Path(__file__).resolve().parents[1]
            / "prompts"
            / "coder.md"
        )

        self.system_prompt = prompt_path.read_text(
            encoding="utf-8"
        )

    def generate(self, plan: AnimationPlan) -> str:

        user_prompt = f"""
Generate ManimGX Python code for the following
animation plan:

{plan.model_dump_json(indent=2)}
"""

        response = self.llm.generate(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
        )

        return sanitize_code(response)