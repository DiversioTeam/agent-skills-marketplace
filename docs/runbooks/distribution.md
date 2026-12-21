# Distribution Runbook

Use this file for installation, uninstallation, and reinstall workflows across
Claude Code, Pi, Codex, and the Antigravity CLI.

## Claude Code Marketplace

### Add the marketplace

Terminal:

```bash
claude plugin marketplace add DiversioTeam/agent-skills-marketplace
```

Inside Claude Code:

```text
/plugin marketplace add DiversioTeam/agent-skills-marketplace
```

### Install a plugin

```bash
claude plugin install repo-docs@diversiotech
```

Project scope is supported, but user scope is the safest default when you work
across multiple git worktrees:

```bash
claude plugin install repo-docs@diversiotech --scope project
```

If you are replacing the upstream `visual-explainer` plugin, uninstall that
version first:

```bash
claude plugin uninstall visual-explainer@visual-explainer-marketplace
```

### Install all marketplace plugins

```bash
PLUGINS=(
  browser-walkthrough-recording
  cloud-agent-onboarding
  monolith-review-orchestrator
  monty-code-review
  backend-atomic-commit
  backend-pr-workflow
  bruno-api
  code-review-digest-writer
  plan-directory
  pr-description-writer
  process-code-review
  mixpanel-analytics
  clickup-ticket
  github-ticket
  repo-docs
  visual-explainer
  backend-release
  dependabot-remediation
  terraform
  login-cta-attribution-skill
  frontend
  agent-session
  rex-agents
  usability-benchmark
)

for plugin in "${PLUGINS[@]}"; do
  claude plugin install "${plugin}@diversiotech"
done
```

Use `--scope project` inside the loop if you intentionally want project-scoped
installs.

### Uninstall all Diversio plugins

Check what is installed first:

```bash
claude plugin list
```

Then uninstall the user-scoped copies:

```bash
PLUGINS=(
  browser-walkthrough-recording
  cloud-agent-onboarding
  monolith-review-orchestrator
  monty-code-review
  backend-atomic-commit
  backend-pr-workflow
  bruno-api
  code-review-digest-writer
  plan-directory
  pr-description-writer
  process-code-review
  mixpanel-analytics
  clickup-ticket
  github-ticket
  repo-docs
  visual-explainer
  backend-release
  dependabot-remediation
  terraform
  login-cta-attribution-skill
  frontend
  agent-session
  rex-agents
  usability-benchmark
)

for plugin in "${PLUGINS[@]}"; do
  claude plugin uninstall "${plugin}@diversiotech"
done
```

If you also installed project-scoped copies:

```bash
for plugin in "${PLUGINS[@]}"; do
  claude plugin uninstall "${plugin}@diversiotech" --scope project
done
```

Troubleshooting:

- If uninstall says the plugin is not found, try the other scope.
- If a plugin is disabled, re-enable it before uninstalling.
- If cleanup is still required, inspect the repo-local `.claude/` directory and
  your user-level Claude Code config location before deleting anything.
- Retired plugins are no longer in the marketplace and stay installed until you
  remove them: `crafting-sandboxes` (Crafting was retired in November 2026)
  goes with `claude plugin uninstall crafting-sandboxes@diversiotech`.

## Pi Package Installation

Pi-native packages live under `pi-packages/` and are installed with the pi CLI,
not the Claude Code marketplace.

### Git-based install (recommended)

The root `package.json` at the top of this repo declares every sub-package so pi
can discover all eight from a single clone. One command replaces eight:

```bash
pi install git:github.com/DiversioTeam/agent-skills-marketplace
```

`dev-workflow` and `oh-my-pi` depend on `@diversio/pi-cmux`, which is
published on the public npm registry — no auth or `.npmrc` setup needed.

Run `/reload` in pi after installation. To pull the latest updates later:

```bash
pi update --extensions
```

This does a `git pull` on the cloned repo and reloads all extensions and
skills. Versions are not pinned, so `pi update --extensions` always fetches
the latest `main`. If you want to freeze at a known version, pin the install to
an existing tag or full commit SHA. For example:

```bash
pi install git:github.com/DiversioTeam/agent-skills-marketplace@3eb0ac5141c781bc6aa01e4df141cf5cc4f268d2
```

Pinned refs are skipped by `pi update --extensions`.

