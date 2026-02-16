from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class PlayerState:
    name: str
    hp: int
    inventory: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "hp": self.hp,
            "inventory": list(self.inventory),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PlayerState":
        return cls(
            name=str(data.get("name", "Adventurer")),
            hp=int(data.get("hp", 5)),
            inventory=list(data.get("inventory", [])),
        )


@dataclass
class WorldState:
    location: str
    time: str
    turn: int
    stability: float
    narrator_truthfulness: float
    player: PlayerState
    flags: dict[str, bool]
    canon: list[dict[str, Any]]
    recap: list[str]
    last_scene: str | None
    seed: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "location": self.location,
            "time": self.time,
            "turn": self.turn,
            "stability": self.stability,
            "narrator_truthfulness": self.narrator_truthfulness,
            "player": self.player.to_dict(),
            "flags": dict(self.flags),
            "canon": list(self.canon),
            "recap": list(self.recap),
            "last_scene": self.last_scene,
            "seed": self.seed,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "WorldState":
        return cls(
            location=str(data.get("location", "Unknown")),
            time=str(data.get("time", "Unknown")),
            turn=int(data.get("turn", 1)),
            stability=float(data.get("stability", 1.0)),
            narrator_truthfulness=float(data.get("narrator_truthfulness", 1.0)),
            player=PlayerState.from_dict(dict(data.get("player", {}))),
            flags={k: bool(v) for k, v in dict(data.get("flags", {})).items()},
            canon=list(data.get("canon", [])),
            recap=[str(item) for item in list(data.get("recap", []))],
            last_scene=data.get("last_scene"),
            seed=int(data.get("seed", 0)),
        )

    def save_json(self, path: str | Path) -> None:
        file_path = Path(path)
        file_path.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")

    @classmethod
    def load_json(cls, path: str | Path) -> "WorldState":
        file_path = Path(path)
        data = json.loads(file_path.read_text(encoding="utf-8"))
        return cls.from_dict(dict(data))

    def apply_player_action(self, action_text: str) -> None:
        lowered = action_text.lower()
        if "rest" in lowered:
            self.player.hp = min(10, self.player.hp + 1)
            self.stability = min(1.0, self.stability + 0.05)
            return

        if "take" in lowered or "grab" in lowered:
            if "generic item" not in self.player.inventory:
                self.player.inventory.append("generic item")
            return

        slug = self._slugify_action(action_text)
        self.flags[f"did_{slug}"] = True

    def degrade_stability(self, rng: random.Random) -> None:
        self.stability -= rng.uniform(0.02, 0.05)
        self.stability = max(0.0, min(1.0, self.stability))

    def append_recap(self, text: str) -> None:
        self.recap.append(text)
        self.recap = self.recap[-6:]

    @staticmethod
    def _slugify_action(action_text: str) -> str:
        slug = re.sub(r"[^a-z0-9]+", "_", action_text.lower()).strip("_")
        return slug or "action"
