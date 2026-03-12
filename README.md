# AsyncEffects [Demo]

Can a LSP (Language Server Plugin) tell you if an async call is
* Networking
* File Usage
* Compatability and nothing else

I don't know! Right now this can show you that adding in LSPs for 
Python is pretty achieveable, and that you can go from AST -> IDE output with fairly minimal code, 
but the next stage is still to be shown. 

The hope is that we can build up effects from known async libraries, and track it 
all the way up to the callsite. 

This repo is like a level 5 on the AI Assist Scoreboard - it's an ideaboard for now and 
Claude did the lion's share of work.

## Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/)
- Rust (for building the Zed extension)

## Install the LSP server

```bash
cd AsyncEffects
uv sync --extra dev
```

This installs the `async-effects` binary into `.venv/Scripts/` (Windows) or `.venv/bin/` (Unix).

## Run tests

```bash
uv run pytest tests/ -v
```

## Zed setup

1. Install the dev extension in Zed:
   - Open command palette (`Ctrl+Shift+P`)
   - Run **zed: install dev extension**
   - Select the `editors/zed` directory

2. Add to your Zed `settings.json`:

```json
{
  "languages": {
    "Python": {
      "language_servers": ["basedpyright", "ruff", "async-effects", "..."]
    }
  },
  "lsp": {
    "async-effects": {
      "binary": {
        "path": "/absolute/path/to/AsyncEffects/.venv/Scripts/async-effects.exe"
      }
    }
  }
}
```

Adjust the binary path for your platform (`.venv/bin/async-effects` on Unix).

3. Open a Python file with async code and hover over `await`, `async def`, `async for`, or `async with`.

## Manual testing

The `samples/sample_async.py` file has example async code to hover over.

To run the server standalone over TCP (useful for debugging):

```bash
uv run async-effects --tcp --port 2087
```
