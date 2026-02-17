from __future__ import annotations

import os

from openai import OpenAI

from dungeon.llm.base import LLMProvider


class OpenAIProvider(LLMProvider):
    def __init__(
        self,
        model: str,
        api_key: str | None = None,
        base_url: str | None = None,
    ) -> None:
        self.model = model
        resolved_api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=resolved_api_key, base_url=base_url)

    def generate(
        self,
        messages: list[dict[str, str]],
        *,
        max_tokens: int,
        temperature: float,
    ) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        content = response.choices[0].message.content
        return content if isinstance(content, str) else ""
