# Plugin Catalog

This is the canonical inventory for marketplace plugins, their skill paths, and
their slash commands. Update it when a plugin is added, removed, renamed, or
when command files change.

## Review And Workflow

- `agent-session` (pi package)
  - Purpose: blocks Pi's `gh pr create` and PR body edits in DiversioTeam repos
    without an agent session transcript link or a `No agent session: <reason>`
    line, using the `agent-session` skill's hook script.
  - Pi install: `pi install git:github.com/DiversioTeam/agent-skills-marketplace`
  - Package path: `pi-packages/agent-session`
- `rex-agents` (plugin + pi package)
  - Purpose: cross-harness peer discovery, zero-interruption transcript peeking,
    collision-free two-way messaging, parallel multi-harness fan-out, and
    subagent orchestration across Claude Code, Codex, Antigravity CLI, Pi,
    OpenCode, and Aider inside Rex (`@diversio/rex-agents` CLI + Pi session
    registry extension).
  - Claude install: `claude plugin install rex-agents@diversiotech`
  - Pi install: `pi install git:github.com/DiversioTeam/agent-skills-marketplace`
  - Skill path: `plugins/rex-agents/skills/rex-agents`
  - Package path: `pi-packages/rex-agents`
  - Slash commands: `/rex-agents:rex-agents`
- `ci-status` (pi package)
  - Purpose: pi-native CI status extension with GitHub Actions and CircleCI
    status discovery, auto-watch after pushes, widget/status rendering,
    notifications, CI-provider/workflow-cycle TUI job details, failed-job reruns,
    guided fix prompts, and log access. Command/tool log queries refresh checkout scope,
    require an unambiguous job, and verify repository/run/commit identity.
    CircleCI uses actual v1.1 step console output, not metadata-as-logs; unavailable
    output is an error. Published local-ci commit statuses remain visible without
    being treated as Actions jobs. Explicit `local-ci:<run-id>[:<step-id>]` log
    queries use native read-only inspection, never run/resume/publish. Runner
    events label v1 publication receipts as historical acknowledgements or
    unknown, without promoting them to current CI status or complete publication.
    Missing local-ci aggregate publication is unknown in configured checkouts. See the
    package README for provenance, API, and buffering limits.
  - Pi install from repo checkout: `pi install "$PWD/pi-packages/ci-status"`
  - Package path: `pi-packages/ci-status`
  - Extension path: `pi-packages/ci-status/extensions/ci-status`
  - Slash commands: `/ci`, `/ci-detail`, `/ci-logs`, `/ci-refresh`,
    `/ci-watch`, `/ci-unwatch`, `/ci-clear`
  - Shortcut: `Ctrl+Shift+.` opens `/ci-detail` by default; override with
    `PI_CI_DETAIL_SHORTCUT`.
  - LLM tools: `get_ci_status`, `ci_fetch_job_logs`
  - Environment: uses `gh` CLI for GitHub; set `CIRCLECI_TOKEN` for CircleCI
    enrichment.
