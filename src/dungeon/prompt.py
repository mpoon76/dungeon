from __future__ import annotations

from dungeon.state import WorldState


def render_messages(state: WorldState, last_action: str | None) -> list[dict[str, str]]:
    true_flags = [key for key, value in sorted(state.flags.items()) if value]
    recent_recap = state.recap[-3:]

    inventory_text = ", ".join(state.player.inventory) if state.player.inventory else "(empty)"
    flags_text = ", ".join(true_flags) if true_flags else "(none)"
    recap_text = "\n".join(f"- {entry}" for entry in recent_recap) if recent_recap else "- (none)"
    action_text = last_action if last_action is not None else "(none)"

    system_content = "\n".join(
        [
            "You are narrating a turn in a text adventure.",
            "Output MUST be valid JSON.",
            "JSON keys:",
            '- "narration" (string, 2-3 paragraphs max)',
            '- "choices" (array of objects: {"id","text"})',
            '- "highlighted_facts" (array of short strings)',
            "Do NOT mutate state.",
            "Do NOT claim state changes as facts.",
            "If stability < 0.4, narration may become surreal but choices must remain actionable.",
            "Always return 3-5 choices.",
        ]
    )

    user_content = "\n".join(
        [
            f"Location: {state.location}",
            f"Time: {state.time}",
            f"Turn: {state.turn}",
            f"Stability: {state.stability:.3f}",
            f"Player HP: {state.player.hp}",
            f"Inventory: {inventory_text}",
            f"True flags: {flags_text}",
            "Recent recap (last 3):",
            recap_text,
            f"Last action: {action_text}",
        ]
    )

    return [
        {"role": "system", "content": system_content},
        {"role": "user", "content": user_content},
    ]
