# How to write the agent's prompt

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/how-to/write-a-prompt.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Goal: change the agent's prompt, or add a prompt with variables.

## Change the existing prompt

1. Edit `src/app/instructions/templates/agent_instruction.j2`. The frontmatter is optional metadata; everything after it is the prompt.
2. **Restart the server.** The prompt is rendered once, at import.

## Add a prompt with variables

1. Create `src/app/instructions/templates/<name>.j2`:

   ```jinja
   ---
   description: One line about the prompt.
   author: Your team
   ---
   You work for {{ company }}.
   ```

2. Render it in `src/app/config/constants.py`, passing every variable (a missing one fails at startup):

   ```python
   MY_INSTRUCTION = instructions_manager.get_instructions("<name>", company="TechCorp")
   ```

3. Give it to the agent in `components/agents/root/agent.py`: `LlmAgent(..., instruction=MY_INSTRUCTION)`.

## Read session state in the prompt

Write ADK's single-brace placeholders in the template; Jinja leaves them alone and ADK fills them at every model call:

```jinja
The user's name is {user_name?}.
```

`{user_name}` (without `?`) raises `KeyError` when the key is not in the session state, so use the `?` form for optional values. Remember that a literal identifier-like brace in a prompt (a JSON example) is also treated as a placeholder.

## Test it

Add a case to `src/test/unit/instructions/test_instructions_manager.py`: render the template and assert on the text, and check that a missing variable raises `InstructionError`.

Syntax and API: [Prompt templates](../reference/prompt-templates.md). Why it works this way: [About prompts](../explanation/prompts.md).
