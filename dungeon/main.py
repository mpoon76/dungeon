from __future__ import annotations

import argparse
import time

from dungeon.engine import GameEngine
from dungeon.llm.openai_adapter import OpenAIProvider
from dungeon.state import PlayerState, WorldState


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Interactive AI Dungeon (MVP)")
    parser.add_argument("--model", default="gpt-4o-mini")
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--debug", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    seed = args.seed if args.seed is not None else int(time.time())

    initial_state = WorldState(
        location="Ruined Watchtower",
        time="Dusk",
        turn=1,
        stability=1.0,
        narrator_truthfulness=1.0,
        player=PlayerState(name="Adventurer", hp=5, inventory=[]),
        flags={},
        canon=[],
        recap=[],
        last_scene=None,
        seed=seed,
    )

    provider = OpenAIProvider(model=args.model)
    engine = GameEngine(
        state=initial_state,
        provider=provider,
        temperature=args.temperature,
        debug=args.debug,
    )
    engine.run()


if __name__ == "__main__":
    main()
