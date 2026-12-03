# Changelog

> History of the ADK 2 template (`main`). For how the two versions relate see [ADK 1 vs ADK 2](explanation/adk1-vs-adk2.md).

What changed in this template, which ADK behaviours matter when upgrading, and how to port from the ADK 1 template. For *how things work now* see the other docs; this file only records change.

## Versions: ADK 1 and ADK 2 in one repository

The template now lives in one repository with two branches: `main` (ADK 2, this history) and `v1` (ADK 1, frozen on `google-adk>=1.19.0`, tagged `v1.0.0`). The ADK 2 history is replayed on top of the ADK 1 history, so `git log` shows the v1 template followed by its rework. The package is `adk-agent-template` on both branches (`2.0.0` here). Both versions share one documentation layout, with a page comparing them: [ADK 1 vs ADK 2](explanation/adk1-vs-adk2.md).

## ADK 2.15 update

Bumped to `google-adk>=2.15.1,<3` (lock on 2.15.1). Nothing in the template had to change in code.

| Area | Change |
|---|---|
| Pin | `google-adk>=2.15.1,<3` |
| Verified | `just pre-commit`: ruff, ty and 157 offline tests pass. No real-Gemini session was run for this bump |

## ADK 2.14 update

Bumped to `google-adk>=2.14.0,<3`. Nothing in the template had to change in code.

