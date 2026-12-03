# About prompts

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/explanation/prompts.md) · What differs: [ADK 1 vs ADK 2](adk1-vs-adk2.md)

How agent prompts reach the model in this template, and why. The file formats and syntax are in [Prompt templates](../reference/prompt-templates.md); to write one, see [How to write a prompt](../how-to/write-a-prompt.md).

## The problem with one string

ADK 2.x gives an `LlmAgent` several ways to receive instructions. The obvious one, `instruction="... {user_name} ..."`, has three problems for a template:

- ADK scans **every** string instruction on every model call and substitutes identifier-like `{name}` placeholders from session state. A literal brace in a prompt (a JSON example, say) that looks like an identifier raises `KeyError` at request time, when the key is missing.
- The whole prompt becomes "dynamic", so none of it can be cached by Gemini.
- The brace engine can only substitute; it cannot include a paragraph conditionally or loop over a list.

## Two parts

The template splits each prompt:

- **Static part** (`static.j2` → `static_instruction`): rendered once, at import, by the project's own strict Jinja environment. It becomes the system instruction, ADK never touches its braces, and the stable prefix stays valid for context caching. Because it is rendered from code-supplied variables (the `Operation` enum, the classifier's categories), the prompt cannot drift from the implementation, and a forgotten variable fails at startup instead of mid-conversation.
- **Dynamic part** (`dynamic.j2` → an `InstructionProvider`): rendered on every model call by ADK's sandboxed Jinja2 against session state. When both parts exist, ADK sends the static text as the system instruction and the dynamic text after it as ordinary content, so a changing value (a user's name) never invalidates the cached prefix.

Only create a dynamic part when the prompt genuinely depends on state; the classifier has none.

### Two sharp edges of the dynamic part

- **It must never render empty.** ADK still sends its fenced framing block ("your own system instruction for this turn") around an empty string: roughly 100 wasted tokens per call, for nothing. Every conditional therefore has an `else` that says something true ("The user has no preferred timezone."), and a test enforces it.
- **Undefined variables raise, even in an `if`.** ADK builds the environment with `StrictUndefined`, so `{% if missing %}` fails, the opposite of usual Jinja. Reading state through `state.get('key')` sidesteps it and is the only way to reach prefixed keys (`user:name`) anyway.

## Prompting is not data passing

A workflow node only receives its predecessor's output. To make the user's original text available later, `capture_request` writes it to state and the dispatcher reads it by declaring a parameter with the same name. That is wiring between nodes, not prompting: the specialists then receive a typed `SpecialistRequest` (`input_schema`) which ADK presents to the model as JSON, and answer through `finish_task` with a typed `SpecialistResponse`. State is also how a prompt gets per-user context: seeded for development from `initial_state.json`, or written by a node during a run.

The user text is kept in plain session state, not under `temp:`, because `temp:` values are never persisted and so cannot be relied on across a pause and resume (a task agent may pause to ask a clarifying question). It is overwritten on every new message.

## Skills

A skill (`SKILL.md` plus resources) is a different delivery mechanism: the model sees only its name and description until it decides to load it, so long reference material costs nothing on turns that do not need it. That is also its cost. A `SkillToolset` adds three tools to the agent, and every skill the model loads takes extra model round-trips. Hence the time prompt says to load the skill only when needed, not always. Short, always-relevant rules belong in `static.j2`; skills are for long, occasionally relevant guidance. The shipped `time-formatting` skill is deliberately tiny: it demonstrates the mechanism, not a case where progressive loading really pays off.

## Context caching

Off by default. A cache only helps with a large, stable prefix (`CONTEXT_CACHE_MIN_TOKENS`, 2048 by default), so the demo prompts are too small to benefit. The static/dynamic split exists so that real prompts can: keep the big stable material in the static part and the volatile text in the dynamic part. To turn it on: [How to enable app features](../how-to/enable-app-features.md).
