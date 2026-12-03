# About services and tools

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/explanation/services-and-tools.md) · What differs: [ADK 1 vs ADK 2](adk1-vs-adk2.md)

## Two layers

```
┌─────────────────────────────────────┐
│ tools/                               │  ADK tool adapters
│ - handle ToolContext                 │
│ - wrap exceptions                    │
└──────────────┬──────────────────────┘
               │ calls
               ▼
┌─────────────────────────────────────┐
│ services/                            │  Business logic
│ - pure Python                        │
│ - no ADK dependencies                │
└─────────────────────────────────────┘
```

Business logic lives in a service; the tool is a thin adapter. The split buys four things:

1. **Testable.** Services are tested without ADK, tools by mocking `ToolContext`.
2. **Reusable.** The same service can serve a route, a CLI or a job.
3. **Framework independent.** It survives framework changes.
4. **Clear boundaries.** The tool owns the model-facing contract (signature, docstring, error shape); the service owns the rules.

Skip the split when the tool is pure ADK integration (calling another agent), the logic is a line or two, or the tool is a throwaway prototype.

## Enums in services, strings at the boundary

The model sends strings (`{"operation": "add"}`), so the tool's parameter is a `str`. The tool converts it with `Operation(operation)`, which validates and raises `ValueError` for an unknown value, and the service works with the type-safe enum. Validation, IDE support and documentation come for free, and the same enum feeds the prompt (the calculator's supported operations are rendered from it), so the prompt cannot drift from the code.

A note on ADK 2.14: a tool parameter annotated with an `Enum` now receives the enum **member** (ADK converts the model's string for you). The template still takes a `str` and converts it itself, for three reasons (the trade-off: the tool's schema then shows a free string, and the allowed values are listed in the prompt, rendered from the enum, instead of in the schema; an `Enum`-annotated parameter would put them in the schema, as the ADK 1 template's tool does): it does not depend on that behaviour, an unknown value fails inside the tool with an error message written for the model (instead of a validation error raised by the framework), and the usual pitfall of enum members (a `(str, Enum)` renders as `Operation.DIVIDE` in `str()` and f-strings) never reaches a message the model reads.

## Why tool errors go back to the model

Tools raise `ToolExecutionError` carrying a message written for the model. ADK would normally propagate that exception and abort the whole conversation. `ToolErrorRecoveryPlugin` instead returns `{"error": "<message>"}` as the tool's response, so the model can explain ("I can't divide by zero") or retry with a valid value. This is why error messages should say what was wrong and what a valid value looks like. See [Plugins vs. callbacks](plugins-vs-callbacks.md).

## MCP or a custom tool

Use an **MCP server** for:

- external data sources (PostgreSQL, MongoDB, Redis, REST APIs);
- toolsets reused across projects or centrally managed;
- third-party integrations that already have an MCP server (GitLab, GitHub, Confluence, Jira);
- declarative queries (SQL-style operations, complex data transformations).

Use a **custom Python tool** for:

- custom, domain-specific business logic;
- simple operations with minimal dependencies;
- anything needing Python libraries (NumPy, Pandas, ML inference, file processing).

Check [ADK's built-in tools](https://google.github.io/adk-docs/tools/built-in-tools/#built-in-tools) before writing a custom one.

Steps to add a tool: [How to add a tool](../how-to/add-a-tool.md).
