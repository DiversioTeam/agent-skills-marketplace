# Built-In Harness Adapters & Capabilities (`rex-agents`)

Run `rex-agents adapters` to see installed harnesses and effective interactive `--dangerous` flags, or `rex-agents adapters --json` to inspect full capabilities and both interactive and headless `--dangerous` flags on the current machine. Run `rex-agents doctor` to check connectivity, pane delivery and local binary and skill installation. With `--host <label>`, the delivery probe targets the selected Rex server. Check `rex.deliverySupported` in JSON. A healthy server still requires a ready harness editor.

| Adapter ID | Display Name | OSC 7501 Status | Structured Transcript | Headless Mode | Enforced `--read-only` | Autonomous `--dangerous` (Opt-In) | Subagents |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `claude` | Claude Code | Native | JSONL (`~/.claude/projects/*/<uuid>.jsonl`) | `claude -p --output-format json` | Yes (`--permission-mode plan --disallowedTools Edit,Write,NotebookEdit`) | `--dangerously-skip-permissions` | Yes (`Agent`) |
| `codex` | Codex | Native | JSONL (`~/.codex/sessions/.../rollout-*.jsonl`, root-thread filtered) | `codex exec --json -` | Yes (`-s read-only` / `--sandbox read-only`) | `--dangerously-bypass-approvals-and-sandbox` | Yes |
| `agy` | Antigravity CLI | Native | Dual JSONL (`transcript.jsonl` + `transcript_full.jsonl` dereferencing) | `agy --output-format json -p` | Yes (`--mode plan`) | `--dangerously-skip-permissions` | Yes (`invoke_subagent`) |
| `pi` | Pi (`@earendil-works/pi-coding-agent`) | Native (`1.7+`) | Tree JSONL (`parentId` active-leaf walk) + optional Pi registry extension | `pi -p --no-session` | Yes (`--tools read,grep,find,ls --exclude-tools edit,write,bash`) | `--approve` (built-in tools already run without per-call prompts) | Yes (`pi-subagents`) |
| `opencode` | OpenCode | Native when present, otherwise editor checks | Marked screen reply | `opencode run --format json` | Advisory | Headless 1.4.0+ uses `--dangerously-skip-permissions`, otherwise config or `REX_AGENTS_DANGEROUS_ARGS_OPENCODE` | Yes |
| `aider` | Aider | None (screen classifier) | Marked screen reply | `aider --no-auto-commits --message` | Advisory (`--chat-mode ask --no-auto-commits`) | `--yes-always` | No |

## Overriding `--dangerous` Flags (Future-Proofing)

Upstream CLIs occasionally rename autonomous-mode flags. You can override any harness's `--dangerous` flags immediately without upgrading `rex-agents` using either:

1. **Environment variable (`REX_AGENTS_DANGEROUS_ARGS_<ID>`):**
   Overrides apply to both interactive and headless launches, so choose flags accepted in both command positions:
   ```bash
   export REX_AGENTS_DANGEROUS_ARGS_CLAUDE="--permission-mode bypassPermissions"
   export REX_AGENTS_DANGEROUS_ARGS_CODEX='["--sandbox","danger-full-access"]'
   ```
2. **User config file (`~/.config/rex-agents/config.json`, mode `0600` — group/world-writable files are ignored):**
   ```json
   {
     "dangerousArgs": {
       "claude": ["--permission-mode", "bypassPermissions"],
       "opencode": ["--your-future-flag"]
     }
   }
   ```

Run `rex-agents adapters --json` to confirm the resolved `dangerousMode.interactiveFlags`, `headlessFlags`, and `source` (`default` | `user_config` | `env_override`).

## Custom Declarative Adapters (Zero Code Required)

Any engineer can register an additional CLI harness locally without editing `@diversio/rex-agents` by placing a mode-`0600` JSON file in `~/.config/rex-agents/adapters/<id>.json` (example using a fictional `acme` CLI):

```json
{
  "schemaVersion": 1,
  "id": "acme",
  "displayName": "Acme CLI",
  "binaryNames": ["acme"],
  "envOverrideVar": "ACME_CLI_PATH",
  "interactiveArgs": ["session"],
  "promptPrefix": "acme>",
  "readOnlyArgs": ["--read-only"],
  "dangerousArgs": ["--auto-approve"],
  "dangerousModeSummary": "Auto-approves tool executions via `--auto-approve`.",
  "headless": {
    "args": ["run", "--text", "{prompt}"],
    "promptMode": "last_arg",
    "outputFormat": "text"
  },
  "supportsSubagents": false
}
```

Validate with `rex-agents adapters --check FILE --json`. Check `installed` and `warnings` separately. Confirm two completed requests against a dedicated pane, including one resumed with `wait`. A local HERDR guest can call the CLI. Only target the receiving agent’s direct Rex block. Never send to an outer multiplexer by focus.