- `dev-workflow` (pi package)
  - Purpose: pi-native daily developer workflow with TypeScript extension
    commands, stable workflow prompt codes, XDG/project prompt config,
    interactive TUI help panel, CI analysis, local-ci-aware ship/release
    prompts, PR review feedback handling, local skills, optional pi-subagents
    chain, and default seeded cmux split launching for subagent-style workflow
    prompts when Pi runs inside cmux.
  - Pi install from repo checkout:
    `pi install "$PWD/pi-packages/dev-workflow"`
  - Package path: `pi-packages/dev-workflow`
  - Extension path:
    `pi-packages/dev-workflow/extensions/dev-workflow`
  - Skill paths: `pi-packages/dev-workflow/skills/dev-workflow`,
    `pi-packages/dev-workflow/skills/ci`
  - Chain path: `pi-packages/dev-workflow/agents/workflow-pipeline.chain.md`
  - Slash commands: `/workflow:plan`, `/workflow:self`, `/workflow:standards`,
    `/workflow:ci`, `/workflow:docs`, `/workflow:ship`,
    `/workflow:pr-review-comments`, `/workflow:release-prs`,
    `/workflow:context`, `/workflow:handoff`, `/workflow:onboard`,
    `/workflow:scout`, `/workflow:oracle`, `/workflow:reviewer`,
    `/workflow:parallel`, `/workflow:help`, `/workflow:flow`, `/workflow:run`,
    `/workflow:prompts`
  - Prompt config: core `workflow.*` prompt codes can be overridden from
    `<git-root>/.pi/dev-workflow/prompts.json` or
    `${XDG_CONFIG_HOME:-~/.config}/pi/dev-workflow/prompts.json`; custom prompts
    use `project.*` or `user.*` codes and can run via `/workflow:run <code>`.
    `/workflow:prompts` opens a native TUI Prompt Studio with field-based forms,
    early validation, confirmed deletion/restoration, and a multi-line prompt
    editor so users do not hand-write JSON.
  - TUI behavior: `/workflow:help` uses the user's configured
    `app.message.followUp` keybinding (default `Alt+Enter`, often
    `Option+Enter` on macOS) to queue the selected prompt or edited prompt as a
    follow-up while pi is streaming.
  - cmux behavior: `/workflow:scout`, `/workflow:oracle`,
    `/workflow:reviewer`, and `/workflow:parallel` default to a seeded cmux
    split when Pi is inside cmux and the parent session is idle; otherwise they
    stay inline. `PI_WORKFLOW_CMUX_MODE=inline` disables this and
    `PI_WORKFLOW_CMUX_SPLIT_DIRECTION=down` changes split direction.
  - One-off local test from repo root:
    `pi --no-extensions -e ./pi-packages/dev-workflow`
  - Recommended companion package: `ci-status` for `/ci`, `/ci-detail`, and
    `/ci-logs`; workflow prompts fall back to `get_ci_status` /
    `ci_fetch_job_logs` only when the current harness exposes those tools.
    In Django4Lyfe backend releases, local-ci runs once per `releases/*`
    candidate inside the staging deploy helper and production reuses it by
    tree.
- `image-router` (pi package)
  - Purpose: routes image inputs through a vision-capable model when the
    active model cannot see images, including pasted screenshots, `@path`
    image references, and image-bearing tool results.
  - Pi install from repo checkout:
    `pi install "$PWD/pi-packages/image-router"`
  - Package path: `pi-packages/image-router`
  - Extension path: `pi-packages/image-router/extensions/image-router`
  - Behavior: per-model modes (`auto`, `ask`, `never`) and explicit destination
    selection. No cross-model/provider fallback; success history is display-only.
    Tool/RPC/extension input requires saved auto consent. Interactive input can
    grant one-time approval. Native active-model image handling is unchanged.
  - Upgrade: auto mode without an explicit destination now fails closed; select
    one through `/image-router`. Requests include images and prompt context.
  - Regression check (Node 24): `pnpm --config.verify-deps-before-run=false --dir pi-packages/image-router test`.
  - Configuration: `IMAGE_ROUTER_VISION_PROVIDER`,
    `IMAGE_ROUTER_VISION_MODEL`
  - One-off local test from repo root:
    `pi --no-extensions -e ./pi-packages/image-router`
