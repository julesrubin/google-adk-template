# How to add a second agent

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/how-to/add-a-second-agent.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Goal: expose another independently addressable agent next to the root agent.

1. Create `src/app/components/agents/<name>/__init__.py` and `src/app/components/agents/<name>/agent.py`.
2. In `agent.py`, export the agent **as `root_agent`**:

   ```python
   root_agent = LlmAgent(name="analytics", model=settings.MODEL, instruction=..., tools=[...])
   ```

   The variable is always called `root_agent`, whatever the folder is called. A variable named `<name>_agent` is **not found** (ADK 1.19 answers "No root_agent found"). The folder name becomes the application name (`/apps/<name>/...`).
3. Give it its own prompt and tools ([How to write the agent's prompt](write-a-prompt.md), [How to add a tool](add-a-tool.md)).
4. Check that `GET /list-apps` lists it, and add tests in `src/test/unit/components/agents/`.

Only do this if the agent must be addressable on its own. Only folders directly under `components/agents/` are discovered, so anything else placed there becomes an agent candidate.
