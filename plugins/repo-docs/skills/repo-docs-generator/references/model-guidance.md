# Model-Aware Instructions

## Sources And Limits

- Anthropic / Lance Martin, December 8, 2026:
  [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/).
- Google DeepMind / Philipp Schmid, November 25, 2026:
  [How my context engineering changed for Gemini 4 Neon](https://www.philschmid.de/gemini-4-neon-context-engineering).
- Google Gemini API docs, November 2026:
  [What's new in Gemini 4 Neon](https://ai.google.dev/gemini-api/docs/whats-new-gemini-4-neon)
  and [What's new in Gemini 4 Carbon](https://ai.google.dev/gemini-api/docs/whats-new-gemini-4-carbon).
- OpenAI / Eric Provencher, September 11, 2026:
  [Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra).
- Google Developers / Taylor Mullen & Christian Gunderman, September 9, 2026:
  [The Anatomy of Harness Engineering: How to Evaluate, Iterate, and Guard AI Coding Agents](https://developers.googleblog.com/the-anatomy-of-harness-engineering-how-to-evaluate-iterate-and-guard-ai-coding-agents/).
- OpenAI, February 11, 2026:
  [Harness engineering](https://openai.com/index/harness-engineering/).

These sources inform repository instructions; they are not local benchmarks or
guarantees about every model or release. When asked for newer model behavior,
check current official guidance and record its publication date and URL. If
unavailable, label this as the last sourced guidance; do not invent capabilities,
model IDs, flags, or runtime detection, and do not infer the active model from a
model name mentioned in conversation.

## Cross-Lab Convergence (Frontier Models)

Guidance across Claude Opus 5/5.5 and Fable 5/5.2, Gemini 4 Neon and Carbon, and
GPT-6 Astra converges on the same shift: scaffolding added to work around older
models now wastes tokens, creates rule conflicts, or degrades accuracy.

- **Prune obsolete rules on purpose:** Keep persistent repo instructions short
  and grounded in real gotchas, non-standard commands, invariants, and boundaries
  the agent cannot infer by reading code. Delete directory-tree tours, prose
  essays, and append-only memory logs that drift out of date.
- **State goals and judgment cues instead of rigid bans:** Blanket negative rules
  (for example, "never write comments") collide with later user requests. Frontier
  models spend extra thinking tokens reconciling contradictions and may obey the
  stale rule over the user. Keep strict rules only for true invariants, and state
  when they apply and why.
- **Verify finished work once, not via rituals:** Modern models check their work
  natively. Replace "double-check everything", mandatory re-lookups, and
  per-step reviewer loops with a single completion check against clear criteria
  (returning specific failures with bounded retries).
- **Drop reasoning scaffolds and shouting boosters:** Do not script thinking with
  `<brainstorm>` tags, "think step by step", or dedicated think tools, and do not
  rely on `IMPORTANT`/`MUST`/`CRITICAL`/"be extra careful" boosters. Effort and
  thinking depth belong in harness/API controls (`effort`, `thinking_level`), not
  uncalibrated prompt shouting.
- **Keep tool and script rules in one place:** Prefer general, composable tools
  and repo wrappers with clear flags, schemas, and direct error messages over
  overlapping single-purpose tools, duplicated prose rules, or brittle few-shot
  argument examples. Keep command outputs bounded.
- **Route context on demand:** Use short, narrow skill descriptions and
  task-routed doc links instead of mandatory whole-repo reading stacks.
- **Make delegation optional and context-driven:** Avoid fixed org-chart
  sub-agent teams or mandatory delegation; let the agent divide work when context
  isolation or parallel independent slices justify it.

## Source-Specific Observations

- **Anthropic (Dec 8, 2026 — Opus 5/5.5, Fable 5/5.2):**
  - Claude Code removed over 80% of its system prompt for Opus 5 / Fable 5 with
    no coding-eval loss, shifting fixed rules into context-sensitive cues (e.g.,
    matching surrounding comment density, naming, and idiom).
  - On Anthropic's support-desk benchmark, verification rituals raised cost ~23%,
    per-tool-call reviewers ~89%, mandatory specialist delegation ~55%, and an
    "extra careful" booster ~11%, all without accuracy gains.
  - Asking Opus 5.5 to write out its reasoning can cause refusals.
  - Expose real time and token budgets when limits apply; undersized budgets
    cause early stopping, and unseen timeouts prevent pacing. In unattended
    harnesses, give the agent a problem-reporting mechanism for broken
    credentials, missing files, or silent tool failures.
- **Google / DeepMind (Sep–Nov 2026 — Gemini 4 Neon & Carbon):**
  - Schmid (Nov 25, 2026) found that conflicting ban lists make Gemini 4 Neon
    burn thinking tokens reconciling rules and often defer to the older rule;
    few-shot tool examples narrow edge-case handling and cause copied invalid
    arguments. Writing each rule once in a clear CLI/tool interface keeps Neon
    disciplined across long sessions.
  - For UI, layout, diagram, or motion work, reference screenshots/recordings and
    requiring the agent to render and visually inspect its actual output catch
    bugs text logs miss.
  - Both Neon and Carbon share a 1M unified context window (input + thinking +
    output) with `thinking_level` (`low`/`medium`/`high`, plus `xhigh` on Neon),
    automatic implicit prefix caching (keep static instructions first), and
    ignored legacy sampling params (`temperature`/`top_p`/`top_k`). For long
    multi-phase tasks, explicit handoff notes between phases beat early
    compaction.
  - Native Gemini tooling reads `GEMINI.md` with precedence over `AGENTS.md` if
    both exist; stale `GEMINI.md` files silently override `AGENTS.md`.
  - Google Developers (Sep 9, 2026) recommends pairing macro benchmarks with
    fast behavioral checks for deterministic invariants (e.g., running a
    validator) and flexible outcome checks for complex tasks rather than
    asserting rigid tool sequences.
- **OpenAI (Feb & Sep 2026 — GPT-6 Astra):**
  - Long skill descriptions consume shared context and may be truncated by Codex;
    overlapping or emphatic triggers load conflicting skills.
  - Detailed itineraries and mandatory whole-repo reading overconstrain Astra;
    it may also stop at a first draft or hesitate at inherited approval
    checkpoints unless completion criteria and verified safe-action permissions
    are explicit.

## Anti-Patterns To Prune During Canonicalization

| Outdated pattern | Why it hurts frontier models | Replacement |
|---|---|---|
| Verification rituals ("double-check every edit", mandatory re-lookups) | Burns tokens (~23% cost in Anthropic's benchmark) with no accuracy gain | Clear completion criteria and actual test/lint gates |
| Per-step / per-tool review loops | High overhead (~89% cost); breaks momentum | Single final verification pass on finished work with bounded retries |
| Reasoning scaffolds (`<brainstorm>`, "think step by step", think tools) | Conflicts with built-in thinking; can trigger refusals on Opus 5.5 | Remove; rely on model thinking / harness `effort` or `thinking_level` |
| Shouting boosters (`IMPORTANT`, `CRITICAL`, `MUST`, "be extra careful") | Uncalibrated effort signal (~11% cost); dulls real boundaries | Plain direct rules; explain *when* and *why* invariants apply |
| Blanket code-style bans ("never add comments", fixed 8-step checklists) | Collides with user requests; wastes Neon thinking tokens reconciling conflicts | Judgment cues ("match surrounding style, naming, and comment density") |
| Directory trees & file inventories in `AGENTS.md` | Immediately stale; duplicates what agents read directly | Short repo summary + non-obvious gotchas and task-routed doc links |
| Duplicated CLI/tool rules & long few-shot usage examples | Bloats context; few-shot examples cause malformed edge-case calls | Document wrappers once with clear flags/help text; keep outputs bounded |
| Mandatory sub-agent org charts ("always delegate X to specialist Y") | Duplicate lookups (~55% cost); worse than a single agent with skills | Note when delegation helps (context isolation / parallel slices); keep optional |
| Hidden or undersized token/time caps in harness docs | Causes premature stopping or wasted work before timeout | State real timeouts/budgets and whether to finish fast or use the budget |
| Diverging `CLAUDE.md` or `GEMINI.md` files | Splits truth; `GEMINI.md` overrides `AGENTS.md` in native Gemini tooling | Canonicalize into `AGENTS.md`; keep `CLAUDE.md` as `@AGENTS.md` and remove or normalize `GEMINI.md` |

## Writing Shared Repository Docs

Keep operational contracts model-neutral. Describe the goal, relevant source,
required evidence, and authority; omit generic encouragement, model personas,
and model-comparison essays in generated `AGENTS.md` files.

Prefer task routes:

```markdown
- Use docs/architecture/overview.md when changing service boundaries.
- Use docs/database.md for schema changes and migration rollout.
- Use docs/deployment.md only when preparing an authorized deployment.
```

Do not replace this with "read all three before every edit". Directory-scoped
`AGENTS.md` rules still apply. A small docs fix does not need application tests
unless the repository's actual gates require them. For code changes, preserve
required tests, type gates, and security checks; reuse valid results for the
same code/configuration/environment rather than rerunning merely for a new
review phase. Changed inputs or required wider gates require fresh evidence.

For repositories with UI, frontend, or diagram outputs, point to any visual
verification commands or reference assets so agents can render and inspect actual
outputs instead of relying on prose style rules alone.

Permission language must be backed by the repository, not model confidence.
Only after verifying the named suite uses disposable fixtures, has no production
access, and needs no paid/live writes, a generated rule can say:

```markdown
For the requested change, run <verified local test command>, fix related
failures, and rerun affected checks without asking at each step. Stop for
missing credentials, unsafe side effects, or decisions outside this scope.
```

Replace the placeholder with a verified command; do not paste the safety claim
into repositories whose tests reach staging, production, billing, or shared data.
Local inspection is not permission to publish CI statuses or start validation.
An implementation request may authorize verified safe local checks; a status,
review-only, plan-only, or dry-run request retains its narrower contract.

## Completion And Decision Boundaries

Define completion in terms of the requested outcome: implementation or docs,
applicable verification, fixes for failures caused by the change, and an honest
report of what remains blocked. Do not require a pause after the first draft
unless review at that point is part of the requested workflow.

Ask about consequential unknowns: target environment, ambiguous repository or
scope, data replacement, conflicting policy, external publication, or cost.
Infer ordinary file names and discoverable commands instead of making the user
supply them. Preserve explicit interactive modes and user-requested checkpoints.
Never relax tenant isolation, privacy, irreversible-action consent, exact-SHA
release evidence, or mandatory repository gates because a model is described
as more capable or aligned.

## Review Generated Instructions

- Does each description activate only for its actual workflow?
- Can the agent pick the right reference without loading unrelated docs?
- Is every kept rule a real invariant, ordering dependency, or output contract
  with its *when* and *why* stated—not a blanket ban or booster?
- Have verification rituals, reasoning scaffolds, directory dumps, duplicated tool
  prose, and mandatory sub-agent mandates been pruned?
- Are `CLAUDE.md` (and any `GEMINI.md`) free of diverging rules?
- Are safe actions and completion boundaries verified and explicit?
- Are model-specific claims dated and attributed, with uncertain facts labeled?
- Do templates, wrappers, and command behavior agree with the new instructions?