- `oh-my-pi` (pi package)
  - Purpose: Pi-native cmux integration with native notifications, readable
    split-pane commands, and workspace-tab commands.
  - Pi install from repo checkout: `pi install "$PWD/pi-packages/oh-my-pi"`
  - Package path: `pi-packages/oh-my-pi`
  - Extension path: `pi-packages/oh-my-pi/extensions/oh-my-pi`
  - Canonical slash commands: `/omp-split-right`,
    `/omp-split-right-command`, `/omp-split-down`,
    `/omp-split-down-command`, `/omp-workspace`,
    `/omp-workspace-command`
  - Short aliases: `/ompv`, `/ompr`, `/omph`, `/omphr`, `/ompw`, `/ompwr`
  - Recommendation: prefer split-pane commands by default; use workspace tabs
    for stronger isolation or named long-lived lanes.
  - Launch behavior: split/workspace commands restore the current Pi session's
    PATH before running shell commands; fresh Pi lanes launch through the same
    underlying Node/Pi install as the current session so panes do not die from
    `command not found: pi` in stripped respawn environments. Mental model:
    Pi split commands open adjacent AI lanes; shell split commands open adjacent
    terminal-program lanes. Short successful shell commands still exit when
    done; long-running or interactive commands are the best fit for persistent
    helper lanes. `PI_CLI_PATH` can override the spawned Pi launcher when
    needed.
  - Relationship to `dev-workflow`: `oh-my-pi` is the explicit user-facing cmux
    command surface, while `dev-workflow` builds workflow-specific seeded child
    sessions and launches them through the same `@diversio/pi-cmux` shared
    primitives. The low-level cmux mechanics (shell hardening, split/workspace
    creation, notifications) live in `@diversio/pi-cmux` and are not
    duplicated across packages.
  - Environment: `PI_CMUX_NOTIFY_LEVEL`, `PI_CMUX_NOTIFY_THRESHOLD_MS`,
    `PI_CMUX_NOTIFY_DEBOUNCE_MS`, `PI_CMUX_NOTIFY_TITLE`
  - One-off local test from repo root:
    `pi --no-extensions -e ./pi-packages/oh-my-pi`
- `pi-timestamps` (pi package)
  - Purpose: adds subtle per-turn transcript timing rows so Pi sessions show
    exact timestamps, reply-start timing when available, timezone-aware
    absolute times, and a playful live status line for the newest turn.
  - Pi install from repo checkout:
    `pi install "$PWD/pi-packages/pi-timestamps"`
  - Package path: `pi-packages/pi-timestamps`
  - Extension path: `pi-packages/pi-timestamps/extensions/pi-timestamps`
  - Slash commands: `/timestamps`, `/timestamps visible`,
    `/timestamps hidden`, `/timestamps status`
  - Shortcut: `Ctrl+Shift+H` by default toggles timestamps on/off
  - Configuration: `PI_TIMESTAMPS_TIME_ZONE`,
    `PI_TIMESTAMPS_TOGGLE_SHORTCUT`, `PI_TIMESTAMPS_LIVE_RELATIVE`
  - One-off local test from repo root:
    `pi --no-extensions -e ./pi-packages/pi-timestamps`
- `pi-monitor` (pi package)
  - Purpose: approved, session-owned shell scripts whose bounded stdout events
    reach Pi at its next tool boundary or as an idle follow-up, without model polling.
  - Tools: `monitor`, `monitor_list`, `monitor_stop`.
  - Command: `/monitors`, `/monitors stop <id|all>`.
  - Approval: individual interactive/RPC confirmation, or an explicit
    `--monitor-allow-commands` launch flag. Unsandboxed; no automatic startup.
  - Pi install from repo checkout: `pi install "$PWD/pi-packages/pi-monitor"`.
  - Package path: `pi-packages/pi-monitor`.
  - Smoke test: `pi --no-extensions -e ./pi-packages/pi-monitor`.
  - Checks: `npm --prefix pi-packages/pi-monitor test` and
    `npm --prefix pi-packages/pi-monitor run test:pi` (requires Pi on PATH).
  - Compatibility: macOS/Linux, Node 24+, Pi 1.1.0 or newer. Older hosts fail
    closed at monitor startup because their idle check is unsafe during compaction.
  - Bounds, cleanup limitations, and live-model evidence:
    `pi-packages/pi-monitor/README.md` and `tests/VERIFICATION.md` inside that package.