**How it works.** When you `pi install` a git URL, pi clones the repo to
`~/.pi/agent/git/github.com/DiversioTeam/agent-skills-marketplace`, runs
`npm install` if a `package.json` exists, and then reads the `pi` manifest to
discover extensions, skills, prompts, and themes. The root manifest points into
the `pi-packages/` subdirectories so pi finds `agent-session`, `ci-status`, `dev-workflow`,
`image-router`, `oh-my-pi`, `pi-monitor`, `pi-timestamps`, and `skills-bridge` without any
extra configuration.

**Migrating from local-path installs.** If you previously installed packages
via local paths (e.g. `pi install "$PWD/pi-packages/ci-status"`), remove those
entries from `~/.pi/agent/settings.json` before switching to the git install.
Otherwise pi loads both copies and you get duplicate extensions.

### Local-path install (legacy / local dev)

From a checkout of this repo:

```bash
pi install "$PWD/pi-packages/ci-status"
pi install "$PWD/pi-packages/dev-workflow"
pi install "$PWD/pi-packages/image-router"
pi install "$PWD/pi-packages/oh-my-pi"
pi install "$PWD/pi-packages/pi-monitor"
pi install "$PWD/pi-packages/pi-timestamps"
pi install "$PWD/pi-packages/skills-bridge"
pi install "$PWD/pi-packages/agent-session"
```

From the Diversio monolith root, include the submodule path:

```bash
pi install "$PWD/agent-skills-marketplace/pi-packages/ci-status"
pi install "$PWD/agent-skills-marketplace/pi-packages/dev-workflow"
pi install "$PWD/agent-skills-marketplace/pi-packages/image-router"
pi install "$PWD/agent-skills-marketplace/pi-packages/oh-my-pi"
pi install "$PWD/agent-skills-marketplace/pi-packages/pi-monitor"
pi install "$PWD/agent-skills-marketplace/pi-packages/pi-timestamps"
pi install "$PWD/agent-skills-marketplace/pi-packages/skills-bridge"
pi install "$PWD/agent-skills-marketplace/pi-packages/agent-session"
```

Before local-path installs or `-e` smoke tests of `dev-workflow` or `oh-my-pi`,
run `npm install` either at the repo root or inside the target
package directory so `@diversio/pi-cmux` is available (public npm, no auth needed).

Plain `pi install` writes to global user settings (`~/.pi/agent/settings.json`).
For one-off extension testing from the repo root, prefer `--no-extensions -e`
so Pi loads only the target package and does not also load the same package a
second time from the root marketplace manifest:

```bash
pi --no-extensions -e ./pi-packages/ci-status
pi --no-extensions -e ./pi-packages/dev-workflow
pi --no-extensions -e ./pi-packages/image-router
pi --no-extensions -e ./pi-packages/oh-my-pi
pi --no-extensions -e ./pi-packages/pi-monitor
pi --no-extensions -e ./pi-packages/pi-timestamps
pi --no-extensions -e ./pi-packages/skills-bridge
pi --no-extensions -e ./pi-packages/agent-session
```

Use `-l` only when you need to test project-local install, reload, or
persistence behavior that writes to `.pi/settings.json`:

```bash
pi install -l ./pi-packages/ci-status
pi install -l ./pi-packages/dev-workflow
pi install -l ./pi-packages/image-router
pi install -l ./pi-packages/oh-my-pi
pi install -l ./pi-packages/pi-monitor
pi install -l ./pi-packages/pi-timestamps
pi install -l ./pi-packages/skills-bridge
pi install -l ./pi-packages/agent-session
```

Install a pi package in one scope at a time. Pi deduplicates the same package
identity across user and project settings, but different local paths can still
resolve as different packages. For `ci-status`, duplicate loads can produce
tool registration conflicts for `get_ci_status` and `ci_fetch_job_logs`. Remove
the duplicate project package entry or uninstall the global copy before
restarting or running `/reload`.

After install, restart pi or run `/reload`.

### Remove Pi packages

Remove the git-installed bundle with the same source used to install it:

```bash
pi remove git:github.com/DiversioTeam/agent-skills-marketplace
```

For a project-local installation, add `-l`. For a local-path installation,
pass that exact path to `pi remove`.

Quick mental model:

```text
ci-status    -> CI visibility and job logs

dev-workflow -> workflow prompts, remote CI checks, local-ci-aware
                shipping/release steps, and automatic seeded cmux splits
                for subagent-style prompts when Pi is inside cmux and the
                parent session is idle

oh-my-pi     -> explicit cmux notifications, split-pane commands,
                and workspace-tab commands

pi-monitor   -> approved session-owned scripts, bounded stdout notifications,
                mid-run or idle delivery, list/stop tools, process-group cleanup

pi-timestamps -> subtle per-turn transcript timing rows for exact timestamps,
                 timezone labels, and a live newest-turn status line

skills-bridge -> selects marketplace skills from config or the current checkout

agent-session -> blocks PR create and body edits in DiversioTeam repos without
                 an agent session transcript link or a declaration
```

