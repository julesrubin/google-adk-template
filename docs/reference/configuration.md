# Configuration

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/reference/configuration.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Settings are Pydantic `BaseSettings` (`src/app/config/settings.py`), validated at import. Priority: environment > `.env` > defaults. The `.env` file is only loaded when `DOCKER_ENV` is not set (the Docker image sets it). `.env.example` lists every variable.

## Required

| Variable | Notes |
|---|---|
| `GOOGLE_GENAI_USE_VERTEXAI` | `true`. Deprecated in ADK 2.3 and later; on ADK 1.19 this is the variable to use |
| `GOOGLE_CLOUD_PROJECT` | GCP project with Vertex AI enabled |
| `GOOGLE_CLOUD_LOCATION` | A Vertex AI location, for example `us-central1` or `europe-west1`. The default model also works with `global` |

## Application

| Variable | Default | Notes |
|---|---|---|
| `MODEL` | `gemini-2.5-flash` | Model used by the agent |
| `AGENT_NAME` | `template_agent` | The agent's own name. It is **not** the application name: ADK names the application after the agent folder (`root`) |
| `APP_NAME`, `APP_DESCRIPTION` | see settings | API documentation metadata, returned by `/health` |
| `APP_VERSION` | `0.1.0` | A plain default, returned by `/health` |
| `PROJECT_NAME` | `adk-agent-template` | Identifier used in paths and naming |
| `HOST`, `PORT` | `0.0.0.0`, `8000` | |
| `DEBUG` | `false` | |
| `LOG_LEVEL` | `INFO` | The shipped tool callback logs tool arguments at INFO |
| `USER_ID` | `api_user` | Default user id for session management |

## Endpoints

`/health` (custom, `application.py`, returns `status`, `app` and `version`), `/docs`, and the ADK dev UI with ADK's own routes (`/list-apps`, `/run`, `/apps/{app}/users/{user}/sessions`...). ADK 1.19 has no `/health`; later 1.x releases do, and would shadow the custom one ([About the architecture](../explanation/architecture.md#settings-errors-health)).

## Sessions

No session service is configured, so ADK 1.19 keeps sessions **in memory**: they are lost when the server restarts. `get_fast_api_app` accepts `session_service_uri`, `artifact_service_uri` and `memory_service_uri` for persistent storage; this template does not set them.

## Telemetry and tracing

The Docker start script runs the server under `ddtrace-run` when it is installed (`ddtrace==3.18.0` is a dependency).
