from __future__ import annotations

from typing import Any

from dungeon.state import WorldState


def _stability_meter(stability: float) -> str:
    width = 20
    clamped = max(0.0, min(1.0, stability))
    filled = int(round(clamped * width))
    return "[" + ("#" * filled) + ("-" * (width - filled)) + f"] {clamped:.2f}"


def print_turn_header(state: WorldState) -> None:
    print()
    print(f"=== Turn {state.turn} ===")
    print(f"Location: {state.location} | Time: {state.time}")
    print(f"Stability: {_stability_meter(state.stability)}")


def print_scene(data_dict: dict[str, Any]) -> None:
    narration = str(data_dict.get("narration", "")).strip()
    print()
    print(narration if narration else "(No narration)")

    highlighted_facts = data_dict.get("highlighted_facts", [])
    if isinstance(highlighted_facts, list) and highlighted_facts:
        print()
        print("Highlighted facts:")
        for fact in highlighted_facts:
            print(f"- {fact}")


def print_choices(data_dict: dict[str, Any]) -> None:
    choices = data_dict.get("choices", [])
    print()
    print("Choices:")
    if not isinstance(choices, list) or not choices:
        print("  (no choices)")
        return

    for choice in choices:
        if isinstance(choice, dict):
            choice_id = choice.get("id", "?")
            text = choice.get("text", "")
            print(f"  [{choice_id}] {text}")


def print_state_debug(state: WorldState) -> None:
    true_flags = [key for key, value in sorted(state.flags.items()) if value]
    inventory_text = ", ".join(state.player.inventory) if state.player.inventory else "(empty)"
    flags_text = ", ".join(true_flags) if true_flags else "(none)"

    print()
    print("State Debug:")
    print(f"  Seed: {state.seed}")
    print(f"  Turn: {state.turn}")
    print(f"  HP: {state.player.hp}")
    print(f"  Inventory: {inventory_text}")
    print(f"  Stability: {state.stability:.3f}")
    print(f"  True flags: {flags_text}")
