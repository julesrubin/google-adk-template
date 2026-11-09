# Contributing

This template targets **ADK 2.13**. Some of the APIs it demonstrates are still experimental upstream, so the bar is slightly different from a fully stable project.

## Ground rules

1. **Verify ADK API calls** against the official reference or the installed package before submitting. Never paper over an import error with `try/except ImportError`.
2. **Preserve the layering.** `services/` must not import `google.adk`; tools are the only ADK adapter over services; `config/` imports nothing from `services/` or `components/` ([Project structure](docs/reference/project-structure.md#layers)).
3. **Every subagent declares its `mode`** (`task`, `single_turn` or `chat`). Unset is a merge blocker.
4. **Graph rules** (one `Event(output=...)` per node, route keys, name-bound parameters, `output_schema` on task agents...) are in [Workflow rules](docs/reference/workflow-rules.md#rules-that-bite).
5. **Prompts live in `instructions/templates/<agent>/`**, never inline in Python. A `dynamic.j2` must never render empty ([Prompt templates](docs/reference/prompt-templates.md)).
6. **Plugin or callback?** Whole-app behaviour is a plugin; behaviour for one agent is a callback ([About plugins and callbacks](docs/explanation/plugins-vs-callbacks.md)).
7. **Never log user data at INFO** (tool argument values, message text): names and operations at INFO, values at DEBUG.
8. **Tests are required** for services, nodes, tools, callbacks, plugins and new agents. Tests must never reach a real model ([Testing](docs/reference/testing.md)).

## Development loop

```bash
just install       # uv sync
just format        # ruff format
just lint          # ruff check
just test          # pytest + coverage (no network)
just pre-commit    # all of the above, required before opening a PR
```

## How to add things

See the [how-to guides](docs/README.md#how-to-guides): subagent, function node, tool, prompt, callback, plugin, skill, human approval, app features, second agent.

## Documentation

Docs follow [Diátaxis](https://diataxis.fr/): put a page where its **reader's need** places it (tutorial, how-to, reference or explanation), keep each fact in one place, and link instead of repeating.

## PR checklist

- [ ] `just pre-commit` passes locally
- [ ] New behaviour has tests; no test can reach a real model
- [ ] The README flow diagram is updated if the graph shape changed
- [ ] The relevant docs page is updated in its category, and the [docs index](docs/README.md) lists any new page
- [ ] Notable changes are added to [docs/CHANGELOG.md](docs/CHANGELOG.md)
