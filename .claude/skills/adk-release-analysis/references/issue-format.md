# Issue format

One issue per proposal. Title: `feat: <what to demonstrate>` (Conventional
Commits, imperative, under 70 characters). Labels: `adk-feature` and `v2`.

Body, in this order:

```markdown
## Feature
What ADK added, in one or two sentences. Name the API or setting.

## Source
ADK <version> release notes: <link to the release or the PR mentioned in it>.

## What the template does today
How this repo handles the same need now, with file paths.

## Proposal
What to change or add so the template demonstrates the feature. State whether it
replaces an existing pattern or comes alongside it, and why that is worth it for
a reference template.

## Files likely touched
- `path`: why

## Acceptance
- [ ] Checks a reviewer can run (`just pre-commit`, a test, a manual step).
- [ ] Docs updated in the right Diataxis category.
```

Keep it short. No code beyond a few lines of illustration.
