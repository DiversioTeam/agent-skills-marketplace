---
name: repo-docs-generator
description: "Create, refresh, and unhobble AGENTS.md, README.md, CLAUDE.md/GEMINI.md pointers, and repo workflow docs."
allowed-tools: Bash Read Edit Write Grep Glob
argument-hint: "[path] (e.g., /path/to/repo or . for current directory)"
---

# Repository Documentation Generator

Build and maintain repository docs as a lean engineering harness for modern
frontier agents—not a prose dump or an archive of old model workarounds.

Read [model guidance](references/model-guidance.md) when creating or revising
agent instructions. It tracks source-dated guidance across Anthropic (Dec 2026),
Google/DeepMind (Sep–Nov 2026), and OpenAI (Feb & Sep 2026). Keep generated
shared docs model-neutral, and never relax safety or quality gates because newer
models are more capable.

## When To Use

- Creating missing agent-facing docs for a repository (`/repo-docs:generate`).
- Refreshing stale commands, shrinking an overgrown `AGENTS.md`, or pruning
  legacy model scaffolding across a repo (`/repo-docs:canonicalize`).
- Normalizing `CLAUDE.md` (and any `GEMINI.md`) so `AGENTS.md` is the single
  canonical entrypoint.

## Layered Model & Footprint

Choose the smallest layout the repo genuinely needs:

- **`README.md`** — human-first quickstart and orientation; preserve existing
  content and add a short pointer to `AGENTS.md`.
- **`AGENTS.md`** — canonical agent entrypoint: brief repo purpose, verified
  commands, non-obvious gotchas, hard invariants (with *when* and *why*), task
  routes to deeper docs, and verified completion/permission boundaries. Small
  repos should fit roughly on one screen; do not treat length as completeness.
- **`CLAUDE.md` (and `GEMINI.md` if present)** — zero unique rules. Keep
  `CLAUDE.md` as a minimal `@AGENTS.md` stub. Because native Gemini tooling gives
  `GEMINI.md` precedence over `AGENTS.md`, either remove redundant `GEMINI.md`
  after merging valid rules into `AGENTS.md` or normalize it to `@AGENTS.md`.
- **`docs/` (or existing repo equivalent)** — add focused topic docs
  (`architecture/`, `quality/`, `runbooks/`, `specs/`, `plans/`) only when
  stable detail warrants them. Respect existing doc hierarchies instead of
  renaming them. Add subdirectory `AGENTS.md` files only where scope genuinely
  diverges.
- **Tooling & CI** — prefer mechanical enforcement (linters, wrappers, CI) over
  repeating prose rules; report needed tooling upgrades as follow-ups unless
  code/tooling changes were requested.

## Modes

Load [the playbook](references/generate-and-canonicalize-playbook.md) for
discovery commands, grep audits, and detailed steps; load
[templates](references/templates.md) only when drafting new files.

### Generate (`/repo-docs:generate [path]`)

1. Inspect existing docs, manifests, wrappers, CI, pre-commit, and test
   commands directly—never guess. For Python repos, detect the active type gate
   in order: `ty`, then `pyright`, then `mypy` (unless repo docs/CI differ);
   treat `ty` as mandatory when configured.
2. Pick the smallest footprint (tiny: `README.md` + `AGENTS.md` + `CLAUDE.md`;
   service/app or monorepo: add only warranted topic docs).
3. Write concise, task-routed docs in the right layer, using judgment cues over
   blanket style bans. For UI/frontend/diagram repos, link any visual preview or
   screenshot checks.
4. Verify all documented commands, relative links, and adjacent consistency, and
   report any mechanical-enforcement follow-ups.

### Canonicalize (`/repo-docs:canonicalize [path] [--dry-run]`)

1. Inspect actual repo tooling and CI before editing. Stay within the requested
   path; `--dry-run` proposes changes without edits. An explicit canonicalize
   request authorizes doc edits within that path—continue through verification
   without per-file approval, asking only for consequential ambiguity,
   conflicting policies, or scope expansion.
2. Replace stale commands, wrappers, CI job names, and broken links with
   verified current behavior.
3. **Run the unhobbling pass** (see playbook and model guidance):
   - Prune verification rituals ("double-check every step", redundant lookups),
     per-step review loops, reasoning scaffolds (`<brainstorm>`, "think step by
     step"), directory-tree dumps, stale append-only memory logs, duplicated
     CLI/tool prose with brittle few-shot examples, generic encouragement, and
     automatic pauses for verified-safe local work.
   - Rewrite shouting boosters (`IMPORTANT`/`CRITICAL`/`MUST`), blanket
     code-style bans, mandatory reading stacks, and mandatory sub-agent org
     charts into plain *when/why* invariants, judgment cues, task routes, and
     optional context-driven delegation.
4. Relocate deep essays, runbooks, and plans out of `AGENTS.md` into focused
   topic docs, and normalize `CLAUDE.md` (and any `GEMINI.md`).
5. Preserve all real invariants intact: tenant isolation, privacy/secrets,
   active type/lint/CI gates, exact-SHA release evidence, migration rollout
   safety, and explicit consent for pushes, deploys, or destructive actions.

## Non-Negotiable Boundaries

- **Verify before documenting:** read existing docs and config before writing;
  never invent commands, flags, or tech-stack claims.
- **No live side effects to prove docs:** document commands from source,
  config, and `--help`—do not run deploys, migrations, paid calls, or remote
  writes. Add a safe-action auto-run permission only after verifying the named
  suite uses isolated local fixtures with no staging/prod access, live writes,
  or paid calls.
- **Complete cleanly:** finish the requested docs, verify links/commands and
  cross-file consistency, label unexecuted commands honestly, and report
  blockers. Do not commit, push, publish, or deploy unless authorized.

## Output Shape

```text
## Documentation Updated

Repository: /path/to/repo
Harness shape: [small | medium | complex]

Files updated:
- AGENTS.md - [created/updated/trimmed]
- README.md - [created/updated/preserved]
- CLAUDE.md - [normalized]
- GEMINI.md - [removed/normalized/not present]
- docs/... - [created/updated as needed]

Harness upgrades:
- [verified commands and quality gates updated]
- [task routes and topic docs added or relocated]

Scaffolding pruned:
- [obsolete rules, boosters, rituals, folder dumps, or stale pointers removed]

Open follow-ups:
- [optional mechanical enforcement, behavioral checks, or missing docs]
```

## References

Load only what the task needs:

- `references/model-guidance.md` — source-dated cross-lab guidance (Anthropic,
  Google/DeepMind, OpenAI), anti-pattern pruning table, permissions, completion.
- `references/harness-principles.md` — layered design, unhobbling heuristics,
  mechanical enforcement, and review questions.
- `references/generate-and-canonicalize-playbook.md` — discovery commands,
  unhobbling grep audit, pointer normalization, and final checklist.
- `references/templates.md` — lean templates for `AGENTS.md`, `CLAUDE.md`,
  `README.md`, and topic docs.
