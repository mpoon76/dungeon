# BOOTSTRAP: Interactive AI Dungeon (MVP)

You are building a small but cleanly architected CLI project in Python
3.12+.

Follow this specification exactly.

Do NOT over-engineer.\
Do NOT add unnecessary abstractions.\
Keep it minimal but future-proof.

------------------------------------------------------------------------

# Project Overview

Build a CLI-based interactive AI dungeon engine that:

-   Maintains explicit world state (authoritative in Python)
-   Uses an LLM via provider interface
-   Generates structured JSON responses (narration + choices)
-   Allows deterministic state mutation
-   Is architected so the LLM provider can be swapped later

No web UI.\
No external frameworks.\
Single repository.

------------------------------------------------------------------------

# Folder Structure

Create the following structure:

    dungeon/
      main.py
      engine.py
      state.py
      prompt.py
      rendering.py
      llm/
        __init__.py
        base.py
        openai_adapter.py

------------------------------------------------------------------------

# Dependencies

-   Python 3.12+
-   Standard library only
-   `openai` official Python client (assume already installed)
-   No other dependencies

------------------------------------------------------------------------

# Core Design Rules

1.  State is authoritative. The model NEVER mutates state.
2.  All randomness must use a single `random.Random` instance.
3.  The engine owns the game loop.
4.  The provider only calls the API.
5.  Prompt construction is separate from provider.
6.  Model output must be valid JSON.
7.  No global variables.

------------------------------------------------------------------------

# Implementation Details

## state.py

### PlayerState dataclass

Fields: - name: str - hp: int - inventory: list\[str\]

### WorldState dataclass

Fields: - location: str - time: str - turn: int - stability: float
(0.0--1.0) - narrator_truthfulness: float (0.0--1.0) - player:
PlayerState - flags: dict\[str, bool\] - canon: list\[dict\] - recap:
list\[str\] - last_scene: str \| None - seed: int

### Methods

Implement: - to_dict() - from_dict() - save_json(path) -
load_json(path) - apply_player_action(action_text: str) -
degrade_stability(rng: random.Random) - append_recap(text: str)

Behavior requirements:

apply_player_action: - If "rest" in action_text (case-insensitive): +1
HP (max 10), +0.05 stability - If "take" or "grab" in action_text: add
generic item only if not already present - Otherwise: set flag
"did\_`<slugified_action>`{=html}" = True

degrade_stability: - subtract rng.uniform(0.02, 0.05) - clamp between 0
and 1

append_recap: - append text - keep only last 6 entries

------------------------------------------------------------------------

## prompt.py

Implement:

def render_messages(state: WorldState, last_action: str \| None) -\>
list\[dict\]:

Return OpenAI-style messages list.

System message must include:

-   Output MUST be valid JSON
-   JSON keys:
    -   narration (string, 2-3 paragraphs max)
    -   choices (array of objects: {id, text})
    -   highlighted_facts (array of short strings)
-   Do NOT mutate state
-   Do NOT claim state changes as facts
-   If stability \< 0.4, narration may become surreal but choices must
    remain actionable
-   Always return 3--5 choices

User message must include:

-   Location
-   Time
-   Turn
-   Stability
-   Player HP
-   Inventory
-   True flags only
-   Last 3 recap entries
-   Last action

Keep formatting deterministic.

------------------------------------------------------------------------

## llm/base.py

Define:

class LLMProvider(ABC): @abstractmethod def generate(self, messages:
list\[dict\], \*, max_tokens: int, temperature: float) -\> str: ...

------------------------------------------------------------------------

## llm/openai_adapter.py

Implement:

class OpenAIProvider(LLMProvider):

Constructor args: - model: str - api_key: optional (fallback to env var)

generate(): - Call OpenAI ChatCompletion API - Pass messages -
temperature - max_tokens - Return raw text string

No parsing here.\
No game logic here.

------------------------------------------------------------------------

## rendering.py

Implement:

-   print_turn_header(state)
-   print_scene(data_dict)
-   print_choices(data_dict)
-   print_state_debug(state)

Stability meter: - 20-character bar - filled proportionally

------------------------------------------------------------------------

## engine.py

Implement:

class GameEngine: def **init**(self, state: WorldState, provider:
LLMProvider, temperature: float):

Fields: - state - provider - rng - temperature - last_action

run() loop:

1.  messages = render_messages(...)
2.  raw = provider.generate(...)
3.  Parse JSON:
    -   Try json.loads
    -   If fails: extract first {...} block and retry
    -   If still fails: retry once by regenerating
    -   If still fails: print error and exit
4.  Print narration
5.  Print choices
6.  Accept input:
    -   If starts with ":" handle command
    -   If matches choice id: use that text
    -   Else treat entire input as custom action
7.  state.apply_player_action(action_text)
8.  state.degrade_stability(rng)
9.  state.append_recap(short summary)
10. state.turn += 1
11. store last_action

Commands: - :help - :state - :save `<file>`{=html} - :load
`<file>`{=html} - :quit

------------------------------------------------------------------------

## main.py

Parse CLI args:

-   --model (default: "gpt-4o-mini")
-   --temperature (default 0.7)
-   --seed (optional)
-   --debug (flag)

If seed not provided: - generate from current time

Create initial state:

-   location = "Ruined Watchtower"
-   time = "Dusk"
-   turn = 1
-   stability = 1.0
-   narrator_truthfulness = 1.0
-   player = PlayerState(name="Adventurer", hp=5, inventory=\[\])
-   flags empty
-   canon empty
-   recap empty
-   last_scene None
-   seed set

Instantiate provider.\
Instantiate engine.\
Run engine.

------------------------------------------------------------------------

# Quality Requirements

-   Type hints everywhere
-   Clean formatting
-   No circular imports
-   No global state
-   No unnecessary abstraction
-   Keep code readable and under control

------------------------------------------------------------------------

# After Generation

After creating all files:

1.  Ensure imports are correct.

2.  Ensure project runs with:

    python -m dungeon.main

3.  Do not add extra features beyond spec.

4.  Do not explain the code unless explicitly asked.

------------------------------------------------------------------------

End of bootstrap instructions.
