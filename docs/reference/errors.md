# Errors

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/reference/errors.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

`AppError` (`src/app/utils/error.py`) carries an `ErrorCode`, an HTTP status and optional `details`; `str(error)` renders `[CODE] message, details=...`.

| Code | Value | HTTP | Raised / used by |
|---|---|---|---|
| `GENERIC_ERROR` | 1000 | 500 | — |
| `INVALID_INPUT` | 1001 | 400 | `InvalidInputError` |
| `CONFIGURATION_ERROR` | 1002 | 500 | `ConfigurationError` (invalid settings at import) |
| `INSTRUCTION_ERROR` | 1003 | 500 | `InstructionError` (template missing or failing to render) |
| `WORKFLOW_ERROR` | 2001 | 500 | `WorkflowError` |
| `TOOL_EXECUTION_ERROR` | 3001 | 502 | `ToolExecutionError` (tools; returned to the model by `ToolErrorRecoveryPlugin`) |
| `MAX_CONVERSATION_TURNS_EXCEEDED` | 4001 | 429 | Event `error_code` set by `MaxTurnsPlugin` |
| `MAX_CONVERSATION_TOKENS_EXCEEDED` | 4002 | 429 | Event `error_code` set by `MaxTokensPlugin` |

The `4xxx` codes are carried on the early-exit **event** (`event.error_code` holds the code *name*), not raised as exceptions.
