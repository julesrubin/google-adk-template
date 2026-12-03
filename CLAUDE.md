# CLAUDE.md

Guidance for Claude Code working on this ADK 1 agent template. Keep this file short: it holds **rules**, and points to the single doc where each topic lives. Don't copy doc content back into it.

## Project overview

Template for **Google ADK 1.x** agents (the `v1` branch, frozen on `google-adk>=1.39.1`): a single `LlmAgent` with tools and lifecycle callbacks, a framework-independent services layer, typed settings, a Jinja2 prompt and Docker deployment. The demo domain (calculator + time) is deliberately simple so the architecture stays in focus. The ADK 2 template lives on `main`.

When imports or signatures don't match, check the **installed package** (ADK 1.39) rather than the latest ADK docs: ADK 2 features (agent modes, graph workflows, Jinja2-rendered instructions) do not exist here.

## Claude Code execution policy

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
| Do a task (add a tool / prompt / callback / second agent) | [docs/how-to/](docs/how-to/) |
| Look up settings, structure, prompt templates, callbacks, errors, testing | [docs/reference/](docs/reference/) |
| Understand why (architecture, prompts, services vs tools) | [docs/explanation/](docs/explanation/) |
| How ADK 1 (`v1`) and ADK 2 (`main`) relate | [docs/explanation/adk1-vs-adk2.md](docs/explanation/adk1-vs-adk2.md) |
| Ground rules, dev loop, PR process | [CONTRIBUTING.md](CONTRIBUTING.md) |

When you change behaviour, update the page in its category (and its counterpart on `main` if the page exists on both branches); if you add a page, list it in the docs index.

## Rules to apply on every change

1. **Layering:** dependency direction is outer → inner; `services/` has no ADK imports; `config/` imports nothing from `services/` or `components/`. `models/`/`routes/`/`middleware/` are the HTTP API surface.
2. **Discovery:** ADK loads `components/agents/<folder>/agent.py` and takes `app`, then `root_agent`. The exported variable is **always `root_agent`**, whatever the folder is called (a variable named `<folder>_agent` is not found). The folder name is ADK's application name.
3. **Tools:** annotate a closed set of values with the enum (ADK puts the allowed values in the tool schema) but expect a plain string and convert it with `Operation(operation)`. Tools raise `ToolExecutionError`; nothing here handles it, so it aborts the request (HTTP 500).
4. **Prompts** live in `instructions/templates/`, never inline. ADK substitutes identifier-like `{x}` in a string `instruction` and raises `KeyError` when the key is missing; use `{x?}` for optional state. The prompt is rendered once at import.
5. **Callbacks** attach to the single agent. Don't log user data at INFO in new code (the shipped `log_before_tool` logs arguments at INFO: a known exception).
6. **`/health` is ADK's own** (ADK 1.39 registers it with `/version`): do not define a health route, it would be shadowed.
7. **This branch is frozen:** fixes that also apply to ADK 1.x only, no dependency bumps. `main` is ADK 2 and takes new work; backport a fix with a cherry-pick PR targeting `v1`; never merge between the branches.
8. **Tests never call a real model**, and keep coverage at or above 83%.
9. **Style:** Ruff, 88 columns, type hints, Google-style docstrings, `should_*` test names; comments only where the code isn't self-evident.

## MCP usage

Use Context7 for ADK docs lookup, and verify ADK 1.x specifics against the installed package (this branch targets 1.39), since the latest docs describe ADK 2.
