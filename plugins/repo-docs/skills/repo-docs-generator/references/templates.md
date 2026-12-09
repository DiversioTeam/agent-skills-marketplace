# Templates

Use only the sections the actual repo needs; these are not a minimum length or
a mandatory directory tree. Omit directory trees, file inventories, generic
encouragement, and blanket style bans. Verify safety claims before filling
permission placeholders; see [model guidance](model-guidance.md).

## AGENTS.md Template

````markdown
# AGENTS.md

## What This Repo Is

<One short paragraph on purpose, runtime shape, and ownership boundaries.>

## Commands

```bash
<verified wrapper, test, lint, or type-check command>
<verified command>
```

## Non-Negotiable Rules & Gotchas

- <Hard invariant or non-obvious gotcha — state when it applies and why.>
- <Judgment cue where style varies, e.g. match surrounding naming, idiom, and comment density.>
- <Optional for UI/diagram repos: render and visually inspect output via `<preview/screenshot command>` before finishing.>

## Task Routes

Load deeper docs only when working on that area:

- Use `<architecture doc>` when changing service boundaries or data flows.
- Use `<quality doc>` for full CI jobs, active type gate, and recurring failures.
- Use `<deployment runbook>` only when preparing an authorized deployment.

## Completion & Permissions

- <Requested outcome and required verification for code vs. docs changes.>
- <Verified safe local actions allowed without repeated approval (only after confirming isolated fixtures and no live/paid side effects).>
- <Actions requiring explicit approval: pushes, deploys, external publication, or destructive writes.>
````

## CLAUDE.md Template

```markdown
@AGENTS.md

---

## Notes

This `CLAUDE.md` intentionally sources `AGENTS.md` so that requirements,
commands, and agent behavior have a single canonical entrypoint in this repo.
```

If a repo also has a `GEMINI.md`, either remove it after migrating valid rules
into `AGENTS.md` (preferred, since native Gemini tooling gives `GEMINI.md`
precedence over `AGENTS.md`) or normalize it to the same `@AGENTS.md` stub.

## README.md Addition

Add a short note near the top:

```markdown
> For agent-oriented commands, repo rules, and deeper project docs, see
> [AGENTS.md](./AGENTS.md).
```

## docs/quality/gates.md Template

````markdown
# Quality Gates

## Required Commands

```bash
<pre-commit command>
<test command>
<type-check command>
```

## Active Type Gate

- <ty | pyright | mypy>
- Why it is the active gate in this repo

## Common Failures

- <failure mode> -> <how to avoid it or which wrapper/check catches it>
- <failure mode> -> <how to avoid it or which wrapper/check catches it>

## CI Notes

- <job name> verifies <scope>
- <job name> verifies <scope>
````

## docs/architecture/overview.md Template

```markdown
# Architecture Overview

## Main Components

- `<component>` - <responsibility>
- `<component>` - <responsibility>

## Boundaries

- `<boundary>` must not depend on `<boundary>`
- `<boundary>` owns `<data or behavior>`

## Main Flows

1. <request or job flow>
2. <request or job flow>

## Useful Code References

- `<path>` - <why it matters>
- `<path>` - <why it matters>
```
