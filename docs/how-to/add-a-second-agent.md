# How to add a second top-level agent

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/how-to/add-a-second-agent.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Goal: expose another independently addressable agent next to `template_agent`.

1. Create `components/agents/<name>/__init__.py` and `components/agents/<name>/agent.py`.
2. In `agent.py`, export `app = App(name="<name>", root_agent=...)` and `root_agent`. The folder name **must equal** the `App` name, or the runner logs a mismatch warning.
3. Keep its subagents in a sibling `subagents.py`, never in a folder of their own under `components/agents/`.
4. Add `initial_state.json` next to `agent.py` if its dev-UI sessions need seeded state.
5. Check `GET /list-apps` lists both; update `test_application.py`, which asserts the list.

Only do this if the agent must be addressable on its own; otherwise add a subagent ([How to add a subagent](add-a-subagent.md)).