- `skills-bridge` (pi package)
  - Purpose: selects marketplace roots through environment/config overrides
    or cwd ancestor discovery, then supplies `plugins/*/skills/` directories
    through `resources_discover`. Pi owns recursive loading, ignore rules,
    and skill boundaries. Starting outside a matching checkout needs an
    explicit root; the extension's own checkout is not an implicit fallback.
  - Pi install from repo checkout:
    `pi install "$PWD/pi-packages/skills-bridge"`
  - Package path: `pi-packages/skills-bridge`
  - Extension path:
    `pi-packages/skills-bridge/extensions/skills-bridge`
  - Discovery: three-tier resolution — `PI_SKILLS_PATH` env var,
    `~/.config/pi/skills-bridge.json` config file, cwd walk-up
    (repo-agnostic: checks for `plugins/` at each ancestor, plus
    `agent-skills-marketplace/plugins/` for the monolith submodule).
  - Skills bridged: `release-manager`, `monty-code-review`,
    `backend-atomic-commit`, `backend-pr-workflow`, `plan-directory`,
    `backend-ralph-plan`, `pr-description-writer`, `process-code-review`,
    `bruno-api`, `code-review-digest-writer`, `mixpanel-analytics`,
    `clickup-ticket`, `github-ticket`, `repo-docs-generator`,
    `visual-explainer`, `dependabot-remediation`, `terraform-atomic-commit`,
    `terraform-pr-workflow`, `login-cta-attribution-skill`,
    `monolith-review-orchestrator`, `frontend`, `cloud-agent-onboarding`,
    `browser-walkthrough-recording`, `agent-session` (24 total).
  - Context: Pi includes skill names, descriptions, and file locations at
    startup; full SKILL.md instructions load on demand.
- `monolith-review-orchestrator`
  - Purpose: monolith-local PR review harness with structured intake, exact
    changed-file scope, deterministic worktree reuse/bootstrap, backend and
    frontend specialist handoffs, persistent review context across passes,
    resolved-comment-aware reassessment, and narrow v1 posting boundaries.
  - Recent helper additions:
    - monolith PR support without a submodule path
    - external review/artifact and deterministic worktree roots
    - repair mode for dirty worker-owned deterministic worktrees
  - Claude install:
    `claude plugin install monolith-review-orchestrator@diversiotech`
  - Plugin README:
    `plugins/monolith-review-orchestrator/README.md`
  - Skill path:
    `plugins/monolith-review-orchestrator/skills/monolith-review-orchestrator`
  - Review quality: evidence-backed correctness and smallest-safe-fix guidance;
    every Python slice follows the target repo's pinned policy-root clarity guide or
    the bundled, source-pinned `references/code-clarity-best-practices.md`,
    including handoffs.
  - Worktree/intake reference:
    `plugins/monolith-review-orchestrator/skills/monolith-review-orchestrator/references/intake-and-worktree-protocol.md`
  - Review-context reference:
    `plugins/monolith-review-orchestrator/skills/monolith-review-orchestrator/references/review-context-protocol.md`
  - Helper explainer:
    `plugins/monolith-review-orchestrator/skills/monolith-review-orchestrator/references/workflow-helpers.md`
  - Helper scripts:
    `plugins/monolith-review-orchestrator/skills/monolith-review-orchestrator/scripts/`
  - GitHub thread helper:
    `plugins/monolith-review-orchestrator/skills/monolith-review-orchestrator/scripts/fetch_review_threads.py`
  - Scope note: requires a Diversio monolith checkout and is not a generic
    repo-agnostic review plugin.
  - Slash commands: `/monolith-review-orchestrator:review-prs`,
    `/monolith-review-orchestrator:reassess-prs`,
    `/monolith-review-orchestrator:post-review`
- `monty-code-review`
  - Purpose: exact-scope Django4Lyfe backend review with evidence-backed findings,
    tenant/contract safety, migration checks, and persistent JSON-first memory.
  - Claude install: `claude plugin install monty-code-review@diversiotech`
  - Skill path: `plugins/monty-code-review/skills/monty-code-review`
  - Memory helper:
    `plugins/monty-code-review/skills/monty-code-review/scripts/review_memory.py`
  - Memory protocol:
    `plugins/monty-code-review/skills/monty-code-review/references/review-memory-protocol.md`
  - Slash commands: `/monty-code-review:code-review`,
    `/monty-code-review:test-hardening`
- `backend-atomic-commit`
  - Purpose: backend pre-commit fixes and strict atomic commits aligned to repo-local commit hygiene, including `local-ci run --no-github` when the repo exposes local-ci.
  - Claude install: `claude plugin install backend-atomic-commit@diversiotech`
  - Skill path: `plugins/backend-atomic-commit/skills/backend-atomic-commit`
  - Slash commands: `/backend-atomic-commit:pre-commit`,
    `/backend-atomic-commit:atomic-commit`, `/backend-atomic-commit:commit`
