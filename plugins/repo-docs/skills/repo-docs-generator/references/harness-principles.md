# Harness Principles

This file extends `SKILL.md` with the design rules behind the `repo-docs` skill.

Primary sources:

- Anthropic / Lance Martin, December 8, 2026:
  https://claude.dev/blog/unhobbling-agent-harnesses/
- Google DeepMind / Philipp Schmid, November 25, 2026:
  https://www.philschmid.de/gemini-4-neon-context-engineering
- OpenAI / Eric Provencher, September 11, 2026:
  https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra
- Google Developers / Taylor Mullen & Christian Gunderman, September 9, 2026:
  https://developers.googleblog.com/the-anatomy-of-harness-engineering-how-to-evaluate-iterate-and-guard-ai-coding-agents/
- OpenAI, February 11, 2026:
  https://openai.com/index/harness-engineering/

Use [model guidance](model-guidance.md) for attributed observations, anti-pattern
replacements, and model-neutral authoring rules.

## Layered Model

Optimize repository documentation for execution speed and durability, not
literary completeness:

1. `README.md` — human-first orientation, quickstart, and pointer to `AGENTS.md`.
2. `AGENTS.md` — canonical agent entrypoint: short routing map with verified
   commands, real gotchas, invariants (with *when* and *why*), and doc routes.
3. Pointer files (`CLAUDE.md`, and `GEMINI.md` if present) — zero unique rules;
   source `AGENTS.md` so no tool silently overrides the canonical instructions.
4. Topic docs (`docs/` or repo equivalent) — versioned repo-local detail for
   architecture, quality gates, runbooks, specs, and plans loaded on demand.
5. Tooling & CI — mechanical enforcement for the highest-cost invariants.

## Build To Delete (Unhobbling Principle)

The right amount of harness structure shifts with each model generation. Rules
and rituals added to work around older model flaws become dead weight—or active
conflicts—on frontier models. Treat canonicalization as both **updating stale
facts** and **pruning obsolete scaffolding**:

- Remove rules that repeat what agents can inspect directly in the repo (folder
  trees, file inventories, obvious stack tours).
- Remove conflicting blanket bans and replace style preferences with judgment
  cues (for example, matching surrounding code style, naming, and comment
  density).
- Keep strict rules only for genuine invariants, ordering dependencies, or
  safety/contract boundaries—and state *when* each rule applies and *why*.
- State tool and wrapper rules once in clear CLI flags, help text, or schemas
  instead of repeating them in prose with brittle few-shot examples.

## AGENTS.md Rules

`AGENTS.md` is a navigation map and gotcha index, not the whole handbook. Small
repos should fit roughly on one screen.

Prefer these sections (omit any that add no real signal):

- What this repo is (one short paragraph)
- Verified commands (wrappers, tests, linters, type checks)
- Non-negotiable invariants & gotchas (with *when* and *why*)
- Task routes to deeper docs (loaded only when working on that area)
- Completion & verified safe-action boundaries

Avoid these anti-patterns:

- Directory trees, file-by-file inventories, or append-only "lessons" logs
- Architecture essays, long runbooks, or plans duplicated from `docs/`
- Mandatory whole-repo reading stacks unrelated to the requested change
- Verification rituals ("double-check every step", redundant re-lookups) or
  per-step review loops instead of a single completion check
- Reasoning scaffolds (`<brainstorm>`, "think step by step", think tools)
- Shouting boosters (`IMPORTANT`, `CRITICAL`, `MUST`, "be extra careful")
- Blanket code-style bans or fixed step itineraries where order does not matter
- Duplicated CLI/tool rules and verbose few-shot argument examples
- Mandatory sub-agent org charts or forced delegation
- Automatic approval pauses for already-authorized, verified-safe local work
- Hidden or undersized time/token budgets in unattended harness docs
- Model-specific claims presented as universal permissions

## Topic Doc Heuristics

Create focused docs only when there is enough stable detail to justify them:

- `docs/architecture/` — system boundaries, request/data flows, ownership seams.
- `docs/quality/` — pre-commit, CI, active type gate, test strategy, wrappers,
  recurring failure modes.
- `docs/runbooks/` — local setup, release/deploy checklists, debugging.
- `docs/specs/` & `docs/plans/` — behavior specs, migrations, staged rollouts.

Respect existing repo conventions (`design/`, `adr/`, `runbooks/`) instead of
renaming them for uniformity.

## Mechanical Enforcement & Verification

If a rule matters enough to repeat, it matters enough to encode:

1. Tooling, pre-commit, or CI check (with clear failure messages).
2. Self-describing wrapper command (strict flags, bounded output).
3. Focused topic doc linked by task route from `AGENTS.md`.
4. Free-form prose only when the above are not practical yet.

Match verification to task type:

- **Deterministic invariants** (linters, type gates, required commands,
  canonical links): check directly via fast local checks or behavioral assertions.
- **Complex or open-ended work:** verify outcomes against completion criteria
  instead of prescribing a rigid tool-call sequence.
- **Visual / UI / diagram repos:** link to rendering/preview commands or
  reference screenshots so agents visually inspect rendered output instead of
  relying on prose CSS/layout rules.
- **Unattended / CI agents:** recommend a problem-reporting path for broken
  credentials, missing files, or silent tool failures so harness gaps surface.

## Review Questions

Before finishing a generate or canonicalize pass, ask:

- Can a new agent find the right command and active gates in under 30 seconds?
- Does `AGENTS.md` contain only non-obvious gotchas, verified commands, real
  invariants (with *why*), and task routes?
- Did we prune legacy scaffolding (boosters, rituals, rigid bans, folder dumps,
  duplicated tool prose, mandatory delegation) without weakening real gates?
- Are `CLAUDE.md` and any `GEMINI.md` free of unique or stale rules?
- Did we reduce future guesswork and context clutter, or just generate more text?
