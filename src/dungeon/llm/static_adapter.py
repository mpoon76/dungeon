from __future__ import annotations

import json

from dungeon.llm.base import LLMProvider


class StaticProvider(LLMProvider):
    def generate(
        self,
        messages: list[dict[str, str]],
        *,
        max_tokens: int,
        temperature: float,
    ) -> str:
        _ = (messages, max_tokens, temperature)
        payload = {
            "narration": (
                "Cold wind moves through the broken stones of the watchtower. "
                "A narrow stair descends into darkness while loose shutters knock against cracked walls.\n\n"
                "You notice old chalk marks along the inner archway and fresh tracks in the dust. "
                "Something has passed through here recently."
            ),
            "choices": [
                {"id": "1", "text": "Light a torch and descend the stairs"},
                {"id": "2", "text": "Examine the chalk marks near the archway"},
                {"id": "3", "text": "Call out and listen for a response"},
            ],
            "highlighted_facts": [
                "The watchtower is partially collapsed.",
                "Fresh tracks are visible in the dust.",
            ],
        }
        return json.dumps(payload)
