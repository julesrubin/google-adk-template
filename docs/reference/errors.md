# Errors

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/reference/errors.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

`AppError` (`src/app/utils/error.py`) carries an `ErrorCode`, an HTTP status and optional `details`; `str(error)` renders `[CODE] message, details=...` and `to_dict()` gives the structured form.

| Code | Value | HTTP | Raised / used by |
|---|---|---|---|
| `GENERIC_ERROR` | 1000 | 500 | — |
| `INVALID_INPUT` | 1001 | 400 | `InvalidInputError` |
| `CONFIGURATION_ERROR` | 1002 | 500 | `ConfigurationError` (invalid settings at import) |
| `INSTRUCTION_ERROR` | 1003 | 500 | `InstructionError` (template missing or failing to render) |
| `TOOL_EXECUTION_ERROR` | 3001 | 502 | `ToolExecutionError` (tools) |

Nothing on this branch handles a `ToolExecutionError` raised inside a tool: ADK propagates it and `/run` answers HTTP 500, so the model does not see the message ([About services and tools](../explanation/services-and-tools.md#tool-errors)).
