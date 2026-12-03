# How to enable context caching, compaction, resumability and tune the guardrails

> **ADK 2 only (`main`).** ADK 1 has no equivalent: see [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md).

Goal: turn on an `App`-level feature, or change a conversation limit.

1. **Set the variables** in `.env` (or the environment):

   ```bash
   CONTEXT_CACHE_ENABLED=true     # + CONTEXT_CACHE_MIN_TOKENS, _INTERVALS, _TTL_SECONDS
   COMPACTION_ENABLED=true        # + COMPACTION_INTERVAL, COMPACTION_OVERLAP_SIZE
   RESUMABLE=true
   MAX_CONVERSATION_TURNS=100     # 0 disables
   MAX_CONVERSATION_TOKENS=500000 # 0 disables
   ```

2. **Restart the server.** `build_app()` reads the settings once, at import.
3. **Check resumability against your nodes:** a resumed run replays from the session history and a failed node runs again, so keep node bodies idempotent.
4. **For caching, check the prefix size.** A cache only helps with a large stable prefix (`CONTEXT_CACHE_MIN_TOKENS`, default 2048); the demo prompts are too small to benefit. Keep volatile text in `dynamic.j2` so the static prefix stays valid.

Every variable and default: [Configuration](../reference/configuration.md).