`image-router` 0.2.x removes automatic cross-model/provider fallback. Saved
explicit destinations remain usable, but `auto` without a destination now fails
closed. Set a per-model destination or global default in `/image-router`.
`ask` requires interactive approval; tool/RPC images require saved auto consent.
Images and prompt context go only to that destination. No upload is deferred
while waiting for approval; retry the input/read after setup.

The `ci-status` package provides `/ci`, `/ci-detail`, `/ci-logs`, CI auto-watch,
UI widgets, notifications, and LLM tools (`get_ci_status`,
`ci_fetch_job_logs`). In 0.1.x, log lookups refresh the current checkout scope;
closed or different-head PRs no longer substitute their checks for the local
commit. Ambiguous job queries require an exact ID (and the same `runId` when
inspecting a run directly). CircleCI logs now use actual v1.1 step output with
`CIRCLECI_TOKEN`; missing/expired output is reported explicitly, never replaced
with metadata. Presigned output URLs receive no API token. Log downloads require
direct public-network access: localhost/IP-literal URLs, non-public DNS answers,
and redirects are refused; private proxies are not used. No settings migration
is required. Published local-ci commit statuses are preserved even without an
open PR. Native log queries use explicit `local-ci:<run-id>[:<step-id>]` IDs after
`local-ci runs/show` inspection; no run, resume, or publish is started by the
extension. A missing recognizable aggregate in `.local-ci.toml` checkouts stays
unknown, not implicitly green. Since 0.1.1, explicit runner-event queries also
label local-ci v0.2.0's v1 publication receipts as historical acknowledgements or
unknown. They do not promote historical records into current status or complete
publication. Legacy runner logs remain readable with unknown publication; no
binary upgrade or status posting is performed automatically. See
`pi-packages/ci-status/README.md` for limits.

The `dev-workflow` package provides `/workflow:*` commands,
`/workflow:help`, `/workflow:run`, `/workflow:prompts`, `/workflow:flow`, the
`dev-workflow` and `ci` skills, XDG/project prompt config, and a bundled
`agents/workflow-pipeline.chain.md` file for pi-subagents. When `local-ci` is
on PATH and repo root contains `.local-ci.toml`, its ship/release prompts treat
local-ci as the repo-owned validation path. In Django4Lyfe backend releases,
local-ci runs once per `releases/*` candidate inside
`scripts/deploy/trigger_validated_backend_deploy.sh` (staging), and production
reuses that result by tree; no extra runs on the release PR or `master`.
If your pi-subagents setup only scans `.pi/agents/`, copy that chain file there
manually.

Since `skills-bridge` 0.0.3, Pi performs recursive skill discovery inside each
selected plugin `skills/` directory. Environment/config/ancestor precedence
is unchanged; unexpected ancestor-inspection errors warn and stop automatic
selection. Hidden, dependency, and ignored paths inside each supplied root now
follow native filtering; ignore files above those roots are not inherited.
Outside a matching checkout, configure an explicit marketplace root. Ordinary
skill collections without `plugins/` belong in native Pi skill settings instead.
Do not combine a fixed native marketplace manifest with the bridge and expect
checkout overrides to win same-name collisions. See the package README for
precedence, compatibility, and offline discovery tests.

