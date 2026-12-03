# Plugins and callbacks

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/reference/plugins-and-callbacks.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

What ships in the template. For when to use which, see [Plugins vs. callbacks](../explanation/plugins-vs-callbacks.md).

## Plugins (`components/plugins/`, registered in `agent.py::build_plugins()`)

| Plugin | Hook | Effect | Setting |
|---|---|---|---|
| `ToolErrorRecoveryPlugin` | `on_tool_error_callback` | Returns a `ToolExecutionError` to the model as `{"error": "<message>"}` instead of aborting the run; logs a warning (`[app]`). Other exceptions and cancellations still propagate | always on |
| `MaxTurnsPlugin` | `before_run_callback`, `on_event_callback` | Stops the run with `CONVERSATION_LIMIT_MESSAGE` once the session has more than `max_turns` user events; flags the event `MAX_CONVERSATION_TURNS_EXCEEDED` | `MAX_CONVERSATION_TURNS` (50; `0` disables) |
| `MaxTokensPlugin` | `before_run_callback`, `on_event_callback` | Stops the run once the summed `usage_metadata.total_token_count` of the session's events reaches `max_tokens`; flags the event `MAX_CONVERSATION_TOKENS_EXCEEDED` | `MAX_CONVERSATION_TOKENS` (200000; `0` disables) |

Guardrail details:

- The check runs once per invocation, before any agent. Returning content from `before_run_callback` halts the run with that content.
- Turns are counted from the session's `user`-authored events (the message being answered is already among them), so a session that predates the limit is still bounded.
- Tokens are those Gemini reported for earlier calls in the session; there is no tokenizer and no extra API call.
- The blocked answer is delivered in-band, as a normal event that carries `error_code` (over HTTP: status 200, a single event).
- Every user message counts, including one whose run failed (for example a model error), because the message is stored in the session before the run.

## Callbacks (`components/callbacks/`, attached to one agent)

| Function | Module | Hook | Attached to | Logs (`[agent:<name>]`) |
|---|---|---|---|---|
| `log_user_timezone` | `before_agent.py` | `before_agent_callback` | `time_agent` | The default timezone (`user:timezone` state or `UTC`) |
| `log_classification` | `after_model.py` | `after_model_callback` | `classifier` | The chosen category; skips partial streaming chunks |
| `log_calculation` | `tool_callbacks.py` | `before_tool_callback` | `calculator_agent` | `operation: <op>` at INFO, operands at DEBUG; ignores tools other than `calculate` |

All return `None` (they never change behaviour).

## Log tags

| Tag | Source |
|---|---|
| `[app]` | A plugin |
| `[agent:<name>]` | A callback |

Tool argument values and operands are user data: names and the operation at INFO, values at DEBUG.
