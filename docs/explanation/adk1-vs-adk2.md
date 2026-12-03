# ADK 1 vs ADK 2

This repository keeps two versions of the template side by side, the way [`google/adk-python`](https://github.com/google/adk-python) keeps ADK 1.x and 2.x. This page is **identical on both branches**: it is the entry point for understanding what is shared, what differs, and why.

## The two branches

| | `main` | `v1` |
|---|---|---|
| ADK | **2.x** (`google-adk>=2.14,<3`) | **1.x**, frozen on `google-adk>=1.19.0` (locked at 1.19.0) |
| Role | Default branch; all new work | Maintenance: ADK 1.x fixes only, never merged into `main` |
| Start here | [README](https://github.com/julesrubin/google-adk-template/blob/main/README.md), [docs](https://github.com/julesrubin/google-adk-template/blob/main/docs/README.md) | [README](https://github.com/julesrubin/google-adk-template/blob/v1/README.md), [docs](https://github.com/julesrubin/google-adk-template/blob/v1/docs/README.md) |
| Tag | `v2.0.0` | `v1.0.0` |

New projects should start from `main`. To start from ADK 1, use the `v1` branch ("Use this template" with *Include all branches*, or `git checkout v1`).

## What is the same

Both branches share the architecture, so a page about one of these reads the same on both:

- the hexagonal layering: business logic in `services/` (pure Python, no ADK imports), thin ADK adapters in `components/tools/`;
- Pydantic settings driven by environment variables, and the `AppError` hierarchy with HTTP status mapping;
- Jinja2 templates with frontmatter for prompts, loaded by `InstructionsManager`;
- the `just` workflow, `uv`, Ruff, the Docker image and `start_server.sh`, and the CI workflows;
- the documentation layout ([Diátaxis](https://diataxis.fr/): tutorials, how-to, reference, explanation).

ADK itself behaves the same on both versions in these respects (checked against ADK 1.19 and 2.14):

- **Agent discovery.** `get_fast_api_app` loads `components/agents/<folder>/agent.py` and uses a module-level `app` (an `App`) if there is one, otherwise `root_agent`. There is no rule tying the variable name to the folder name.
- **Placeholders in string instructions.** ADK substitutes identifier-like `{name}` placeholders from session state in every string `instruction=`, and raises `KeyError` when the key is missing.
- **Tool errors.** An exception raised by a tool propagates and aborts the run unless something handles it (on ADK 1.19 the `/run` endpoint answers HTTP 500).

## What differs

| Topic | ADK 1 (`v1`, 1.19) | ADK 2 (`main`, 2.14) |
|---|---|---|
| Root agent | One `LlmAgent` with two tools (`calculate`, `get_current_time`) | A graph `Workflow`: `capture_request` → classifier → dispatcher → specialists → formatter |
| Agent folder and export | `components/agents/root/`, exports `root_agent` | `components/agents/template_agent/`, exports `app` and `root_agent`; the folder name equals the `App` name and `AGENT_NAME` |
| Prompts | One template (`agent_instruction.j2`) rendered once into `instruction=` | Two parts per agent: `static.j2` → `static_instruction` (cacheable), optional `dynamic.j2` → per-request provider reading session state |
| Session state | Nothing seeded | `initial_state.json` seeds dev-UI sessions |
| Callbacks | Generic logging callbacks on the single agent (agent start/end, before/after tool) | Agent-specific callbacks, each attached to one agent |
| Plugins | None shipped (`components/plugins/` is empty) | Tool-error recovery, turn limit, token limit |
| Tool errors | Abort the run (HTTP 500) | Returned to the model as `{"error": ...}` so it can explain or retry |
| Tool signature | `operation: Operation`: the model sees the allowed values (an `enum` in the tool schema); ADK passes the string and the tool converts it with `Operation(operation)` | `operation: str`: the allowed values are listed in the prompt (rendered from the enum) instead of in the schema; the tool converts the string. ADK 2.14 would convert an `Enum`-annotated parameter itself |
| Sessions | Kept in memory (ADK 1.19's default): lost when the server restarts | A local SQLite file under `components/agents/<agent>/.adk/` (git-ignored); ephemeral in containers |
| Time tool | Returns UTC time labelled with the requested zone (a documented simplification) | Converts to the requested IANA zone and rejects unknown zones |
| `/health` | Custom endpoint (ADK 1.19 has none) | ADK's own endpoint; do not define one |
| Environment variable | `GOOGLE_GENAI_USE_VERTEXAI` | `GOOGLE_GENAI_USE_ENTERPRISE` (the old name is deprecated since ADK 2.3) |
| Default model | `gemini-2.5-flash` | `gemini-3.5-flash` (needs `GOOGLE_CLOUD_LOCATION=global`) |
| Optional app features | None | Context caching, event compaction, resumability (off by default) |
| Tests | 159 tests, 83% coverage, no network | 157 tests, 93% coverage, no network, including end-to-end runs against a scripted model |

## Why they differ

- **A graph instead of one agent.** With one agent and two tools the model decides which tool to call, inside a prompt. In ADK 2 the routing is code: a function node reads a typed classification, so it can be tested and does not drift with model behaviour. The cost is a rigid flow. See [About workflow patterns](https://github.com/julesrubin/google-adk-template/blob/main/docs/explanation/choosing-workflow-patterns.md) (ADK 2 only).
- **Two-part prompts.** A single string that mixes stable text and per-request values cannot be cached by Gemini, and any identifier-like brace in it is a substitution risk (see above). Splitting it keeps the stable part cacheable and puts the volatile part in a separate message. ADK 1 has the same constraint; the v1 template avoids it by having a prompt with no braces. See [About prompts](https://github.com/julesrubin/google-adk-template/blob/main/docs/explanation/prompts.md) for ADK 2 and [About prompts](https://github.com/julesrubin/google-adk-template/blob/v1/docs/explanation/prompts.md) for ADK 1.
- **Plugins for whole-app behaviour.** Tool-error recovery and the conversation limits apply to every run, so they are plugins registered once on the `App`; agent-specific logging stays in callbacks. See [About plugins and callbacks](https://github.com/julesrubin/google-adk-template/blob/main/docs/explanation/plugins-vs-callbacks.md) (ADK 2 only).
- **`/health` and the time tool are version differences, not design choices.** ADK 1.19 has no `/health`, so the template defines one; later 1.x releases (1.30 and 1.39 do) and ADK 2.x register their own (`/health` and `/version`). If `v1` is ever bumped past 1.19, remove the custom route: a route registered after ADK's is silently shadowed. The v1 time tool is a documented simplification; fixing it is a code change, and `v1` is frozen.

## Moving a project from ADK 1 to ADK 2

The porting checklist (which `v1` idiom becomes which `main` idiom, and what does not port) is in the [changelog on `main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/CHANGELOG.md#porting-from-the-adk-1-template).

## Keeping the two in step

- New work goes on `main`.
- A fix that also applies to ADK 1.x is backported to `v1` with a cherry-pick PR that targets `v1`.
- `v1` is never merged into `main`.
- A page that is the same on both branches is changed on both; a page that exists in both branches has a link to its counterpart on its first line.
