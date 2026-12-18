# Subagent Orchestration Guide (`rex-agents`)

`rex-agents` coordinates **both** caller-side subagents (your own harness's workers) and callee-side subagents (workers inside the peer harness you are consulting).

## 1. Caller-Side: Delegating `rex-agents` Calls to Your Own Subagent

| Your Harness | How to Delegate `rex-agents` Safely | Critical Caveat |
| --- | --- | --- |
| **Claude Code (`claude`)** | Invoke the `Agent` tool (`subagent_type: "general-purpose"`) instructing it to run `rex-agents ask` / `fanout` and return key findings + exact quotes. | Claude's foreground Bash timeout is `600s`; `rex-agents ask` defaults to `--wait 240` and returns a resumable `rex-agents wait <request_id>` command so nothing is lost on long turns. |
| **Codex (`codex`)** | Delegate to a Codex subagent when session policy allows delegation, or run `rex-agents` directly (`--wait 240`). | If running inside Codex's `workspace-write` sandbox blocks the Rex Unix socket (`SANDBOX_RESTRICTED`), request unsandboxed execution for the `rex-agents` command. |
| **Antigravity CLI (`agy`)** | Either call `invoke_subagent` with **`TypeName: "self"`**, OR call `run_command` with `WaitMsBeforeAsync: 10000, NotificationTimeoutSeconds: 300` and **end your turn** (reactive wakeup notifies you automatically). | **Never** use `TypeName: "research"` for `rex-agents`: `research` runs in a read-only sandbox with no `run_command` tool. |
| **Pi (`pi`)** | If `pi-subagents` is installed, invoke the `subagent` tool to run the `rex-agents` consultation and summarize results; otherwise run `rex-agents` directly via `bash`. | Do not pass raw secrets in prompts. |

## 2. Callee-Side: Controlling Subagents Inside the Target Peer (`--subagents`)

- `--subagents allow` *(default)*: The peer decides naturally whether subagents are useful.
- `--subagents encourage`: Injects harness-specific guidance encouraging foreground read-only subagents and waiting for all of them before completing the turn.
- `--subagents forbid`: Enforces native CLI flags on spawned/headless peers (`claude --disallowedTools Agent,Task`, `pi --exclude-tools subagent`) and injects a prohibition header on live panes.

## 3. Built-In Anti-Recursion Guard (`REX_AGENTS_DEPTH`)

`REX_AGENTS_DEPTH` (`default max = 1`), `REX_AGENTS_CHAIN`, and the atomic wait-for graph (`wait-graph.json`) automatically block recursive fan-out bombs and `A -> B -> ... -> A` deadlocks.
