# Plugins and callbacks

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/reference/plugins-and-callbacks.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

What ships in the template. This branch ships callbacks and no plugins.

## Plugins

None. `components/plugins/` is an empty package. ADK supports plugins (app-wide hooks); the ADK 2 template ships three ([Plugins and callbacks on `main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/reference/plugins-and-callbacks.md)).

## Callbacks (`components/callbacks/`, attached to the root agent)

| Function | Module | Hook | Logs |
|---|---|---|---|
| `log_agent_start` | `before_agent.py` | `before_agent_callback` | `Agent '<name>' execution starting` |
| `log_agent_end` | `after_agent.py` | `after_agent_callback` | `Agent '<name>' execution completed` |
| `log_before_tool` | `tool_callbacks.py` | `before_tool_callback` | `Tool '<name>' called with args: {...}` |
| `log_after_tool` | `tool_callbacks.py` | `after_tool_callback` | `Tool '<name>' completed` |

All return `None` (they never change behaviour). `log_before_tool` writes the tool arguments at INFO.

## Return values of tool callbacks

| Hook | `None` | A `dict` |
|---|---|---|
| `before_tool_callback` | Run the tool | Skip the tool and use the dict as its result |
| `after_tool_callback` | Keep the tool's response | Replace the response with the dict |

## Log format

`<LEVEL>: <module>.<function>: <message>` (`AppLoggingFilter`, `utils/logger.py`), for example `INFO: before_agent.log_agent_start: Agent 'template_agent' execution starting`.
