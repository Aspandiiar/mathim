import json
from pathlib import Path

from mathim_engine.llm import LLMClient
from mathim_engine.schemas import AnimationPlan


class Planner:
    def __init__(self, llm: LLMClient):
        self.llm = llm

        prompt_path = (
            Path(__file__).resolve().parents[1]
            / "prompts"
            / "planner.md"
        )

        self.system_prompt = prompt_path.read_text(
            encoding="utf-8"
        )

    def plan(
        self,
        prompt: str,
        difficulty: str = "beginner",
        duration: int = 30,
    ) -> AnimationPlan:

        schema = json.dumps(
            AnimationPlan.model_json_schema(),
            indent=2,
        )

        user_prompt = f"""
User request:
{prompt}

Difficulty:
{difficulty}

Target duration in seconds:
{duration}

Required JSON Schema:
{schema}
"""

        response = self.llm.generate(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            json_mode=True,
        )

        return AnimationPlan.model_validate_json(response)