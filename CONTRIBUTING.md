# Contributing

Thanks for your interest. This template targets **ADK 2.0 (Beta)**, so the contribution bar is slightly different from a stable project.

## Ground rules

1. **Verify ADK 2.0 API calls** against the official reference before submitting. Beta signatures may shift; never paper over an import error with a `try/except ImportError`.
2. **Preserve the hexagonal layering.** Business logic in `services/` must not import `google.adk`. Tool wrappers are the only allowed ADK adapter surface.
3. **Every subagent must declare a mode** (`task`, `single_turn`, or `chat`). Leaving it unset is a merge blocker.
4. **Function nodes emit exactly one `Event(output=...)` per execution.** If you need more, use a dynamic workflow.
5. **Tests are required.** Services, nodes, tool wrappers, and new subagents all need a test module.

## Development loop

```bash
just install       # uv sync
just format        # ruff format
just lint          # ruff check
just test          # pytest + coverage
just pre-commit    # all of the above — required before opening a PR
```

## Adding a new subagent

1. Create `src/app/components/subagents/<name>.py` with a module-level `<name>` export of type `Agent`.
2. Set `mode=` explicitly. Choose:
   - `single_turn` — pure classifier/formatter, parallelisable.
   - `task` — worker that auto-returns; cannot have subagents.
   - `chat` — user-facing or multi-level hierarchy.
3. Add its import to `src/app/components/subagents/__init__.py`.
4. Wire it into the root workflow's `edges`.
5. Add a test module under `src/test/unit/components/subagents/`.

## Adding a new function node

1. Create `src/app/components/nodes/<name>.py` with a function returning `Event`.
2. Export it from `src/app/components/nodes/__init__.py`.
3. Add a test under `src/test/unit/components/nodes/`.

## PR checklist

- [ ] `just pre-commit` passes locally
- [ ] New behaviour has tests
- [ ] Any new ADK 2.0 API is documented in `docs/WORKFLOW_PATTERNS.md` if non-trivial
- [ ] `README.md` flow diagram updated if the graph shape changed
