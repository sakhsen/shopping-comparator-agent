# AGENTS.md

## Cursor Cloud specific instructions

### Project overview

This is a greenfield Python project for a LangChain ReAct agent that compares product prices across Amazon, Flipkart, and Meesho. The project uses **uv** for dependency management.

### Prerequisites

- Python 3.12+ (system Python 3.12.3 is available at `/usr/bin/python3`)
- `uv` package manager (installed via `pip install uv`, binary at `~/.local/bin/uv`)

### Common commands

| Task | Command |
|---|---|
| Install/sync dependencies | `uv sync` |
| Run the app | `uv run python main.py` |
| Lint (check) | `uv run ruff check .` |
| Lint (fix) | `uv run ruff check --fix .` |
| Format (check) | `uv run ruff format --check .` |
| Format (apply) | `uv run ruff format .` |
| Type check | `uv run mypy .` |
| Run tests | `uv run pytest` |
| Add a dependency | `uv add <package>` |
| Add a dev dependency | `uv add --dev <package>` |

### Notes

- The virtual environment is managed by `uv` and lives at `.venv/` in the project root.
- `uv run` automatically uses the project's virtual environment; no manual activation needed.
- LangChain v1.3+ is used; the legacy `AgentType` enum and `create_react_agent` from `langchain.agents` are removed — use `langgraph` or the current LangChain agent patterns instead.
