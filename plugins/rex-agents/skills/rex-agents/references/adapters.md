# Built-In Harness Adapters & Capabilities (`rex-agents`)

Run `rex-agents adapters` or `rex-agents doctor` at any time to inspect which harnesses are installed on the current machine.

| Adapter ID | Display Name | OSC 7501 Status | Structured Transcript | Headless Mode | Enforced `--read-only` on Spawn/Headless | Subagents |
| --- | --- | --- | --- | --- | --- | --- |
| `claude` | Claude Code | Native | JSONL (`~/.claude/projects/*/<uuid>.jsonl`) | `claude -p --output-format json` | Yes (`--permission-mode plan --disallowedTools Edit,Write,NotebookEdit`) | Yes (`Agent`) |
| `codex` | Codex | Native | JSONL (`~/.codex/sessions/.../rollout-*.jsonl`, root-thread filtered) | `codex exec --json -` | Yes (`-s read-only` / `--sandbox read-only`) | Yes |
| `agy` | Antigravity CLI | Native | Dual JSONL (`transcript.jsonl` + `transcript_full.jsonl` dereferencing) | `agy --output-format json -p` | Yes (`--mode plan`) | Yes (`invoke_subagent`) |
| `pi` | Pi (`@earendil-works/pi-coding-agent`) | Native (`1.7+`) | Tree JSONL (`parentId` active-leaf walk) + Pi registry extension | `pi -p --no-session` | Yes (`--tools read,grep,find,ls --exclude-tools edit,write,bash`) | Yes (`pi-subagents`) |
| `opencode` | OpenCode | Native | Uses reply-file drop contract | `opencode run --format json` | Advisory | Yes |
| `aider` | Aider | None (screen classifier) | Shared markdown (uses reply-file drop contract) | `aider --no-auto-commits --chat-mode ask --message` | Advisory (`--chat-mode ask --no-auto-commits`) | No |

## Custom Declarative Adapters (Zero Code Required)

Register an additional CLI harness locally without editing `@diversio/rex-agents` by placing a mode-`0600` JSON file in `~/.config/rex-agents/adapters/<id>.json`. See `@diversio/rex-agents` `CONTRIBUTING.md` for full schema details.
