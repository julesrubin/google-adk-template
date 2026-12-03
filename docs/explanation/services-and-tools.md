# About services and tools

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/explanation/services-and-tools.md) · What differs: [ADK 1 vs ADK 2](adk1-vs-adk2.md)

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

## Enums in services and in tool signatures

The tool declares `operation: Operation`, where `Operation` is a `(str, Enum)` defined in the service. Three things follow, all checked against ADK 1.19:

- **The model sees the allowed values.** ADK builds the tool's schema from the annotation, so `operation` appears as an `enum` of `add`, `subtract`, `multiply`, `divide`.
- **The value still arrives as a plain string.** ADK 1.19 passes `"add"`, not `Operation.ADD`, even though the parameter is annotated with the enum.
- **So the tool converts it itself**, with `Operation(operation)`. That validates the value (an unknown one raises `ValueError`) and gives the service a type-safe enum. The call is harmless if ADK passes a member instead (newer ADK versions do).

The same enum could feed the prompt, so that the prompt cannot drift from the code; the ADK 2 template does this (see [ADK 1 vs ADK 2](adk1-vs-adk2.md)).

One quirk: the service builds its error message from the enum member, so a failing call reads `Operation 'Operation.DIVIDE' failed: Division by zero is not allowed`, not `'divide'`.

## Tool errors

A tool wraps a service's `ValueError` as `ToolExecutionError`, which carries an error code, an HTTP status and structured `details`. On this branch nothing handles that exception: ADK propagates it and the request ends with HTTP 500, so the message reaches the logs but **not the model**. (The ADK 2 template returns it to the model instead.) The time tool has no such wrapping, and it does not validate the timezone: see below.

## The time service is a simplification

`get_current_time_info` always reads the current time in UTC and labels it with whatever timezone was requested (`"Europe/Paris"`, or even `"Atlantis/Lost"`). The code says so ("for simplicity, we'll just return UTC time"). It demonstrates the layering, not time zones. A real service would use `zoneinfo`; the ADK 2 template does.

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