| Area | Change |
|---|---|
| Pin | `google-adk>=2.14.0,<3` |
| Experimental APIs | `EventsCompactionConfig`, `ResumabilityConfig` and `InMemoryCredentialService` graduated to stable (confirmed: no `[EXPERIMENTAL]` warning on 2.14); the "experimental" wording is removed from the docs and the `[EXPERIMENTAL]` test filter is dropped |
| Enum tool arguments | Since 2.14 a tool parameter annotated `Enum` receives a **member** instead of the model's string. The template's tools keep `operation: str` and convert with `Operation(operation)` themselves, so they are unaffected, their own error message for an unknown value still reaches the model, and they do not depend on the new behaviour ([About services and tools](explanation/services-and-tools.md#enums-in-services-strings-at-the-boundary)) |
| Classifier | 2.14 gives an agent with an `output_schema`, no tools and a transfer target `set_model_response` instead of JSON mode. The classifier is not in that case; verified against real Gemini that its output and the `[agent:classifier]` callback are unchanged |
| Other 2.14 fixes that apply | A finished node no longer reruns when a later interrupt resumes; JoinNode loops and routes are preserved when flushing node output; the dev UI draws `Workflow` graphs; long multi-turn workflows are about 23% faster |
| Verified | 157 offline tests, and a real-Gemini session: seeded state, math, time, joke, division by zero, unknown timezone, blank message, clarifying question then resume |

## ADK 2.13 update

The first version of this template pinned `google-adk>=2.0.0b1`. ADK 2.0 went GA in May 2026 and has shipped 13 minor releases since.

| Area | Before (2.0.0b1 version) | Now (2.13) |
|---|---|---|
| Pin | `google-adk>=2.0.0b1` | `google-adk>=2.13.0,<3` |
| Default model | `gemini-2.5-flash` | `gemini-3.5-flash` |
| Env var | `GOOGLE_GENAI_USE_VERTEXAI` (deprecated since ADK 2.3) | `GOOGLE_GENAI_USE_ENTERPRISE` |
| Prompts | One rendered string per agent, passed as `instruction=` | `static.j2` → `static_instruction` (cacheable) + optional `dynamic.j2` → `InstructionProvider` reading session state ([Prompt templates](reference/prompt-templates.md)) |
| Agent export | `root_agent` only; docs claimed a `{folder}_agent` rule | `app = App(...)` and `root_agent`; folder renamed `root` → `template_agent`, equal to `AGENT_NAME` and the `App` name |
| Cross-cutting features | None | `App(plugins=, context_cache_config=, events_compaction_config=, resumability_config=)`, driven by settings, off by default |
| Logging | The same 4 generic callbacks copied on every agent | Purpose-specific callbacks, each attached to one agent (`[agent:<name>]`); no generic logging plugin |
| Plugins | `RequestLoggingPlugin` (generic lifecycle logs + tool-error recovery) | `ToolErrorRecoveryPlugin` (tool-error recovery only) + `MaxTurnsPlugin` + `MaxTokensPlugin` |
| Conversation guardrails | None | `MAX_CONVERSATION_TURNS` (50) and `MAX_CONVERSATION_TOKENS` (200000), `0` disables; the run stops in-band and the event carries error code `4001` / `4002` |
| Log privacy | Tool arguments logged at INFO | Names/operation at INFO, values at DEBUG |
| Entry node | `"START"` string | `START` from `google.adk.workflow` |
| Unknown branch | `"UNKNOWN"` route key | `DEFAULT_ROUTE` |
| Routing keys | Upper-case, mapped from the category | The category itself (`"math"`, `"time"`) |
| User text | Lost after the classifier: specialists received only the category | `capture_request` saves it to state; the dispatcher reads it by parameter name and passes a typed `SpecialistRequest` |
| Blank messages | Went through a full classification call | `capture_request` routes them straight to the apology |
| Specialist output | Default `{"result": ...}` dict, `str()`-ed by the formatter | `output_schema=SpecialistResponse`, typed formatter |
| Time tool | Always UTC time labelled with the requested zone | Real IANA conversion with `zoneinfo` (`tzdata` dependency); unknown zones → `ToolExecutionError` |
| Skills | None | `components/skills/` + `SkillToolset` example |
| Dev UI state | None | `initial_state.json` next to `agent.py` |
| `/health` | Custom endpoint, silently shadowed by ADK's | Removed; ADK provides `/health` and `/version` |
| Callbacks module | `after_agent.py` | `after_model.py` (it holds an after-model callback) |
| Tool errors | A `ToolExecutionError` aborted the whole conversation | The plugin returns it to the model as `{"error": ...}` so it can explain or retry ([About services and tools](explanation/services-and-tools.md#why-tool-errors-go-back-to-the-model)) |
| `APP_VERSION` | Hard-coded `0.1.0`, duplicated from `pyproject.toml` | Read from the installed package metadata |
| Test warnings | Unfiltered | One known third-party deprecation filtered, so a new warning stands out |
| Tests | Unit only (74) | + scripted fake model: the whole `App` runs offline, including clarifying-question resume (157) |

### Documentation restructured with Diátaxis

The flat `docs/` folder is now `tutorials/`, `how-to/`, `reference/` and `explanation/` (index: [docs/README.md](README.md)). Where the old pages went:

| Old page | Now |
|---|---|
| `ARCHITECTURE.md` | [About the architecture](explanation/architecture.md); testing table → [Testing](reference/testing.md); folder tree → [Project structure](reference/project-structure.md) |
| `WORKFLOW_PATTERNS.md` | [About workflow patterns](explanation/choosing-workflow-patterns.md); tables and pitfalls → [Workflow rules](reference/workflow-rules.md); approval steps → [How to require human approval](how-to/require-human-approval.md) |
| `INSTRUCTIONS.md` | [About prompts](explanation/prompts.md), [Prompt templates](reference/prompt-templates.md), [How to write a prompt](how-to/write-a-prompt.md), [How to add an Agent Skill](how-to/add-a-skill.md) |
| `SERVICES_VS_TOOLS.md` | [About services and tools](explanation/services-and-tools.md) |
| `TOOL_GUIDELINES.md` | [How to add a tool](how-to/add-a-tool.md); MCP-vs-custom → [About services and tools](explanation/services-and-tools.md#mcp-or-a-custom-tool) |
| README config table and structure tree | [Configuration](reference/configuration.md), [Project structure](reference/project-structure.md) |
| `CONTRIBUTING.md` "Adding things" | the [how-to guides](how-to/) |
| (new) | [Getting started tutorial](tutorials/getting-started.md), [Plugins and callbacks](reference/plugins-and-callbacks.md), [Errors](reference/errors.md), [About plugins and callbacks](explanation/plugins-vs-callbacks.md) |

## ADK behaviour changes worth knowing (2.1 → 2.13)

- **2.3** `GOOGLE_GENAI_USE_ENTERPRISE` replaces `GOOGLE_GENAI_USE_VERTEXAI` (the old name still works with a deprecation warning).
- **2.5** `SequentialAgent` / `ParallelAgent` / `LoopAgent` are rejected inside `Workflow` graphs.
- **2.7** `inject_session_state(..., use_jinja2=True)`: Jinja2 instruction templates. A model's declared capabilities decide whether an output schema can be combined with tools.
- **2.9** A node that failed **runs again** on workflow resume; keep node bodies idempotent. `InMemorySessionService` raises `SessionNotFoundError` when appending to an unknown session.
- **2.10** `${var}` and `\{var}` are no longer substituted in instructions. Skill lifecycle modes (experimental).
- **2.11** `abort_signal` on `Runner`/`Workflow`; `/run_sse` cancels the run when the client disconnects.
- **2.12** `require_confirmation` on `@node` / `FunctionNode`; `after_tool_callback` can screen tool output.
- **2.13** Telemetry defaults to OpenTelemetry GenAI semconv v2 (the `call_llm` span is gone); set `ADK_TELEMETRY_SCHEMA_VERSION_OPT_IN=otel_semconv_1_36` to keep v1. The base install is lighter: Google Cloud integrations (BigQuery, Firestore, ...) now come through ADK's extras.

- **2.14** Enum tool arguments arrive as members; 26 modules graduate from experimental (see "ADK 2.14 update" above). Details below.

### Experimental APIs
None of the ADK APIs the template uses is experimental any more as of 2.14: any `[EXPERIMENTAL]` warning in the test run is a new API worth reviewing before it is adopted.
## Porting from the ADK 1 template

Unchanged from v1: `services/`, tool wrappers, error hierarchy, Docker layout. Changed: the root agent, how agents are declared, and prompts.

| v1 template idiom | v2 template idiom |
|---|---|
| `root_agent = LlmAgent(..., tools=[...])` | `root_agent = Workflow(edges=[...])` with subagents and function nodes, wrapped in an `App` |
| `SequentialAgent([...])` / `ParallelAgent([...])` | `Workflow(edges=[...])` / fan-out edges + `JoinNode` |
| Prompt-driven routing | Function node returning `Event(route=...)` |
| Implicit JSON contract in a prompt | Pydantic `output_schema=...` |
| `SubAgent` + `transfer_to_agent` | `mode="task"` / `"single_turn"` subagents (finish via `finish_task`) |
| "Ask the user to confirm" tool | `RequestInput`, or `@node(require_confirmation=...)` |

### Checklist
1. List every `SequentialAgent` / `ParallelAgent` / `LoopAgent`; each becomes a `Workflow` (or a dynamic workflow if loop-shaped).
2. Grep for `transfer_to_agent`: each call is either a `task` subagent (auto-return) or a `chat` subagent (explicit transfer back).
3. Replace every "decide which tool to call" prompt with a classifier agent + dispatcher function node.
4. Formalise every implicit JSON contract as a Pydantic `output_schema`.
5. Move non-root agents out of `components/agents/` into a sibling `subagents.py` next to the workflow's `agent.py`, so discovery doesn't register them as roots.
6. Add an explicit `mode=` to every subagent.
7. Move prompts to `instructions/templates/<agent>/` ([Prompt templates](reference/prompt-templates.md)).
8. Test the `Workflow` composition (edges, routing dicts) and run the whole `App` against the scripted fake model.

### What doesn't port
- **Live streaming + graph workflows** can't be mixed; keep a plain agent or a dynamic workflow if you need streaming.
- **`task`-mode agents with subagents** are not supported; use `chat` for that layer or a nested `Workflow`.
- **Several `Event(output=...)` per function node**: use a dynamic workflow.

Graph rules and pitfalls: [Workflow rules](reference/workflow-rules.md#rules-that-bite).
