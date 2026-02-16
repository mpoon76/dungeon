from __future__ import annotations

import json
import random
from typing import Any

from dungeon.llm.base import LLMProvider
from dungeon.prompt import render_messages
from dungeon.rendering import print_choices, print_scene, print_state_debug, print_turn_header
from dungeon.state import WorldState


class GameEngine:
    def __init__(
        self,
        state: WorldState,
        provider: LLMProvider,
        temperature: float,
        debug: bool = False,
    ) -> None:
        self.state = state
        self.provider = provider
        self.rng = random.Random(state.seed)
        self.temperature = temperature
        self.last_action: str | None = None
        self.debug = debug

    def run(self) -> None:
        while True:
            print_turn_header(self.state)
            scene = self._generate_scene()
            if scene is None:
                print("Could not parse model output as JSON. Exiting.")
                return

            self.state.last_scene = str(scene.get("narration", ""))
            print_scene(scene)
            print_choices(scene)
            if self.debug:
                print_state_debug(self.state)

            try:
                user_input = input("\n> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting.")
                return

            if not user_input:
                continue

            if user_input.startswith(":"):
                should_exit = self._handle_command(user_input)
                if should_exit:
                    return
                continue

            action_text = self._resolve_action_text(user_input, scene.get("choices", []))
            self.state.apply_player_action(action_text)
            self.state.degrade_stability(self.rng)
            self.state.append_recap(self._short_recap(action_text))
            self.state.turn += 1
            self.last_action = action_text

    def _generate_scene(self) -> dict[str, Any] | None:
        for _ in range(2):
            messages = render_messages(self.state, self.last_action)
            raw = self.provider.generate(
                messages,
                max_tokens=700,
                temperature=self.temperature,
            )
            parsed = self._parse_json_payload(raw)
            if parsed is not None:
                return parsed
        return None

    def _parse_json_payload(self, raw: str) -> dict[str, Any] | None:
        direct = self._try_load_dict(raw)
        if direct is not None:
            return direct

        extracted = self._extract_first_json_object(raw)
        if extracted is None:
            return None
        return self._try_load_dict(extracted)

    @staticmethod
    def _try_load_dict(candidate: str) -> dict[str, Any] | None:
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError:
            return None
        return parsed if isinstance(parsed, dict) else None

    @staticmethod
    def _extract_first_json_object(text: str) -> str | None:
        start = text.find("{")
        if start < 0:
            return None

        depth = 0
        for index in range(start, len(text)):
            char = text[index]
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    return text[start : index + 1]
        return None

    def _resolve_action_text(self, user_input: str, choices: Any) -> str:
        if isinstance(choices, list):
            for choice in choices:
                if not isinstance(choice, dict):
                    continue
                choice_id = str(choice.get("id", "")).strip()
                if choice_id == user_input:
                    text = choice.get("text")
                    if isinstance(text, str) and text.strip():
                        return text.strip()
        return user_input

    def _handle_command(self, user_input: str) -> bool:
        parts = user_input.split(maxsplit=1)
        command = parts[0].lower()
        argument = parts[1].strip() if len(parts) > 1 else ""

        if command == ":help":
            print("Commands: :help, :state, :save <file>, :load <file>, :quit")
            return False

        if command == ":state":
            print_state_debug(self.state)
            return False

        if command == ":save":
            if not argument:
                print("Usage: :save <file>")
                return False
            self.state.save_json(argument)
            print(f"Saved to {argument}")
            return False

        if command == ":load":
            if not argument:
                print("Usage: :load <file>")
                return False
            self.state = WorldState.load_json(argument)
            self.rng = random.Random(self.state.seed)
            print(f"Loaded from {argument}")
            return False

        if command == ":quit":
            return True

        print("Unknown command. Use :help.")
        return False

    def _short_recap(self, action_text: str) -> str:
        trimmed = action_text.strip()
        if len(trimmed) > 80:
            trimmed = trimmed[:77] + "..."
        return f"Turn {self.state.turn}: {trimmed}"