- `backend-pr-workflow`
  - Purpose: backend PR workflow for GitHub stacked feature PRs and the
    dev → `releases/*` → master branch model (standalone and bottom feature PRs
    target dev, higher layers target their direct parent, local-ci runs once
    per `releases/*` candidate inside the validated staging deploy helper and
    production reuses it by tree, and PR merges never auto-deploy), GitHub
    issue linkage, Django migration safety, and downtime-safe schema changes.
  - Claude install: `claude plugin install backend-pr-workflow@diversiotech`
  - Skill path: `plugins/backend-pr-workflow/skills/backend-pr-workflow`
  - Slash commands: `/backend-pr-workflow:check-pr`
- `process-code-review`
  - Purpose: process findings from `monty-code-review`.
  - Claude install: `claude plugin install process-code-review@diversiotech`
  - Skill path: `plugins/process-code-review/skills/process-code-review`
  - Slash commands: `/process-code-review:process-review`
- `backend-release`
  - Purpose: Django4Lyfe releases with captured base/source/head SHAs, a
    `releases/*` candidate staged at its exact head, verified PR attribution
    (not timestamp cutoffs), one local-ci run per candidate reused by tree,
    production deploys whose tree equals the staged tree, date-based versions, exact-commit
    publication, and a `master → dev` sync after hotfixes only. A missing scope helper or ambiguous legacy
    inclusion blocks final notes rather than silently widening the release.
  - Claude install: `claude plugin install backend-release@diversiotech`
  - Skill path: `plugins/backend-release/skills/release-manager`
  - Slash commands: `/backend-release:check`, `/backend-release:create`,
    `/backend-release:publish`
- `dependabot-remediation`
  - Purpose: backend and frontend Dependabot triage, execution, and release
    closure.
  - Claude install:
    `claude plugin install dependabot-remediation@diversiotech`
  - Skill path:
    `plugins/dependabot-remediation/skills/dependabot-remediation`
  - Slash commands: `/dependabot-remediation:backend`,
    `/dependabot-remediation:frontend`
- `terraform`
  - Purpose: Terraform/Terragrunt atomic-commit and PR workflow checks.
  - Claude install: `claude plugin install terraform@diversiotech`
  - Skill paths: `plugins/terraform/skills/terraform-atomic-commit`,
    `plugins/terraform/skills/terraform-pr-workflow`
  - Slash commands: `/terraform:pre-commit`, `/terraform:atomic-commit`,
    `/terraform:check-pr`

- `usability-benchmark`
  - Purpose: make agents measure whether people can get their job done with
    what they build, not only whether tests pass. Write `USABILITY.md` first
    (people, jobs, opposites, empty and many, undo, two people at once), agree
    it with the human, try the real thing as a newcomer, and report an honest
    scoreboard within a stated time limit. Experimental and opt-in; trial
    results are in `references/trial-report.md`.
  - Claude install: `claude plugin install usability-benchmark@diversiotech`
  - Skill path: `plugins/usability-benchmark/skills/usability-benchmark`
  - Slash commands: `/usability-benchmark:benchmark`

## Documentation And Planning

- `agent-session`
  - Purpose: attach the redacted agent session transcript (developer prompts,
    replies, tool calls, subagents, agent-team teammates) to every
    DiversioTeam PR. Renders one script-free HTML page, redacts locally
    (Courage re-checks), lets the author review and drop turns, publishes to
    Internal Share through Cloudflare Access, and writes the PR body's
    `## Agent sessions` section. `share` is one command (render, publish,
    link, delete the superseded upload); names carry the covered HEAD.
    `agent-session check` (a shim on PATH, kept current by the plugin) is the
    per-repo local-ci step that fails when no published transcript covers HEAD.
    Transcripts are scoped to the PR's work: the worker that did it plus the
    lead's spawn, messages and prompts about it.
    Ships a Claude Code `PreToolUse` hook that
    blocks `gh pr create` and body edits without a link or a
    `No agent session: <reason>` declaration.
  - Claude install: `claude plugin install agent-session@diversiotech`
  - Skill path: `plugins/agent-session/skills/agent-session`
  - Slash command: `/agent-session:share`
  - Sessions read: Claude Code, Pi (the `agent-session` Pi package guards PR
    create and edit), and Codex (`install-codex-hook` adds the guard to Codex).

