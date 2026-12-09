# Generate And Canonicalize Playbook

Command-heavy discovery, canonicalization, and unhobbling audit procedures. For
model observations and anti-pattern replacements, read
[model guidance](model-guidance.md).

## Discovery Commands

Inspect actual repo files and execution paths before editing anything:

```bash
pwd
rg --files -g 'README.md' -g 'AGENTS.md' -g 'CLAUDE.md' -g 'GEMINI.md' -g 'docs/**' | sort
rg --files -g 'package.json' -g 'pyproject.toml' -g 'go.mod' -g 'Cargo.toml' -g '*.tf' | sort
rg --files -g '.pre-commit-config.*' -g '.github/workflows/**' -g 'Makefile' -g 'justfile' -g '.local-ci.toml' -g '.bin/**' -g 'scripts/**' | sort
rg -n "ty|pyright|mypy|ruff|eslint|prettier|djlint|pytest|vitest|jest|playwright|terraform|uv run|poetry run|pip install|pnpm|yarn" \
  pyproject.toml package.json .pre-commit-config.yaml .pre-commit-config.yml .local-ci.toml .github/workflows Makefile justfile scripts docs 2>/dev/null
```

Listing paths is not a requirement to read every file; read entrypoints and only
the topic docs relevant to the requested scope.

### Verify Execution Paths & Type Gate

Confirm directly from source, config, CI, and `--help` (never guess):

- Package manager, runtime, and wrapper scripts (`.bin/*`, `make`, `just`,
  `local-ci`, `scripts/*`).
- Test suites—and before writing any safe-action auto-run permission, verify
  whether the suite uses disposable local fixtures with no staging/prod access,
  live writes, or paid calls.
- Pre-commit hooks, CI job names, and deployment/release boundaries.
- For Python repos, detect the active type gate in order unless repo docs/CI
  explicitly differ: `ty`, then `pyright`, then `mypy`. Treat `ty` as mandatory
  when configured via `pyproject.toml`, `ty.toml`, `.bin/ty`, CI, or pre-commit.
- For frontend/UI/diagram repos, note any preview, screenshot, or visual-diff
  commands that let agents inspect rendered outputs directly.

## Generate Workflow Details

1. **Choose the smallest useful footprint:**
   - Small repo: `README.md`, short `AGENTS.md` (aim for ~1 screen), `CLAUDE.md`.
   - Service/app repo: add focused `docs/architecture/overview.md`,
     `docs/quality/gates.md`, and `docs/runbooks/development.md` only where
     stable detail warrants them.
   - Complex repo/monorepo: add per-domain topic docs and subdirectory
     `AGENTS.md` files only where rules genuinely diverge.
2. **Draft in the right layer:**
   - Preserve human-authored `README.md` content; add a pointer to `AGENTS.md`.
   - Put only non-obvious gotchas, verified commands, real invariants (with
     *when* and *why*), task routes, and completion/permission boundaries in
     `AGENTS.md`. Skip directory trees and generic prose.
   - Normalize `CLAUDE.md` to `@AGENTS.md` (and check any `GEMINI.md` per below).
   - Put deep architecture, gate details, runbooks, specs, and plans in topic
     docs linked by task route.
3. **Validate before finishing:** run the Final Verification Checklist below.

## Canonicalize Workflow Details

In monorepos, stay within the requested path and group by directory/scope; do
not expand into sibling checkouts. `--dry-run` proposes changes without edits.
An explicit canonicalize request authorizes docs edits within that path; ask
only for consequential ambiguity, conflicting policies, or scope expansion—not
for each file.

### 1. Audit Stale Commands & Drift

