# Prompt templates

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/reference/prompt-templates.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Lookup for how agent prompts are stored, rendered and delivered. For the reasoning behind the design, see [Prompts](../explanation/prompts.md).

## Layout

```
src/app/instructions/templates/<agent>/
├── static.j2     # required: description + static_instruction
└── dynamic.j2    # optional: per-request instruction
```

Each file is YAML frontmatter followed by a Jinja2 body.

## Files

| | `static.j2` | `dynamic.j2` |
|---|---|---|
| Delivered as | `LlmAgent(static_instruction=...)` | `LlmAgent(instruction=<provider>)` |
| Rendered | once, at import | on every model call |
| Rendered by | `InstructionsManager.get_static()` (this project's Jinja environment, `StrictUndefined`) | ADK, `inject_session_state(use_jinja2=True)` (sandboxed, `StrictUndefined`) |
| Variables | those passed to `get_static(**vars)` | session state keys + `state` mapping + `artifact()` |
| Session state | no | yes |
| Gemini context cache | valid | not valid |

When both are set, ADK sends the static text as the system instruction and the dynamic text **after it as ordinary content**, fenced as "your own system instruction for this turn".

## Frontmatter

| Field | File | Required | Use |
|---|---|---|---|
| `description` | `static.j2` | yes | `LlmAgent.description` via `InstructionsManager.get_description()` |
| `description` | `dynamic.j2` | no | Documentation |
| `author` | any | no | Documentation |
| `state_keys` | `dynamic.j2` | yes | Session keys the template reads; each must appear in the body (checked by `test_templates.py`) |

## `InstructionsManager` API

| Method | Returns |
|---|---|
| `get_description(agent)` | `description` from `<agent>/static.j2` |
| `get_static(agent, **variables)` | Rendered static prompt (`str`); `InstructionError` if a variable is missing |
| `get_provider(agent)` | Async `InstructionProvider` for `<agent>/dynamic.j2`; `InstructionError` if the file is missing |
| `get_template_info(agent, kind)` | Frontmatter metadata of one template |

## Dynamic template syntax (ADK's Jinja2)

| Need | Syntax |
|---|---|
| Unprefixed state key | `{{ key }}` (raises if missing) |
| Any state key, including `user:` / `app:` | `state['user:name']`, `state.get('user:name')` |
| Optional key | `{% if state.get('key') %}...{% else %}...{% endif %}` |
| Artifact | `{{ artifact('notes.md') }}` |

`{% if missing_name %}` **raises** (`StrictUndefined`). Use `state.get(...)`.

A `dynamic.j2` must never render empty: ADK still sends its framing block around an empty string. Give every `{% if %}` an `{% else %}` (`test_templates.py` enforces it).

## Other ways ADK accepts a prompt

| Mechanism | State placeholders | Context cache |
|---|---|---|
| `static_instruction="..."` | Never substituted | Valid |
| `instruction="... {key} {key?} {artifact.f}"` | Yes (`{key}` raises if missing, `{key?}` → empty) | Not valid |
| `instruction=callable` (`InstructionProvider`) | Only if the callable calls `inject_session_state` | Not valid |
| Skills (`SKILL.md` + `SkillToolset`) | Optional | n/a |

This template uses `static_instruction` + provider only.

## Where session state comes from

| Source | Applies to |
|---|---|
| `components/agents/template_agent/initial_state.json` | Sessions created explicitly (dev UI, `POST /apps/{app}/users/{u}/sessions`); re-read on every session; not applied to runner-auto-created sessions |
| `create_session(state={...})` | Your own runner or API clients; wins over the file key by key |
| `Event(state={...})` or `ctx.state[...] = ...` in a node | During a run |

`temp:` keys are never persisted.

## Skills

| Item | Value |
|---|---|
| Location | `components/skills/<name>/SKILL.md` (+ `references/`, `assets/`, `scripts/`) |
| Name rule | folder name == frontmatter `name`, lowercase kebab-case, ≤ 64 characters |
| Required frontmatter | `name`, `description` (≤ 1024 characters) |
| Loader | `components.skills.load_skill(name)` |
| Tools added by `SkillToolset` | `list_skills`, `load_skill`, `load_skill_resource` |
