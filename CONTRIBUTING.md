# Contributing to Google ADK Template

Thank you for your interest in contributing! This is the **ADK 2** template (`main`, `google-adk>=2.15.1,<3`). The ADK 1 template lives on the `v1` branch; see [ADK 1 vs ADK 2](docs/explanation/adk1-vs-adk2.md).

## Ground rules

1. **Verify ADK API calls** against the official reference or the installed package before submitting. Never paper over an import error with `try/except ImportError`.
2. **Preserve the layering.** `services/` must not import `google.adk`; tools are the only ADK adapter over services; `config/` imports nothing from `services/` or `components/` ([Project structure](docs/reference/project-structure.md#layers)).
3. **Every subagent declares its `mode`** (`task`, `single_turn` or `chat`). Unset is a merge blocker.
4. **Graph rules** (one `Event(output=...)` per node, route keys, name-bound parameters, `output_schema` on task agents...) are in [Workflow rules](docs/reference/workflow-rules.md#rules-that-bite).
5. **Prompts live in `instructions/templates/<agent>/`**, never inline in Python. A `dynamic.j2` must never render empty ([Prompt templates](docs/reference/prompt-templates.md)).
6. **Plugin or callback?** Whole-app behaviour is a plugin; behaviour for one agent is a callback ([About plugins and callbacks](docs/explanation/plugins-vs-callbacks.md)).
7. **Never log user data at INFO** (tool argument values, message text): names and operations at INFO, values at DEBUG.
8. **Tests are required** for services, nodes, tools, callbacks, plugins and new agents. Tests must never reach a real model ([Testing](docs/reference/testing.md)).

## Branches

This repository keeps two versions of the template ([ADK 1 vs ADK 2](docs/explanation/adk1-vs-adk2.md)):

- **`main`** is ADK 2 and takes all new work.
- **`v1`** is ADK 1, frozen on `google-adk>=1.19.0`. It only gets fixes that also apply to ADK 1.x.
- A fix that applies to both is made on `main` first, then **backported with a cherry-pick PR that targets `v1`**.
- **Never merge `v1` into `main`** (or the reverse): the two histories are meant to stay separate, as in `google/adk-python`.
- A documentation page that exists on both branches is changed on both, and a page that is shared word for word (the [comparison page](docs/explanation/adk1-vs-adk2.md)) stays identical.

## Development loop

```bash
just install       # uv sync
just format        # ruff format
just lint          # ruff check
just typecheck     # ty check
just test          # pytest + coverage (no network)
just pre-commit    # all of the above, required before opening a PR
```

## How to add things

See the [how-to guides](docs/README.md#how-to-guides): subagent, function node, tool, prompt, callback, plugin, skill, human approval, app features, second agent.

## Documentation

Docs follow [Diátaxis](https://diataxis.fr/): put a page where its **reader's need** places it (tutorial, how-to, reference or explanation), keep each fact in one place, and link instead of repeating. A page that exists on both branches links to its counterpart on its first line.

## Commit Message Guidelines

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting, etc.)
- `refactor:` - Code refactoring
- `test:` - Test additions or changes
- `chore:` - Build process or auxiliary tool changes

Examples:
```
feat: add calculator tool with division operation
fix: handle division by zero in calculator service
docs: update architecture decision for services layer
test: add integration tests for time service
```

## Pull Request Process

1. **Update documentation**: if your changes affect functionality, update the relevant docs page, and its counterpart on the other branch when the page exists on both.

2. **Ensure CI passes**: all GitHub Actions workflows must pass:
   - Tests workflow
   - Linting workflow
   - Docker build workflow

3. **Write a clear PR description**:
   - What does this PR do?
   - Why is this change needed?
   - How has it been tested?
   - Any breaking changes?

   Pull requests are squash-merged: the PR title becomes the commit subject, so write it as a Conventional Commit (see above).

4. **Link related issues**: reference any related issues in the PR description.

5. **Request review**: wait for maintainer review and address feedback.

### Checklist

- [ ] `just pre-commit` passes locally
- [ ] New behaviour has tests; no test can reach a real model
- [ ] The README flow diagram is updated if the graph shape changed
- [ ] The relevant docs page is updated in its category, and the [docs index](docs/README.md) lists any new page
- [ ] Notable changes are added to [docs/CHANGELOG.md](docs/CHANGELOG.md)

## Reporting Issues

### Bug Reports

Include:
- Clear description of the bug
- Steps to reproduce
- Expected vs actual behavior
- Environment details (Python version, OS, etc.)
- Relevant logs or error messages

### Feature Requests

Include:
- Clear description of the feature
- Use case and motivation
- Proposed implementation approach (if applicable)
- Any breaking changes or dependencies

## Code of Conduct

### Our Standards

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Accept responsibility and apologize for mistakes
- Focus on what is best for the community

### Unacceptable Behavior

- Harassment or discriminatory language
- Trolling or insulting comments
- Public or private harassment
- Publishing others' private information
- Other conduct inappropriate in a professional setting

## Questions?

If you have questions about contributing:
- Open a GitHub Discussion
- Review existing issues and PRs
- Check the documentation in the `docs/` folder

## License

By contributing, you agree that your contributions will be licensed under the Apache License 2.0.
