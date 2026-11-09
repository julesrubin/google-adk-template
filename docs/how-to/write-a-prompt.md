# How to write a prompt for an agent

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/how-to/write-a-prompt.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Goal: give an agent a static prompt, and optionally a per-request part that reads session state.

## Static part (always)

1. Create `src/app/instructions/templates/<agent>/static.j2`:

   ```jinja
   ---
   description: One line, used as the agent's description.
   ---
   You are the ... specialist.
   Supported operations: {% for op in operations %}`{{ op }}`{% if not loop.last %}, {% endif %}{% endfor %}.
   ```

2. Pass values that come from code (enums, settings) as variables so the prompt can't drift from the implementation. A missing variable fails at import.
3. Use it in the agent:

   ```python
   LlmAgent(
       ...,
       description=InstructionsManager.get_description("<agent>"),
       static_instruction=InstructionsManager.get_static("<agent>", operations=[...]),
   )
   ```

## Dynamic part (only if the prompt depends on session state)

1. Create `templates/<agent>/dynamic.j2`. List every state key it reads in `state_keys`, and give every `{% if %}` an `{% else %}` (it must never render empty):

   ```jinja
   ---
   description: Per-request context.
   state_keys:
     - "user:timezone"
   ---
   {% if state.get('user:timezone') -%}
   The user's preferred timezone is {{ state['user:timezone'] }}.
   {%- else -%}
   The user has no preferred timezone.
   {%- endif %}
   ```

2. Add it to the agent: `instruction=InstructionsManager.get_provider("<agent>")`.
3. Make the state key exist while you develop: add it to `components/agents/template_agent/initial_state.json` (seeds sessions created from the dev UI).

## Test it

`test_templates.py` checks every folder (description present, `state_keys` appear in the body, dynamic never renders empty). Add a case to `test_instructions_manager.py` for the rendered text, and an end-to-end assertion if the prompt changes behaviour.

Syntax details: [Prompt templates](../reference/prompt-templates.md). Why two parts: [Prompts](../explanation/prompts.md).
