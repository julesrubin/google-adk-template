# Testing

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/reference/testing.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Run with `just test` (pytest + coverage) or `just pre-commit` (format + lint + typecheck + test). No test reaches a real model.

## What is tested where

| Subject | Style | Notes |
|---|---|---|
| `services/` | Pure unit | No ADK imports |
| `components/nodes/` | Pure unit | Assert on the returned `Event` (`event.actions.route`, `.state_delta`, `.output`) |
| `components/tools/` | Unit | `mock_tool_context` fixture |
| `components/callbacks/` | Unit | Assert log output (`caplog`) and that they return `None` |
| `components/plugins/` | Unit | Fake invocation contexts; assert block messages, error codes, `None` pass-through |
| `components/agents/template_agent/subagents.py` | Instance/type | Mode, schemas, prompts, attached callbacks |
| `components/agents/template_agent/` | Composition | Edges, routing dicts, `App` shape, plugins, feature flags |
| `instructions/` | Guard-rails | Every template folder: description present, `state_keys` appear in the body, dynamic never renders empty |
| `test_application.py` | App factory | ADK's `/health` exists; only `template_agent` is listed |
| `test_workflow_e2e.py` | End-to-end | The real `App`, the scripted fake model, no network |

## Fixtures (`src/test/unit/conftest.py`)

| Fixture | Provides |
|---|---|
| `mock_tool_context` | `MagicMock(spec=ToolContext)` with `state = {}` |
| `readonly_context_factory(state)` | Fake `ReadonlyContext` exposing session state (for dynamic prompts) |

## The scripted fake model (`src/test/unit/fake_llm.py`)

- Registered in ADK's model registry for names matching `fake-.*`; `pyproject.toml` forces `MODEL=fake-model` (even when `.env` sets one: `just` loads `.env`).
- The calling agent is identified from the request's **tools**, never from prompt wording: `calculate` → calculator, `get_current_time` → time, none → classifier.
- Every call reports `TOKENS_PER_CALL` (1000) tokens of `usage_metadata`.
- Records every request in `ScriptedLlm.requests`.

### Magic words

| Word in the user's text | Behaviour |
|---|---|
| `ambiguous` | The calculator first asks `CLARIFYING_QUESTION`, then calculates once answered |
| `divide by zero` | The calculator calls `calculate` with a zero divisor (the tool raises) |
| `bad timezone` | The time agent calls `get_current_time("Mars/Olympus")` (the tool raises) |

## End-to-end scenarios

Routing and typed hand-off · the user's text reaching the specialist · apology for unknown requests · static/dynamic prompt injection and fallbacks · blank and image-only messages (no model call) · tool-error recovery · clarifying question then resume of the same agent · turn and token guardrails.

The e2e tests do not judge model quality: use the dev UI (`just api`) or an eval harness for that.

## Warnings

`pyproject.toml` filters one known third-party deprecation (Starlette's `httpx` test client) so that any new warning, including an `[EXPERIMENTAL]` one from a newly adopted ADK API, stands out.
