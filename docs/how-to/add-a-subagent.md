# How to add a subagent to the workflow

> **ADK 2 only (`main`).** ADK 1 has no equivalent: see [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md).

Goal: add an `LlmAgent` that the root `Workflow` routes to.

1. **Write its prompt.** Create `src/app/instructions/templates/<name>/static.j2` with a `description` in the frontmatter. Add `dynamic.j2` only if the prompt needs session state ([How to write a prompt](write-a-prompt.md)).
2. **Define its schemas** in `components/schemas/request.py` if it takes structured input or returns structured output (`input_schema`, `output_schema`).
3. **Declare the agent** in `components/agents/template_agent/subagents.py`:

   ```python
   my_agent = LlmAgent(
       name="my_agent",
       model=settings.MODEL,
       mode="task",                       # explicit: task | single_turn | chat
       description=InstructionsManager.get_description("my_agent"),
       static_instruction=InstructionsManager.get_static("my_agent"),
       input_schema=MyRequest,
       output_schema=MyResponse,          # required when a typed node follows
       tools=[my_tool],
   )
   ```

4. **Wire it** into `edges` in `agent.py`. If the dispatcher routes to it, add a route key (a `Category` value) and a dict entry; give it a successor (`(my_agent, formatter)`).
5. **Test it:**
   - Add assertions to `src/test/unit/components/subagents/test_subagents.py` (mode, schemas, prompts).
   - Update the routing assertions in `test_root_workflow.py`.
   - Add an end-to-end scenario to `test_workflow_e2e.py` if routing changed (extend `fake_llm.py` if the agent needs a new tool-based identity).
6. **Update the README flow diagram** if the graph shape changed.

See [Workflow rules](../reference/workflow-rules.md) for modes and pitfalls.
