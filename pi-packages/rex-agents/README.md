# `rex-agents` (Pi Package)

Registers interactive Pi sessions running inside **[Rex](https://www.superlogical.com/rex)** with [`@diversio/rex-agents`](https://github.com/DiversioTeam/rex-agents) so peer harnesses (Claude Code, Codex, Antigravity CLI, and other Pi panes) get `exact` pane-to-session transcript binding even when multiple Pi sessions share the same directory or switch `/tree` branches.

## Behavior & Safety

- **Zero stdout writes:** Pi `1.7+` (`@earendil-works/pi-tui`) already emits native OSC 7501 (`program_status`) and OSC 7577 (`program_resume`) sequences. This extension never writes escape sequences to `stdout`, keeping `pi --mode rpc`, `pi --mode json`, and `pi -p` streams completely untouched.
- **Lifecycle-scoped deduplication:** Uses a per-API `WeakSet` plus an active-instance owner token (`v2` protocol, shared with `@diversio/rex-agents@0.2.0+`) cleared on `session_shutdown` so `/reload` cleanly re-registers listeners on the replacement Pi API instance without duplicate writes across reloads. If you still have the standalone `@diversio/rex-agents@0.1.0` Pi extension loaded, upgrade it to `0.2.0+` or load only one copy.
- **Private registry (`0700` / `0600`):** Writes `{ blockId, pid, processStartSig, harness: "pi", sessionId, transcriptPath, cwd }` under `${XDG_STATE_HOME:-~/.local/state}/rex-agents/registry/` only when `$REX_BLOCK` is set in interactive TUI mode.

## Install

Included automatically with the marketplace bundle:

```bash
pi install git:github.com/DiversioTeam/agent-skills-marketplace
```

To use the `rex-agents` CLI (`list`, `peek`, `ask`, `spawn`, `fanout`, `close`, `adapters`, `doctor`), install it via npm, Homebrew, or the release install script:

```bash
# npm (macOS and Linux, Node >= 20)
npm install -g @diversio/rex-agents
rex-agents setup

# Homebrew (macOS and Linux)
brew tap DiversioTeam/tap
brew install rex-agents
rex-agents setup

# Or checksum-verified install script
curl -fsSL https://raw.githubusercontent.com/DiversioTeam/rex-agents/main/scripts/install.sh | sh
```
