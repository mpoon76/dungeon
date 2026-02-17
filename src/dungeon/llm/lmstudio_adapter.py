from __future__ import annotations

from dungeon.llm.openai_adapter import OpenAIProvider


class LMStudioProvider(OpenAIProvider):
    def __init__(
        self,
        model: str,
        base_url: str = "http://127.0.0.1:1234/v1",
        api_key: str | None = None,
    ) -> None:
        super().__init__(
            model=model,
            api_key=api_key or "lm-studio",
            base_url=base_url,
        )