- `browser-walkthrough-recording`
  - Purpose: real browser walkthroughs with readable captions, highlights,
    close-ups, clean screenshots, transcripts, and compact H.264 MP4s.
    Requires safe demo data and full visual review; publishing is opt-in.
  - Claude install: `claude plugin install browser-walkthrough-recording@diversiotech`
  - Skill path: `plugins/browser-walkthrough-recording/skills/browser-walkthrough-recording`
  - Slash command: `/browser-walkthrough-recording:record`
  - Helpers: adaptable Playwright capture template and source-preserving MP4 encoder.

- `bruno-api`
  - Purpose: generate API docs from Bruno collections by tracing Django
    implementations.
  - Claude install: `claude plugin install bruno-api@diversiotech`
  - Skill path: `plugins/bruno-api/skills/bruno-api`
  - Slash commands: `/bruno-api:docs`
- `code-review-digest-writer`
  - Purpose: generate weekly code-review digest docs from PR comments.
  - Claude install:
    `claude plugin install code-review-digest-writer@diversiotech`
  - Skill path:
    `plugins/code-review-digest-writer/skills/code-review-digest-writer`
  - Slash commands: `/code-review-digest-writer:review-digest`
- `plan-directory`
  - Purpose: create structured plan directories and backend RALPH execution
    plans.
  - Claude install: `claude plugin install plan-directory@diversiotech`
  - Skill paths: `plugins/plan-directory/skills/plan-directory`,
    `plugins/plan-directory/skills/backend-ralph-plan`
  - Slash commands: `/plan-directory:plan`,
    `/plan-directory:backend-ralph-plan`, `/plan-directory:run`
- `pr-description-writer`
  - Purpose: reviewer-friendly PR descriptions with preferred tldraw offline
    visuals, editable sources and rendered exports, evidence-backed scope,
    and repo-local workflow context. Complex flows prefer staged animation with
    pause/step controls and static/reduced-motion alternatives; optional video
    captures make playback viewable on GitHub. Offers install/open or Mermaid
    fallback when tldraw offline is unavailable; no implicit asset publishing.
    Optional collapsible local setup section for PRs that need more than
    checkout and start (`--setup`); opt-in, placed on the top PR of a stack.
  - Claude install:
    `claude plugin install pr-description-writer@diversiotech`
  - Skill path:
    `plugins/pr-description-writer/skills/pr-description-writer`
  - Slash commands: `/pr-description-writer:write-pr`
- `repo-docs`
  - Purpose: generate, canonicalize, and unhobble repository harness docs.
  - Claude install: `claude plugin install repo-docs@diversiotech`
  - Skill path: `plugins/repo-docs/skills/repo-docs-generator`
  - Slash commands: `/repo-docs:generate`, `/repo-docs:canonicalize`
  - Source-dated cross-lab guidance (Anthropic Dec 2026, Google/DeepMind
    Sep–Nov 2026, OpenAI Feb & Sep 2026): short task routes, unhobbling pass
    to prune legacy scaffolding, `CLAUDE.md`/`GEMINI.md` pointer normalization,
    verified safe-action permissions, and completion boundaries; shared docs
    remain model-neutral. Canonicalize edits the requested path; `--dry-run`
    remains proposal-only.
- `visual-explainer`
  - Purpose: clear HTML explainers for plans, changes, diagrams, audits, and
    updates, with optional Diversio Internal Share publishing. Pages lead with
    the answer and next step, draw diagrams as inline SVG, and must pass
    `scripts/check_page.py` (the readable-page standard Courage also enforces)
    before they are published.
  - Claude install: `claude plugin install visual-explainer@diversiotech`
  - Skill path: `plugins/visual-explainer/skills/visual-explainer`
  - Slash commands: `/visual-explainer:explain`

## Operations And Implementation

