# Project structure

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/reference/project-structure.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

```
src/app/
├── components/
│   ├── agents/
│   │   └── root/                  # one agent folder: ADK's application name is "root"
│   │       ├── __init__.py
│   │       └── agent.py           # root_agent = LlmAgent(...)
│   ├── tools/                     # custom/ (Python tools) and mcp/ (MCP loaders)
│   ├── callbacks/                 # before_agent.py, after_agent.py, tool_callbacks.py
│   └── plugins/                   # empty
├── services/                      # pure Python business logic (no ADK imports)
├── instructions/                  # templates/agent_instruction.j2 + instructions_manager.py
├── config/                        # settings.py (Pydantic) + constants.py (loaded prompt)
├── utils/                         # error.py (error hierarchy), logger.py (logging filter)
├── models/  routes/  middleware/  # HTTP API surface (empty scaffolding)
├── main.py  application.py        # FastAPI app factory
src/logging.conf                   # logging configuration used by the start script
src/test/unit/                     # mirrors src/app
```

## Layers

| Layer | Folders | May import |
|---|---|---|
| Presentation | `main.py`, `application.py`, `routes/`, `middleware/`, `models/` | everything below |
| Application | `services/` | `utils/`; **never** `google.adk` |
| Domain | `components/` | `services/`, `config/`, `utils/` |
| Infrastructure | `config/`, `utils/`, `instructions/` | **never** `services/` or `components/` |

## Naming and discovery

| Item | Rule |
|---|---|
| Agent folder | Directly under `components/agents/`; contains `agent.py` exporting `root_agent` (or an `app`) |
| Exported variable | Always `root_agent`, whatever the folder is called |
| Application name | The folder name (`root`), used in URLs such as `/apps/root/...` |
| `models/` vs the rest | `models/` is for HTTP request and response DTOs |
| Callback modules | Named after the hook: `before_agent.py`, `after_agent.py`, `tool_callbacks.py` |
| Tests | `src/test/unit/<mirrors app>/test_*.py`, functions named `should_*` |
