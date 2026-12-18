# Pi Packages

Pi-native packages that extend pi with tools, commands, skills, and UI widgets.

## Available Packages

| Package | What it gives you |
|---------|-------------------|
| [`agent-session`](./agent-session) | Blocks `gh pr create` and PR body edits in DiversioTeam repos without an agent session transcript link or a `No agent session: <reason>` line (the Pi side of the `agent-session` skill) |
| [`ci-status`](./ci-status) | `/ci`, `/ci-detail`, `/ci-logs`, auto-watch, and LLM tools with fresh checkout-scoped lookup, exact GitHub job selection, published local-ci checks and read-only native snapshot logs, real CircleCI console output, and explicit errors for ambiguous jobs or unavailable logs |
| [`dev-workflow`](./dev-workflow) | 15 core workflow prompts (`/workflow:help`, `/workflow:run`, `/workflow:prompts`, `/workflow:flow`), CI analysis, PR review feedback, release PR prep, local skills, optional pi-subagents chain, and seeded cmux split launching for subagent-style prompts |
| [`image-router`](./image-router) | Routes images to an explicitly approved secondary vision destination; RPC/extension/tool routing requires saved `auto` consent. Missing consent or destinations fail closed, with no provider/model fallback. Configure per-model routing via `/image-router`. |
| [`oh-my-pi`](./oh-my-pi) | Pi-native cmux integration with notifications, readable split commands, and workspace tabs |
| [`pi-monitor`](./pi-monitor) | Approved, session-owned background scripts with bounded stdout events delivered mid-run or when idle, list/stop tools, and process-group cleanup |
| [`pi-timestamps`](./pi-timestamps) | Adds subtle per-turn transcript timing rows for exact timestamps and reply-start timing, plus a playful live status line for the newest turn |
| [`rex-agents`](./rex-agents) | Registers interactive Pi sessions inside Rex with `@diversio/rex-agents` for exact cross-harness peer discovery, transcript peeking, and messaging |
| [`skills-bridge`](./skills-bridge) | Selects marketplace roots through environment/config overrides or checkout discovery, then lets Pi load `plugins/*/skills/` using native filtering |

## Install

### One command for everything (recommended)

```bash
pi install git:github.com/DiversioTeam/agent-skills-marketplace
```

`dev-workflow` and `oh-my-pi` depend on `@diversio/pi-cmux`, which is
published on the public npm registry — no auth or `.npmrc` setup needed.

The root `package.json` at the top of this repo tells pi where to find every
package, so one clone discovers all seven. Run `/reload` after installing.

To pull the latest updates later:

```bash
pi update --extensions
```

Remove the bundle with:

```bash
pi remove git:github.com/DiversioTeam/agent-skills-marketplace
```

This update does a `git pull` on the cloned repo and reloads all extensions and
skills. Versions are not pinned, so `pi update --extensions` always fetches the
latest `main`.

### One package at a time (local dev)

From a checkout of this repo:

```bash
pi install "$PWD/pi-packages/ci-status"
pi install "$PWD/pi-packages/dev-workflow"
pi install "$PWD/pi-packages/image-router"
pi install "$PWD/pi-packages/oh-my-pi"
pi install "$PWD/pi-packages/pi-monitor"
pi install "$PWD/pi-packages/pi-timestamps"
pi install "$PWD/pi-packages/skills-bridge"
```

Before local-path installs or `-e` smoke tests of `dev-workflow` or `oh-my-pi`,
run `npm install` either at the repo root or inside the target
package directory so `@diversio/pi-cmux` is available (public npm, no auth needed).

Use `pi --no-extensions -e ./pi-packages/<pkg>` to test a package from the repo
root without writing to settings or loading a duplicate copy from the root
marketplace manifest.

### Duplicate warning

Install each package in one scope. If the same package is installed from two
different local paths (e.g. two worktrees), pi loads both copies and you get
duplicate extensions. Remove the old entry from `~/.pi/agent/settings.json`
first, or switch to the git-based install which avoids this entirely.

## Structure

```
pi-packages/
├── README.md                 ← this file
├── ci-status/
│   ├── package.json
│   ├── README.md
│   └── extensions/
├── dev-workflow/
│   ├── package.json
│   ├── README.md
│   ├── extensions/
│   ├── skills/
│   └── agents/
├── image-router/
│   ├── package.json
│   ├── README.md
│   └── extensions/
├── oh-my-pi/
│   ├── package.json
│   ├── README.md
│   └── extensions/
├── pi-monitor/
│   ├── package.json
│   ├── README.md
│   ├── extensions/
│   ├── lib/
│   └── tests/
├── pi-timestamps/
│   ├── package.json
│   ├── README.md
│   └── extensions/
└── skills-bridge/
    ├── package.json
    ├── README.md
    └── extensions/
```

Each subdirectory is a standalone pi package with its own `package.json` and
README. The root `package.json` at the repo top references them so pi can
discover everything from a single `git:` install.

## Contributing

See [CONTRIBUTING.md](../CONTRIBUTING.md) for the full guide. Key rules:

- Keep each package's `package.json`, `README.md`, and version in sync.
- **When adding or removing a package**, update the root `package.json`
  `pi.extensions` and `pi.skills` arrays so the git-based install stays accurate.
- Use `pi --no-extensions -e ./pi-packages/<pkg>` for local smoke tests from the repo root.
- Bump the package version when publishing an update.

## More

- [Root README](../README.md) — quickstart and documentation routes
- [Distribution runbook](../docs/runbooks/distribution.md) — install, uninstall, and migration guides