- `cloud-agent-onboarding`
  - Purpose: make a repository work in hosted cloud coding agents (Claude Code
    on the web, Codex cloud): assessment, credentials and network secrets,
    environment setup scripts, SessionStart hooks and user-level fallbacks,
    repo skills, outputs people can open, gated publishing from sessions,
    cloud test ladder, people guides and change records. Source-dated platform
    facts, our default providers with alternatives for each, four anonymised
    case studies, and a raw-CDP browser helper for vendor UIs.
  - Claude install: `claude plugin install cloud-agent-onboarding@diversiotech`
  - Skill path: `plugins/cloud-agent-onboarding/skills/cloud-agent-onboarding`
  - Slash command: `/cloud-agent-onboarding:onboard`

- `clickup-ticket`
  - Purpose: legacy ClickUp ticket management during the GitHub migration.
  - Claude install: `claude plugin install clickup-ticket@diversiotech`
  - Skill path: `plugins/clickup-ticket/skills/clickup-ticket`
  - Slash commands: `/clickup-ticket:get-ticket`,
    `/clickup-ticket:list-tickets`, `/clickup-ticket:my-tickets`,
    `/clickup-ticket:create-ticket`, `/clickup-ticket:quick-ticket`,
    `/clickup-ticket:create-subtask`, `/clickup-ticket:add-to-backlog`,
    `/clickup-ticket:configure`, `/clickup-ticket:switch-org`,
    `/clickup-ticket:add-org`, `/clickup-ticket:list-spaces`,
    `/clickup-ticket:refresh-cache`
- `github-ticket`
  - Purpose: GitHub-native issue management with planning-hub routing, repo-local execution issues, and project-board defaults.
  - Claude install: `claude plugin install github-ticket@diversiotech`
  - Skill path: `plugins/github-ticket/skills/github-ticket`
  - Slash commands: `/github-ticket:configure`,
    `/github-ticket:get-issue`, `/github-ticket:list-issues`,
    `/github-ticket:my-issues`, `/github-ticket:create-issue`,
    `/github-ticket:quick-issue`, `/github-ticket:add-to-backlog`,
    `/github-ticket:create-linked-issue`, `/github-ticket:route`
- `mixpanel-analytics`
  - Purpose: implement and review Optimo Mixpanel tracking against the current
    backend operating guide and #3203 non-regression contract: identity lifecycle,
    tenant checks, named producers, post-commit delivery, privacy, and real caller
    tests. Rollout evidence remains owned by the live backend guide.
  - Claude install: `claude plugin install mixpanel-analytics@diversiotech`
  - Skill path: `plugins/mixpanel-analytics/skills/mixpanel-analytics`
  - Slash commands: `/mixpanel-analytics:implement`,
    `/mixpanel-analytics:review`
- `login-cta-attribution-skill`
  - Purpose: add CTA login attribution sources and related tests.
  - Claude install:
    `claude plugin install login-cta-attribution-skill@diversiotech`
  - Skill path:
    `plugins/login-cta-attribution-skill/skills/login-cta-attribution-skill`
  - Slash commands: `/login-cta-attribution-skill:implement`

## Frontend

- `frontend`
  - Purpose: digest-first frontend skill with repo classification, dynamic
    detection, and internal lane routing for review, API, testing, analytics,
    observability, CI/CD, planning, and commit workflows.
  - Claude install: `claude plugin install frontend@diversiotech`
  - Skill path: `plugins/frontend/skills/frontend`
  - References:
    `plugins/frontend/skills/frontend/references/digest-schema.md`,
    `plugins/frontend/skills/frontend/references/review-taste.md`,
    `plugins/frontend/skills/frontend/references/review.md`,
    `plugins/frontend/skills/frontend/references/api-integration.md`,
    `plugins/frontend/skills/frontend/references/testing.md`,
    `plugins/frontend/skills/frontend/references/analytics.md`,
    `plugins/frontend/skills/frontend/references/observability.md`,
    `plugins/frontend/skills/frontend/references/cicd.md`,
    `plugins/frontend/skills/frontend/references/planning.md`,
    `plugins/frontend/skills/frontend/references/commit-hygiene.md`,
    `plugins/frontend/skills/frontend/references/pr-workflow.md`
  - Slash commands: `/frontend:work`, `/frontend:refresh-digest`,
    `/frontend:review`, `/frontend:commit`, `/frontend:new-branch`
