# About prompts

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/explanation/prompts.md) · What differs: [ADK 1 vs ADK 2](adk1-vs-adk2.md)

How the agent's prompt reaches the model in this template, and why. The file format and syntax are in [Prompt templates](../reference/prompt-templates.md); to write one, see [How to write a prompt](../how-to/write-a-prompt.md).

## One template, rendered once

The prompt is a Jinja2 file with YAML frontmatter, `instructions/templates/agent_instruction.j2`. `InstructionsManager.get_instructions("agent_instruction")` renders it once, when `config/constants.py` is imported, and the result is passed to the agent as `instruction=`. Keeping the prompt in a file separates content from code, lets it take variables, and makes prompt changes reviewable in version control. Because the environment is strict (`StrictUndefined`), a variable the template needs but nobody passed fails at startup with an `InstructionError`, not in the middle of a conversation. The cost is that the prompt is read at import: **changing the template needs a server restart**.

## What ADK does with a string instruction

ADK 1.19 scans every string `instruction=` on every model call and substitutes placeholders from the session state:

- `{name}` is replaced by the state value and raises `KeyError` ("Context variable not found") when the key is missing;
- `{name?}` is the optional form: a missing key becomes an empty string;
- `{artifact.file}` loads an artifact;
- braces that do not look like a state name (a JSON example such as `{"role": "user"}`) are left alone, but an identifier-like brace that is not in state raises.

The shipped prompt has no braces, so none of this is triggered. It matters as soon as a prompt contains an example with an identifier-like brace, and it is also how a prompt can read session state on this branch: write `{user_name?}` in the template. Jinja leaves single braces untouched, so ADK fills them at each request. The template does not demonstrate this.

If `instruction=` is a callable (an `InstructionProvider`), ADK uses what it returns verbatim and skips the substitution.

## Caching, and the ADK 2 template's two-part prompt

A prompt that is one string, some of it filled per request, cannot be cached as a whole by Gemini. ADK 1.19 already offers the way out: a `static_instruction` is sent as the system instruction without any substitution, and when an `instruction` is also set it is sent after it as ordinary content, so a changing value never invalidates the stable prefix. This template does **not** use it (its single prompt is small and static). The ADK 2 template does, as `static.j2` and `dynamic.j2` per agent; the difference is in the template's design, plus ADK 2.7's Jinja2 rendering of the dynamic part. See [About prompts on `main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/explanation/prompts.md).

## What is not a prompt

Frontmatter in the template (`description`, `author`) is metadata: nothing reads it to build the agent (the agent's `description` comes from a constant in `config/constants.py`). `get_template_info()` returns it, together with the template's undeclared variables, for tooling.
