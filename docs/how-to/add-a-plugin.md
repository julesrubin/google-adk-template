# How to add a plugin

> **ADK 2 only (`main`).** ADK 1 has no equivalent: see [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md).

Goal: add behaviour that applies to the whole app (every run, agent, model call or tool call).

1. **Subclass `BasePlugin`** in `components/plugins/<name>_plugin.py`. Use `MaxTurnsPlugin` as the model:

   ```python
   class MyPlugin(BasePlugin):
       def __init__(self, limit: int) -> None:
           super().__init__(name="my_plugin")
           self.limit = limit

       async def before_run_callback(self, *, invocation_context):
           if too_much(invocation_context.session.events, self.limit):
               return types.ModelContent("Stopped.")   # halts the run with this content
           return None                                   # proceed
   ```

   - Returning content from `before_run_callback` halts the run; returning `None` lets it proceed.
   - To flag the early exit, remember the `invocation_id` and set `event.error_code` in `on_event_callback`.
   - Prefer reading the session's events over keeping counters in memory: it survives restarts and replicas.
2. **Export it** from `components/plugins/__init__.py`.
3. **Add a setting** if it has a threshold (`config/settings.py`, `.env.example`, [Configuration](../reference/configuration.md)); let `0` disable it.
4. **Register it** in `agent.py::build_plugins()`.
5. **Add an error code** if it flags events (`utils/error.py`, [Errors](../reference/errors.md)).
6. **Test it:** unit tests with a fake invocation context (see `test_max_turns_plugin.py`), a case in `test_app.py` for the registration, and an end-to-end scenario in `TestConversationGuardrails` style (set the setting with `monkeypatch`, build the app with `build_app()`).

Only for one agent? Use a callback ([How to add a callback](add-a-callback.md)). See [Plugins vs. callbacks](../explanation/plugins-vs-callbacks.md).
