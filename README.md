# Dungeon CLI (MVP)

A small command-line interactive dungeon game driven by an LLM.

The game keeps **authoritative world state in Python** and asks a provider for structured scene JSON each turn (narration + choices).

## What this project is

- Text adventure played in your terminal.
- Deterministic state updates happen in code (not in the model).
- Swappable provider layer:
  - `static` for offline/local testing
  - `lmstudio` for local OpenAI-compatible backends
  - `openai` for OpenAI API

## Project layout

- `src/dungeon/` - main package and game engine
- `src/dungeon/llm/` - provider interface and adapters
- `run.ps1` - convenience launcher for Windows PowerShell

## Requirements

- Python 3.12+
- `openai` package only if using `--provider openai` or `--provider lmstudio`

Install dependency (if needed):

```powershell
pip install openai
```

## Run the game

Preferred on Windows PowerShell:

```powershell
.\run.ps1 --provider static
```

This uses a built-in static scene generator so you can play without any backend.

Alternative (manual):

```powershell
$env:PYTHONPATH='src'
python -m dungeon.main --provider static
```

## Provider modes

### 1. Static mode (no backend required)

```powershell
.\run.ps1 --provider static
```

Good for testing loop, commands, state mutation, and save/load.

### 2. LM Studio mode (OpenAI-compatible local backend)

Start LM Studio local server, then run:

```powershell
.\run.ps1 --provider lmstudio --model <your-local-model>
```

Optional custom base URL:

```powershell
.\run.ps1 --provider lmstudio --model <your-local-model> --base-url http://127.0.0.1:1234/v1
```

### 3. OpenAI mode

Set your API key and run:

```powershell
$env:OPENAI_API_KEY='your_key_here'
.\run.ps1 --provider openai --model gpt-4o-mini
```

Or pass key directly:

```powershell
.\run.ps1 --provider openai --api-key your_key_here --model gpt-4o-mini
```

## How to play

Each turn you get narration and numbered choices like `[1]`, `[2]`, `[3]`.

You can:

- enter a choice id (for example `1`)
- type a free-form action (for example `search the floor for tracks`)

## In-game commands

- `:help` - show command list
- `:state` - print debug state
- `:save <file>` - save world state JSON
- `:load <file>` - load world state JSON
- `:quit` - exit game

Example:

```text
:save save1.json
:load save1.json
```

## CLI options

- `--provider` : `static | openai | lmstudio` (default: `static`)
- `--model` : model name (default: `gpt-4o-mini`)
- `--temperature` : sampling temperature (default: `0.7`)
- `--seed` : RNG seed for reproducibility
- `--api-key` : provider API key override
- `--base-url` : custom OpenAI-compatible URL
- `--debug` : print internal state each turn

## Notes

- State is updated only by Python logic (`apply_player_action`, stability degradation, recap updates).
- Provider output must be valid JSON; engine retries parse/generation once if needed.
- `static` provider output is intentionally simple and easy to replace later.
