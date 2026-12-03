# Prompt templates

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/reference/prompt-templates.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Lookup for how the agent's prompt is stored, rendered and delivered. For the reasoning, see [About prompts](../explanation/prompts.md).

## Layout

```
src/app/instructions/
├── instructions_manager.py
└── templates/
    └── agent_instruction.j2     # YAML frontmatter + Jinja2 body
```

## Delivery

| Item | Value |
|---|---|
| Rendered | Once, at import (`config/constants.py`) |
| Rendered by | `InstructionsManager` (this project's Jinja environment, `StrictUndefined`) |
| Delivered as | `LlmAgent(instruction=<str>)` |
| Variables | Those passed to `get_instructions(**vars)` |
| Session state | Only through ADK's single-brace placeholders (below) |

## Frontmatter

| Field | Required | Use |
|---|---|---|
| `description` | no | Documentation; returned by `get_template_info()` |
| `author` | no | Documentation; returned by `get_template_info()` |

## `InstructionsManager` API

| Method | Returns |
|---|---|
| `get_instructions(template, **kwargs)` | The rendered body (`str`), without the frontmatter. `InstructionError` if the file is missing, cannot be read, or a variable is missing |
| `get_template_info(template)` | `dict` with `name`, `description`, `author`, `variables` (undeclared Jinja variables) and `frontmatter` |

`template` is the file name without `.j2`.

## ADK placeholders in a string instruction (ADK 1.19)

Applied by ADK on every model call, after the template was rendered.

| Syntax | Effect |
|---|---|
| `{key}` | Session-state value; `KeyError` if the key is missing |
| `{key?}` | Session-state value; empty string if missing |
| `{artifact.name}` | Artifact content |
| `{ ... }` that is not a state name | Left as written |

A state key may carry a prefix (`user:`, `app:`, `temp:`). An `instruction` given as a callable is used verbatim, without substitution.

## Other ways ADK accepts a prompt

| Mechanism | State placeholders | Gemini context cache |
|---|---|---|
| `instruction="..."` (this template) | Substituted | Not valid |
| `instruction=callable` | Not substituted | Not valid |
| `static_instruction="..."` | Never substituted | Valid |

Used with an `instruction`, a `static_instruction` is the system instruction and the `instruction` follows as content. This template uses only `instruction="..."`.
