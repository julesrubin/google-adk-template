# CLAUDE.md

Guidance for Claude Code working on this ADK 2.x agent template. Keep this file short: it holds **rules**, and points to the single doc where each topic lives. Don't copy doc content back into it.

## Project overview

Production-ready template for **Google ADK 2.x** agents (targets **google-adk 2.15**, `>=2.15.1,<3`): a graph `Workflow` as root, subagent modes (`task`, `single_turn`, `chat`), function nodes emitting typed `Event`s, Pydantic schemas on every structured boundary, two-part prompts, and an `App` carrying opt-in cross-cutting features. The demo domain (calculator + time) is deliberately simple so the structural patterns stay in focus.

When imports or signatures don't match, check <https://adk.dev/api-reference/python/> or the **installed package** rather than patching around the error: this template was written against the installed code, and ADK docs on `main` can be ahead of the release.

## Claude execution policy

### Autonomous (no approval needed)

```bash
just install      # uv sync
just api          # dev API server
just format       # ruff format
just lint         # ruff check
just typecheck    # ty check
just test         # pytest + coverage
just pre-commit   # format + lint + typecheck + test
just build        # docker build
just run          # docker run
```

**Git:** only when the user explicitly requests it.
**File ops:** edit/create freely. Never delete without approval.

### Requires approval
Direct `uv`, `pytest`, `docker` invocations, any system change, file deletions. Rationale: `just` is the sanctioned interface for consistency and safety.

## Where things live

Docs follow Diátaxis: the index is [docs/README.md](docs/README.md). Put new content where the reader's need places it, keep each fact in one place, link instead of repeating.

| Need | Where |
|---|---|
| Learn (first run) | [docs/tutorials/getting-started.md](docs/tutorials/getting-started.md) |
| Do a task (add a subagent / node / tool / prompt / callback / plugin / skill, human approval, app features) | [docs/how-to/](docs/how-to/) |
| Look up settings, structure, graph rules, prompt templates, plugins & callbacks, errors, testing | [docs/reference/](docs/reference/) |
| Understand why (architecture, workflow patterns, prompts, plugins vs callbacks, services vs tools) | [docs/explanation/](docs/explanation/) |
| What changed, ADK behaviour changes, v1 porting | [docs/CHANGELOG.md](docs/CHANGELOG.md) |
| How ADK 1 (`v1` branch) and ADK 2 (`main`) relate | [docs/explanation/adk1-vs-adk2.md](docs/explanation/adk1-vs-adk2.md) |
| Ground rules, dev loop, PR checklist | [CONTRIBUTING.md](CONTRIBUTING.md) |

When you change behaviour, update the page in its category and add a CHANGELOG line; if you change the graph shape, update the README diagram; if you add a page, list it in the docs index.

## Rules to apply on every change

1. **Layering:** dependency direction is outer → inner; `services/` has no ADK imports; `config/` imports nothing from `services/` or `components/`. `models/`/`routes/`/`middleware/` (HTTP API surface) are separate from `components/schemas/` (ADK node I/O): never mix them.
2. **Discovery:** ADK loads `components/agents/<folder>/agent.py` and takes `app`, then `root_agent` (no `{folder}_agent` rule). Folder name == `App.name` == `AGENT_NAME`. Subagents go in `subagents.py`, never in their own folder under `components/agents/`.
3. **Every subagent has an explicit `mode`;** task agents get an `output_schema` when a typed node follows.
4. **Function nodes:** one `Event(output=...)` per run; parameters other than `node_input`/`ctx` are bound by name from `ctx.state`; annotate them. The full pitfall list is in [Workflow rules](docs/reference/workflow-rules.md#rules-that-bite).
5. **Prompts** live in `instructions/templates/<agent>/{static,dynamic}.j2`, never inline. `dynamic.j2` must never render empty. Don't use plain `instruction="... {x} ..."` strings (ADK substitutes identifier-like `{x}` and raises when the key is missing).
6. **Plugin vs callback:** whole-app behaviour → plugin (registered in `build_plugins()`, `[app]` tag); agent-specific → callback attached to that one agent (`[agent:<name>]` tag). Never copy a generic callback onto every agent. The conversation guardrails (`MAX_CONVERSATION_TURNS` / `_TOKENS`) are plugins.
7. **Logging:** no user data at INFO (tool argument values, message text) → DEBUG.
   **Tool errors:** tools raise `ToolExecutionError` with a model-readable message; the plugin returns it to the model (never let it abort the run).
8. **Don't define `/health`:** ADK provides it (a later route is silently shadowed).
9. **Tests never reach a real model:** `pyproject.toml` forces `MODEL=fake-model`; the scripted fake identifies agents by their tools, not prompt wording. New routing behaviour needs an e2e scenario.
10. **Branches:** `main` is ADK 2 and takes new work; `v1` is ADK 1, frozen on `google-adk>=1.19.0`. Backport a fix with a cherry-pick PR targeting `v1`; never merge between them. A page that exists on both branches links to its counterpart on its first line.
11. **Style:** Ruff, 88 columns, type hints, Google-style docstrings, `should_*` test names; comments only where the code isn't self-evident.

## MCP usage

Use Context7 for ADK docs lookup, and always verify 2.x specifics against the installed package (this template targets 2.15), since training data may predate them.
