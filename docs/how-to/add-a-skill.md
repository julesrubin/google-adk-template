# How to add an Agent Skill

> **ADK 2 only (`main`).** ADK 1 has no equivalent: see [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md).

Goal: give an agent long, occasionally relevant guidance that is loaded only when needed.

1. **Create the folder** `src/app/components/skills/<kebab-name>/SKILL.md`. The folder name must equal `name` in the frontmatter:

   ```markdown
   ---
   name: my-skill
   description: When to use it, in one or two sentences (max 1024 characters).
   ---

   Step 1: Read `references/guide.md`.
   Step 2: ...
   ```

2. **Add resources** under `references/`, `assets/` or `scripts/` if needed.
3. **Attach it** to the agent in `subagents.py`:

   ```python
   tools=[..., SkillToolset(skills=[load_skill("my-skill")])]
   ```

4. **Tell the prompt when to load it** (in `static.j2`): loading costs extra model calls, so say "only if ...", not "always".
5. **Test it:** `test_skills.py` already loads every skill folder (the loader rejects a name that differs from its folder, or invalid frontmatter).

Skill or prompt? Short, always-relevant rules go in `static.j2`; skills are for long, rarely needed material ([Prompts](../explanation/prompts.md#skills)).