Check existing `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, and relevant
`docs/` against actual tooling and CI. Replace or remove:

- Obsolete package/runtime commands (`pip install -r`, `poetry run`, raw
  `python manage.py` or `pytest`, `yarn`/`npm` when `uv`, `.bin/*`, `just`, or
  `pnpm` is the repo standard).
- Retired local launch recipes, old CI job names, or outdated branch/release
  workflows.
- Broken relative links or references to deleted scripts and files.

### 2. Audit & Prune Legacy Model Scaffolding (Unhobbling Pass)

Scan agent-facing docs for patterns written for older models that now waste
tokens or conflict with user intent:

```bash
rg -ni "(IMPORTANT|CRITICAL|MUST|ALWAYS|NEVER|be extra careful|double[- ]check|think step by step|<brainstorm>|think tool|read all .* before|always delegate)" \
  AGENTS.md CLAUDE.md GEMINI.md docs/ 2>/dev/null
```

Review each hit carefully—do **not** blindly delete real safety boundaries.
Instead apply this triage:

- **Delete outright:**
  - Verification rituals ("double-check your work", mandatory re-lookups after
    writes, per-step/per-tool review loops).
  - Reasoning scaffolds (`<brainstorm>` tags, "think step by step", dedicated
    think-tool instructions).
  - Directory-tree dumps, file-by-file inventories, and stale append-only
    session/memory logs that duplicate what the agent can inspect directly.
  - Duplicated CLI/tool prose that already lives in `--help` or schemas, and
    verbose few-shot argument examples that narrow edge cases.
  - Generic encouragement, model personas, or model-comparison essays.
  - Automatic approval pauses for already-authorized, verified-safe local work.
- **Rewrite cleanly:**
  - Shouting boosters (`IMPORTANT:`, `CRITICAL:`, `MUST`) -> plain, direct rule
    stating **when** it applies and **why** (drop the booster if no real
    invariant backs it).
  - Blanket code-style bans ("never write comments", "always follow steps 1..N")
    -> **judgment cues** ("match surrounding style, naming, and comment
    density") or goal + completion criteria, keeping ordered steps only when
    ordering is a genuine invariant (e.g., migrations, releases).
  - Mandatory sub-agent org charts ("always spawn specialist X") -> optional
    guidance noting when context isolation or parallel slices actually help.
  - "Read all docs before any edit" -> task-routed links ("Use X when changing
    Y").
  - Long prose UI/layout rules -> point to reference visuals or render/inspect
    commands when available.
- **Preserve intact (never weaken):**
  - Tenant isolation, auth/privacy/secret boundaries, and security gates.
  - Mandatory type gates (`ty` first when configured), pre-commit, and CI gates.
  - Exact-SHA release evidence, migration rollout safety, and explicit human
    consent for pushes, deploys, external publication, or destructive actions.
  - Explicit interactive modes and user-requested checkpoints.

### 3. Split Oversized AGENTS.md Files

When `AGENTS.md` has grown into a handbook:

- Keep short repo purpose, verified commands, non-obvious gotchas, hard
  invariants (with *why*), task routes, and completion/permission boundaries in
  `AGENTS.md`.
- Relocate deep architecture to `docs/architecture/`, gate details and failure
  modes to `docs/quality/`, long runbooks to `docs/runbooks/`, and plans to
  `docs/plans/` (or existing repo equivalents).

### 4. Normalize Pointer Files (`CLAUDE.md` And `GEMINI.md`)

Merge any unique, still-valid rules from `CLAUDE.md` or `GEMINI.md` into
`AGENTS.md` or the appropriate topic doc first.

Check for symlinks (`[ -L CLAUDE.md ]`) before editing: if `CLAUDE.md` (or
`GEMINI.md`) is already a symlink to `AGENTS.md`, leave the symlink intact—do
not overwrite through the symlink (which would clobber `AGENTS.md`).

- **`CLAUDE.md`:** if it is a regular file, normalize to the minimal `@AGENTS.md` stub:

  ```markdown
  @AGENTS.md

  ---

  ## Notes

  This `CLAUDE.md` intentionally sources `AGENTS.md` so that requirements,
  commands, and agent behavior have a single canonical entrypoint in this repo.
  ```

- **`GEMINI.md` (if present):** native Gemini tooling gives `GEMINI.md`
  precedence over `AGENTS.md`, so a stale `GEMINI.md` silently shadows updates.
  If the repo does not need a separate `GEMINI.md`, remove it after migrating
  valid rules to `AGENTS.md`; if the repo intentionally keeps `GEMINI.md`,
  normalize it to the same minimal `@AGENTS.md` pointer with zero unique rules.

### 5. Report Missing Harness Upgrades (Out-Of-Scope Follow-Ups)

When docs alone are not enough, list concise follow-ups (do not modify product
code or tooling unless requested):

- Wrap fragile multi-step commands in a self-describing CLI/wrapper with strict
  flags and bounded output (write verbose logs to files rather than stdout).
- Convert repeated lint/architecture mistakes into CI or pre-commit checks.
- Add fast local behavioral checks for deterministic agent invariants (or
  outcome checks for complex workflows) if the repo owns an agent harness.
- For unattended agent repos, add a problem-reporting tool/channel for broken
  credentials, missing files, or silent tool failures, and verify time/token
  budgets are visible and not undersized.

## Final Verification Checklist

Before reporting completion, verify:

- Every documented command, wrapper, and relative doc link exists and matches
  current config/CI.
- `AGENTS.md` is lean, task-routed, and free of folder dumps, boosters, rituals,
  reasoning scaffolds, and conflicting blanket bans.
- `CLAUDE.md` (and any `GEMINI.md`) carries no unique rules.
- Required safety, tenant, type, and release gates remain explicit and intact.
- Any safe-action auto-run permission was verified for local isolation, no
  production access, and no paid/live writes.
- Unexecuted commands (deploys, migrations, live writes) are labeled as
  documented-only; no live writes or commits were run merely to verify docs.

## Optional Diagram Guidance

Diagrams are optional—add them only when they clarify boundaries or flows better
than prose and code references. Keep them compact, place deep diagrams in
`docs/architecture/` rather than `AGENTS.md`, and use ASCII or repo-native
Mermaid as appropriate.
