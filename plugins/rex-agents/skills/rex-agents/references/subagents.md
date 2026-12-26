# Subagent Orchestration Guide (`rex-agents`)

`rex-agents` coordinates **both** caller-side subagents (your own harness's workers) and callee-side subagents (workers inside the peer harness you are consulting).

---

## 1. Caller-Side: Delegating `rex-agents` Calls to Your Own Subagent

Fast discovery commands (`rex-agents list`, `rex-agents peek`, `rex-agents result`) return in `<2s` and should be run directly.

Slow consultations (`rex-agents ask`, multi-turn peer discussions, `rex-agents fanout --harnesses claude,codex,agy`) take `30s–5m`. Choose between:
- **Direct / Async Wait:** When you need the exact verbatim peer response immediately in your main thread.
- **Native Subagent Wrapper:** When fanning out to multiple peers or running a multi-turn peer interview while keeping raw transcripts out of your main context window.

### Per-Harness Caller Rules

| Your Harness | How to Delegate `rex-agents` Safely | Critical Caveat |
| --- | --- | --- |
| **Claude Code (`claude`)** | Invoke the `Agent` tool (`subagent_type: "general-purpose"`) with a prompt instructing it to run `rex-agents ask` / `fanout` and return key findings + exact quotes. | Claude's foreground Bash timeout is `600s`; `rex-agents ask` defaults to `--wait 240` and returns a resumable `rex-agents wait <request_id>` command so nothing is lost on long turns. |
| **Codex (`codex`)** | Delegate to a Codex subagent when session policy allows delegation, or run `rex-agents` directly (`--wait 240`). | If running inside Codex's `workspace-write` sandbox blocks the Rex Unix socket (`SANDBOX_RESTRICTED`), request unsandboxed execution for the `rex-agents` command. |
| **Antigravity CLI (`agy`)** |Either call `invoke_subagent` with **`TypeName: "self"`**, OR call `run_command` with `WaitMsBeforeAsync: 10000, NotificationTimeoutSeconds: 300` and **end your turn** (reactive wakeup notifies you automatically). | **Never** use `TypeName: "research"` for `rex-agents`: `research` runs in a read-only sandbox with no `run_command` tool. |
| **Pi (`pi`)** | If `pi-subagents` is installed, invoke the `subagent` tool to run the `rex-agents` consultation and summarize results; otherwise run `rex-agents` directly via `bash`. | Do not pass raw secrets in prompts. |

---

## 2. Callee-Side: Controlling Subagents Inside the Target Peer (`--subagents`)

Pass `--subagents <policy>` on `rex-agents ask`, `spawn`, or `fanout`:

- `--subagents allow` *(default)*: The peer decides naturally whether subagents are useful.
- `--subagents encourage`: `rex-agents` injects harness-specific guidance encouraging the peer to fan out foreground read-only subagents across modules and wait for all of them before finishing its turn.
- `--subagents forbid`:
  - On **spawned / headless** peers, `rex-agents` enforces this with native CLI flags where supported (`claude --disallowedTools Agent,Task`, `pi --exclude-tools subagent`) and injects a prohibition directive.
  - On **existing live panes**, `rex-agents` injects an explicit prohibition in the `[REX-AGENTS PEER REQUEST]` header.

---

## 3. Built-In Anti-Recursion Guard (`REX_AGENTS_DEPTH`)

Because every harness has the `rex-agents` skill installed, a naive prompt like *"Ask other agents what they think"* could cause Peer A to fan out to Peers B, C, D, each fanning out again (`O(N^k)` pane explosion).

`rex-agents` blocks this automatically at two levels:
1. **Depth & Chain Tracking:** `REX_AGENTS_DEPTH` (`default max = 1`) and `REX_AGENTS_CHAIN` are set in spawned/headless environments and declared in every `[REX-AGENTS PEER REQUEST]` envelope. By default answer directly. Only when the incoming guard explicitly permits another consultation and the task asks for it, use `rex-agents ask <existing-target> --parent <incoming-request-id> --read-only "question"`. Never spawn or fan out in response. The parent binds the local recipient process, chain and remaining depth.
2. **Atomic Wait-For Graph (`wait-graph.json`):** Before delivering any message to an existing pane, `rex-agents` checks the global wait graph under an atomic file mutex and immediately rejects `A -> B -> ... -> A` cycles (`DEADLOCK_CYCLE`).