The PR description writer prefers
[tldraw offline](https://tldraw.notion.site/User-manual-tldraw-offline-39a3e4c324c080e7b2eacc5afd078e85)
for editable diagrams and rendered PR assets. Install/open the desktop app and
its operator skill using the current manual. The writer prompts when unavailable
and offers Mermaid if declined; installing this marketplace does not install
the desktop app or authorize public uploads.

The `oh-my-pi` package provides explicit `/omp-split-*` and
`/omp-workspace*` cmux commands plus native cmux notifications.

The `pi-monitor` package provides `monitor`, `monitor_list`, `monitor_stop`, and
`/monitors [stop <id|all>]`. Every start needs interactive/RPC approval unless
the operator explicitly passes `--monitor-allow-commands` for that invocation.
Commands are unsandboxed and require Pi 1.1.0+ for compaction-safe idle checks.
Nothing starts from repository configuration. Session replacement, reload, and
compaction stop watches; re-arm after compaction if needed. Windows is unsupported. See
`pi-packages/pi-monitor/README.md` for script buffering, limits, cleanup caveats,
and reproducible real-Pi and optional live-model checks.

The `pi-timestamps` package provides `/timestamps`, subtle transcript timing
rows, timezone-aware absolute timestamps, and a playful live status line for
the newest turn with relative-age labels like `2m ago`.

## Codex Skill Installation

### Install a single skill

```bash
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"

python3 "$CODEX_HOME/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo DiversioTeam/agent-skills-marketplace \
  --path plugins/repo-docs/skills/repo-docs-generator
```

Preferred pattern:

- Use `$CODEX_HOME` instead of hardcoded absolute paths.
- Prefer `--repo DiversioTeam/agent-skills-marketplace`.
- Prefer `--path plugins/<plugin>/skills/<skill>`.
- Add `--ref <branch-or-tag>` when you want to pin a branch, tag, or commit.
- Restart Codex after installation.

### Install all Diversio skills

Pass one `--path` followed by every skill path:

```bash
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"

python3 "$CODEX_HOME/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo DiversioTeam/agent-skills-marketplace \
  --ref main \
  --path \
    plugins/browser-walkthrough-recording/skills/browser-walkthrough-recording \
    plugins/cloud-agent-onboarding/skills/cloud-agent-onboarding \
    plugins/monolith-review-orchestrator/skills/monolith-review-orchestrator \
    plugins/monty-code-review/skills/monty-code-review \
    plugins/backend-atomic-commit/skills/backend-atomic-commit \
    plugins/backend-pr-workflow/skills/backend-pr-workflow \
    plugins/bruno-api/skills/bruno-api \
    plugins/code-review-digest-writer/skills/code-review-digest-writer \
    plugins/plan-directory/skills/plan-directory \
    plugins/plan-directory/skills/backend-ralph-plan \
    plugins/pr-description-writer/skills/pr-description-writer \
    plugins/process-code-review/skills/process-code-review \
    plugins/mixpanel-analytics/skills/mixpanel-analytics \
    plugins/clickup-ticket/skills/clickup-ticket \
    plugins/github-ticket/skills/github-ticket \
    plugins/repo-docs/skills/repo-docs-generator \
    plugins/visual-explainer/skills/visual-explainer \
    plugins/backend-release/skills/release-manager \
    plugins/dependabot-remediation/skills/dependabot-remediation \
    plugins/terraform/skills/terraform-atomic-commit \
    plugins/terraform/skills/terraform-pr-workflow \
    plugins/login-cta-attribution-skill/skills/login-cta-attribution-skill \
    plugins/frontend/skills/frontend \
    plugins/agent-session/skills/agent-session \
    plugins/usability-benchmark/skills/usability-benchmark
```

The installer does not overwrite existing skill directories. Remove or move an
existing copy before reinstalling it.

After installing `agent-session`, add its PR guard to Codex once (Codex asks you
to trust the hook on next start):

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/agent-session/scripts/agent_session.py" install-codex-hook
```

Codex console example for one skill:

```text
$skill-installer install from github repo=DiversioTeam/agent-skills-marketplace path=plugins/repo-docs/skills/repo-docs-generator
```

See `docs/plugins/catalog.md` for the full set of skill paths.

### Replace an existing skill

The installer does not overwrite an existing skill directory. Remove the old
directory first, then reinstall.

If you are replacing the upstream `visual-explainer` skill with this repo's
version, remove the existing directory first:

```bash
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
rm -rf "$CODEX_HOME/skills/visual-explainer"
```

### Uninstall all Diversio Codex skills

```bash
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"

SKILLS=(
  browser-walkthrough-recording
  cloud-agent-onboarding
  monolith-review-orchestrator
  monty-code-review
  backend-atomic-commit
  backend-pr-workflow
  bruno-api
  code-review-digest-writer
  plan-directory
  backend-ralph-plan
  pr-description-writer
  process-code-review
  mixpanel-analytics
  clickup-ticket
  github-ticket
  repo-docs-generator
  visual-explainer
  release-manager
  dependabot-remediation
  terraform-atomic-commit
  terraform-pr-workflow
  login-cta-attribution-skill
  frontend
  agent-session
  rex-agents
  usability-benchmark
)

for skill in "${SKILLS[@]}"; do
  rm -rf "$CODEX_HOME/skills/$skill"
done
```

Restart Codex after uninstalling and reinstalling skills.

## Antigravity CLI Skill Installation

The Antigravity CLI (`agy`) has no marketplace or skill installer. It reads
global skills from `~/.gemini/skills/` (also `~/.gemini/antigravity-cli/skills/`;
the Antigravity desktop app reads neither), plus `.agents/skills/` in the
workspace and its parents up to the repository root. Each skill is a folder with
a `SKILL.md`, so installing means copying the skill folders from this repo.
See the [Antigravity skills docs](https://antigravity.google/docs/skills.md).

These commands copy from a fresh clone of `main`, so the list never goes stale.
Set `AGY_SKILLS_DIR` to use another location, and change `--branch` to pin a
branch or tag.

### Install all Diversio Antigravity skills

```bash
AGY_SKILLS_DIR="${AGY_SKILLS_DIR:-$HOME/.gemini/skills}"
SRC="$(mktemp -d)"
if git clone --quiet --depth 1 --branch main \
  https://github.com/DiversioTeam/agent-skills-marketplace.git "$SRC"; then
  mkdir -p "$AGY_SKILLS_DIR"
  for skill_dir in "$SRC"/plugins/*/skills/*/; do
    [ -f "$skill_dir/SKILL.md" ] || continue
    skill="$(basename "$skill_dir")"
    # `rex-agents setup` keeps its own copy in ~/.agents/skills, which agy also reads.
    [ "$skill" = rex-agents ] &&
      [ -f "$HOME/.agents/skills/rex-agents/.rex-agents-managed.json" ] && continue
    rm -rf "$AGY_SKILLS_DIR/$skill"
    cp -R "$skill_dir" "$AGY_SKILLS_DIR/$skill"
  done
else
  echo "Could not download the skills; nothing was changed." >&2
fi
rm -rf "$SRC"
```

Run `/skills reload` in `agy`, or start a new conversation, to pick them up.
Run the same commands again to update: each Diversio skill folder is replaced,
and skills from elsewhere are left alone. Nothing changes if the clone fails.
`rex-agents` is skipped when `rex-agents setup` already manages a copy (its
folder holds `.rex-agents-managed.json`); otherwise it is installed like any
other skill.

If you already have the upstream `visual-explainer` skill in
`$AGY_SKILLS_DIR`, the loop replaces it with this repo's version. Move it aside
first if you want to keep it.

### Install a single Antigravity skill

```bash
AGY_SKILLS_DIR="${AGY_SKILLS_DIR:-$HOME/.gemini/skills}"
SRC="$(mktemp -d)"
if git clone --quiet --depth 1 --branch main \
  https://github.com/DiversioTeam/agent-skills-marketplace.git "$SRC" &&
  [ -f "$SRC/plugins/monty-code-review/skills/monty-code-review/SKILL.md" ]; then
  mkdir -p "$AGY_SKILLS_DIR"
  rm -rf "$AGY_SKILLS_DIR/monty-code-review"
  cp -R "$SRC/plugins/monty-code-review/skills/monty-code-review" \
    "$AGY_SKILLS_DIR/monty-code-review"
else
  echo "Could not download the skills; nothing was changed." >&2
fi
rm -rf "$SRC"
```

The installed copy is replaced only after the clone succeeds and the skill's
`SKILL.md` is present. Use the [plugin catalog](../plugins/catalog.md) for every
skill path.

### Uninstall all Diversio Antigravity skills

This removes only folders named after a skill in this repo, including a
`rex-agents` copy made by the install loop. A copy managed by `rex-agents setup`
(it holds `.rex-agents-managed.json`) is kept; remove that with the CLI.

```bash
AGY_SKILLS_DIR="${AGY_SKILLS_DIR:-$HOME/.gemini/skills}"
SRC="$(mktemp -d)"
if git clone --quiet --depth 1 --branch main \
  https://github.com/DiversioTeam/agent-skills-marketplace.git "$SRC"; then
  for skill_dir in "$SRC"/plugins/*/skills/*/; do
    [ -f "$skill_dir/SKILL.md" ] || continue
    skill="$(basename "$skill_dir")"
    [ -f "$AGY_SKILLS_DIR/$skill/.rex-agents-managed.json" ] && continue
    rm -rf "$AGY_SKILLS_DIR/$skill"
  done
else
  echo "Could not download the skills; nothing was changed." >&2
fi
rm -rf "$SRC"
```

Run `/skills reload` in `agy` afterwards.
