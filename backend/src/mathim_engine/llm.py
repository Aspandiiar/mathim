from openai import APIError, OpenAI

from mathim_engine.config import settings


class LLMClient:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.llm_api_key.get_secret_value(),
            base_url=settings.llm_base_url,
            timeout=60.0,
        )

        self.model = settings.llm_model

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool = False,
    ) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt,
                    },
                    {
                        "role": "user",
                        "content": user_prompt,
                    },
                ],
                response_format={
                    "type": "json_object" if json_mode else "text"
                },
            )

        except APIError as exc:
            # Provider error bodies can echo credentials or request contents.
            status = getattr(exc, "status_code", None)
            raise RuntimeError(f"AI provider request failed ({status or 'connection error'})") from None

        content = response.choices[0].message.content

        if not content:
            raise RuntimeError("LLM returned an empty response")

        return content