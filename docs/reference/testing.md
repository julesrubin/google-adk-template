# Testing

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/reference/testing.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Run with `just test` (pytest + coverage) or `just pre-commit` (format + lint + typecheck + test). The suite is **159 tests at 83% coverage**, and no test calls a model.

## What is tested where

| Subject | Style | Notes |
|---|---|---|
| `services/` | Pure unit | No ADK imports |
| `components/tools/` | Unit | `mock_tool_context` fixture |
| `components/callbacks/` | Unit | Call the function with a mocked context; assert the log line and that it returns `None` |
| `components/agents/root/` | Wiring | The agent's name, model, tools and callbacks |
| `instructions/` | Unit | Rendering with and without variables, missing templates, `get_template_info` |
| `config/`, `utils/` | Unit | Settings defaults, error codes, HTTP mapping, `to_dict` |

Some modules sit at the top of `unit/` (`test_config.py`, `test_error.py`) next to the folders that mirror `src/app`.

## Fixtures and environment

| Item | Provides |
|---|---|
| `mock_tool_context` (`src/test/unit/conftest.py`) | `MagicMock(spec=ToolContext)` with `state = {}` |
| `[tool.pytest.ini_options] env` (`pyproject.toml`) | Defaults for `GOOGLE_GENAI_USE_VERTEXAI`, `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`, `LOG_LEVEL`, `DEBUG`, set only when not already in the environment |

## What the tests do not cover

The agent is never run, so the tests do not exercise a real conversation: routing between tools, what the model does with a tool result, or what a failing tool does to a request (it ends in HTTP 500). Use the dev UI (`just api`) or an evaluation harness for that.

## CI

The GitHub workflows run on `main` and `v1`: `ruff format --check .`, `ruff check .`, `ty check src`, `pytest --cov=app`, and `docker buildx build --check .`.
