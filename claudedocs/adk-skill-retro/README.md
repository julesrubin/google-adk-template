# ADK skill retrospective

Output of the `/adk-release-analysis` skill run once per ADK 2.x release step,
from 2.0.0 to 2.15.1 (23 steps, 4 sessions at a time, dry run: nothing was
created on GitHub). The skill compares each release with the template **as it is
today** (ADK 2.15).

These files exist to review what the skill proposes and tune its selection of
features worth demonstrating. They are review material, not backlog: each run
ignored the others, so the same idea can appear more than once.

Skill: `.claude/skills/adk-release-analysis` on branch `ci/adk-release-analysis`
(PR #11).

| Release step | Proposals |
|---|---|
| [2.0.0 → 2.1.0](2.0.0_to_2.1.0.md) | none |
| [2.1.0 → 2.2.0](2.1.0_to_2.2.0.md) | feat: add an opt-in AutoTracingPlugin<br>feat: show request_input for proactive clarification |
| [2.2.0 → 2.3.0](2.2.0_to_2.3.0.md) | feat: add opt-in BigQuery Agent Analytics plugin<br>feat: expose context cache creation timeout |
| [2.3.0 → 2.4.0](2.3.0_to_2.4.0.md) | feat: demonstrate a Workflow exposed as a tool |
| [2.4.0 → 2.5.0](2.4.0_to_2.5.0.md) | feat: add a plugin that logs agent and run errors<br>feat: expose the agent over MCP with to_mcp_server |
| [2.5.0 → 2.6.0](2.5.0_to_2.6.0.md) | feat: demonstrate ReflectAndRetryModelPlugin for model errors |
| [2.6.0 → 2.6.1](2.6.0_to_2.6.1.md) | none |
| [2.6.1 → 2.6.2](2.6.1_to_2.6.2.md) | none |
| [2.6.2 → 2.6.3](2.6.2_to_2.6.3.md) | none |
| [2.6.3 → 2.7.0](2.6.3_to_2.7.0.md) | none |
| [2.7.0 → 2.7.1](2.7.0_to_2.7.1.md) | none |
| [2.7.1 → 2.8.0](2.7.1_to_2.8.0.md) | feat: add Model Armor guardrail plugin to the app<br>feat: cap LLM calls per run with ADK_MAX_LLM_CALLS<br>feat: opt in to experimental per-workflow token telemetry |
| [2.8.0 → 2.9.0](2.8.0_to_2.9.0.md) | feat: demonstrate FallbackModel for model failover |
| [2.9.0 → 2.9.1](2.9.0_to_2.9.1.md) | none |
| [2.9.1 → 2.9.2](2.9.1_to_2.9.2.md) | none |
| [2.9.2 → 2.10.0](2.9.2_to_2.10.0.md) | feat: show how the skill catalog is disclosed to the model<br>feat: opt in to function-tool argument validation |
| [2.10.0 → 2.11.0](2.10.0_to_2.11.0.md) | feat: add opt-in ToolCallIntegrityPlugin to build_plugins<br>feat: demonstrate graceful cancellation with abort_signal<br>feat: add opt-in SQLite memory service via sqlite:// URI |
| [2.11.0 → 2.12.0](2.11.0_to_2.12.0.md) | feat: demonstrate after_tool_callback to screen tool output |
| [2.12.0 → 2.13.0](2.12.0_to_2.13.0.md) | feat: demo ClassifierNode for workflow routing |
| [2.13.0 → 2.14.0](2.13.0_to_2.14.0.md) | feat: customize tool retry guidance in the error-recovery plugin<br>feat: show per-session event compaction through a plugin<br>feat: add a small eval set run with multi-run scoring |
| [2.14.0 → 2.14.1](2.14.0_to_2.14.1.md) | none |
| [2.14.1 → 2.15.0](2.14.1_to_2.15.0.md) | feat: add an offline eval set with pass^k and tool_parameter_match<br>feat: make session and artifact storage configurable |
| [2.15.0 → 2.15.1](2.15.0_to_2.15.1.md) | none |
