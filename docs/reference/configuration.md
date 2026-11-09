# Configuration

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/reference/configuration.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Settings are Pydantic `BaseSettings` (`src/app/config/settings.py`), validated at import. Priority: environment > `.env` > defaults. The Docker image sets `DOCKER_ENV=1` and skips `.env`. `.env.example` lists every variable.

## Required

| Variable | Notes |
|---|---|
| `GOOGLE_GENAI_USE_ENTERPRISE` | `true`. Replaces the deprecated `GOOGLE_GENAI_USE_VERTEXAI` |
| `GOOGLE_CLOUD_PROJECT` | GCP project with Vertex AI enabled |
| `GOOGLE_CLOUD_LOCATION` | `global` for `gemini-3.5-flash`: regional endpoints (`europe-west1`, `europe-west4`, `us-central1`) return 404 |

## Application

| Variable | Default | Notes |
|---|---|---|
| `MODEL` | `gemini-3.5-flash` | Model used by every LLM agent. Tests force `fake-model` |
| `AGENT_NAME` | `template_agent` | Must equal the agent folder name (it is also the `App` name) |
| `APP_NAME`, `APP_DESCRIPTION` | see settings | API documentation metadata |
| `APP_VERSION` | package version | Read from the installed package metadata |
| `HOST`, `PORT` | `0.0.0.0`, `8000` | |
| `DEBUG` | `false` | |
| `LOG_LEVEL` | `INFO` | Tool argument values and calculator operands are logged at `DEBUG` only |
| `USER_ID` | `api_user` | |

## Conversation guardrails

`0` disables a guardrail. See [Plugins and callbacks](plugins-and-callbacks.md).

| Variable | Default | Effect |
|---|---|---|
| `MAX_CONVERSATION_TURNS` | `50` | Max user messages per session before the run is stopped |
| `MAX_CONVERSATION_TOKENS` | `200000` | Max tokens (prompt + completion) per session before the run is stopped |

## App-level features

All off by default; applied in `agent.py::build_app()`.

| Variable | Default | Effect |
|---|---|---|
| `RESUMABLE` | `false` | Pause/resume invocations |
| `CONTEXT_CACHE_ENABLED` | `false` | Gemini context caching for every LLM agent |
| `CONTEXT_CACHE_INTERVALS` | `10` | |
| `CONTEXT_CACHE_TTL_SECONDS` | `1800` | |
| `CONTEXT_CACHE_MIN_TOKENS` | `2048` | A cache only helps with a large stable prefix |
| `COMPACTION_ENABLED` | `false` | Summarise older session events (sliding window) |
| `COMPACTION_INTERVAL` | `5` | |
| `COMPACTION_OVERLAP_SIZE` | `1` | |

## Telemetry

| Variable | Notes |
|---|---|
| `ADK_TELEMETRY_SCHEMA_VERSION_OPT_IN` | ADK 2.13 defaults to OpenTelemetry GenAI semconv v2 (no `call_llm` span). Set `otel_semconv_1_36` to keep the v1 schema |

## Endpoints

`/health`, `/version`, `/list-apps`, `/docs` and the Web UI are provided by ADK's `get_fast_api_app`. Sessions are stored in a local SQLite file under `components/agents/<agent>/.adk/` (git-ignored; ephemeral in containers).
