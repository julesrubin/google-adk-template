# About plugins and callbacks

> **ADK 2 only (`main`).** ADK 1 has no equivalent: see [ADK 1 vs ADK 2](adk1-vs-adk2.md).

ADK lets you hook into a run in two ways, and the template uses both because they answer different questions.

| | Plugin | Callback |
|---|---|---|
| Scope | The whole app: every run, agent, model call and tool call | One agent |
| Registered | Once, on the `App` | Passed to one `LlmAgent` |
| Lives in | `components/plugins/` | `components/callbacks/` |
| Typical use | Guardrails, error recovery, cross-cutting policy | Behaviour or observation that only one agent needs |

A rule of thumb: if you would otherwise copy the same function onto every agent, it is a plugin. If only one agent has anything to say, it is a callback. The first version of this template copied four generic logging callbacks onto every agent, which is the smell this split removes.

## What the template's plugins show

The shipped plugins are chosen because they do something a callback cannot do well:

- **`MaxTurnsPlugin` and `MaxTokensPlugin`** are runner-level guardrails. They run once per invocation, before any agent, in `before_run_callback`, and can halt the run by returning content. A per-agent callback would run too late and only for its own agent. Both decide from the *session's events* instead of an in-memory counter, so the limit survives restarts (and holds across replicas once sessions live in a shared store), and a session that began before the limit existed is still bounded. The token budget uses the usage Gemini already reports, so there is no tokenizer and no extra API call.
  The stop is in-band: the caller gets a normal answer saying the limit was reached, and the event carries an `error_code` so a client can tell it apart from a real answer. That keeps one status model for failures instead of inventing a second channel.
- **`ToolErrorRecoveryPlugin`** applies the same policy to every tool of every agent: a `ToolExecutionError` is handed back to the model as `{"error": ...}`. Without it ADK propagates the exception and the whole conversation aborts over, say, a division by zero or a timezone the model got wrong. With it the model can explain or retry. Only the message goes back, never `details`, and unexpected exceptions still propagate, because swallowing real bugs would hide them.

## Why there is no generic logging plugin

The template used to ship one, and it was removed on purpose. ADK already ships a `LoggingPlugin` for the "log everything" case, and generic lifecycle logs are noise once a platform tracer is attached. What a log line can usefully say is usually something only one agent knows: the category the classifier chose, the operation the calculator is about to run, the timezone the time agent will default to. Those are callbacks, tagged `[agent:<name>]`.

Both kinds of log follow one privacy rule: user data (tool argument values, message text) is logged at DEBUG, never at INFO; names and operations are fine at INFO.

## Choosing

- Must it hold for every agent, or stop a run before it starts → plugin.
- Does only one agent care → callback.
- Does it need to change what a tool or model receives, for one agent → callback that returns a value (returning a value short-circuits; returning `None` observes).

Shipped plugins and callbacks, hooks and settings: [Plugins and callbacks](../reference/plugins-and-callbacks.md). Steps: [How to add a plugin](../how-to/add-a-plugin.md), [How to add a callback](../how-to/add-a-callback.md).
