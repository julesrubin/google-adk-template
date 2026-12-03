# Project structure

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/reference/project-structure.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

```
src/app/
├── components/
│   ├── agents/
│   │   └── template_agent/        # folder name == AGENT_NAME == App name
│   │       ├── agent.py           # root_agent = Workflow(...), app = App(...)
│   │       ├── subagents.py       # classifier + calculator + time LlmAgents
│   │       └── initial_state.json # seeds dev-UI sessions
│   ├── nodes/                     # deterministic function nodes
│   ├── schemas/                   # Pydantic I/O between nodes
│   ├── plugins/                   # whole-app plugins (registered on the App)
│   ├── callbacks/                 # agent-specific hooks (one agent each)
│   ├── skills/                    # SKILL.md folders (SkillToolset)
│   └── tools/                     # custom/ and mcp/ tool wrappers
├── services/                      # pure Python business logic (no ADK imports)
├── instructions/                  # templates/<agent>/{static,dynamic}.j2 + manager
├── config/                        # Pydantic settings + constants
├── utils/                         # error hierarchy, logging
├── models/  routes/  middleware/  # HTTP API surface (empty scaffolding)
├── main.py  application.py        # FastAPI app factory
src/test/unit/                     # mirrors src/app; fake_llm.py = scripted model
```

## Layers

| Layer | Folders | May import |
|---|---|---|
| Presentation | `main.py`, `application.py`, `routes/`, `middleware/`, `models/` | everything below |
| Application | `services/` | `config/`, `utils/`; **never** `google.adk` |
| Domain | `components/` | `services/`, `config/`, `utils/`, `instructions/` |
| Infrastructure | `config/`, `utils/`, `instructions/` | **never** `services/` or `components/` |

## Naming and discovery

| Item | Rule |
|---|---|
| Agent folder | Directly under `components/agents/`; contains `agent.py` exporting `app` and/or `root_agent` |
| Agent folder name | Equal to `App.name` and `AGENT_NAME` |
| Subagents | In `subagents.py` next to `agent.py`, never in their own folder under `components/agents/` |
| `models/` vs `components/schemas/` | `models/`: HTTP request/response DTOs. `components/schemas/`: ADK node I/O. Never mix |
| Callback modules | Named after the hook: `before_agent.py`, `after_model.py`, `tool_callbacks.py` |
| Tests | `src/test/unit/<mirrors app>/test_*.py`, functions named `should_*` |
