# Contributing to `agent-skills-marketplace`

This repo is a configuration marketplace for Diversio-maintained Agent Skills
and Claude Code plugins. Treat it as manifests, docs, commands, and validation
scripts, not application code.

Start with `AGENTS.md` for repo-wide rules, then use the focused docs in
`docs/` for deeper guidance:

- `docs/architecture/overview.md`
- `docs/quality/gates.md`
- `docs/runbooks/distribution.md`
- `docs/plugins/catalog.md`

## What You Can Change

Contributions should generally be limited to:

- `AGENTS.md`, `CLAUDE.md`, `README.md`, `CONTRIBUTING.md`
- `.claude-plugin/marketplace.json`
- `plugins/**/.claude-plugin/plugin.json`
- `plugins/**/skills/*/SKILL.md`
- `plugins/**/commands/*.md`
- `pi-packages/**` for pi-native packages
- `docs/**`
- `scripts/**`

Do not add Diversio product application logic here. Pi extension code is allowed
only inside `pi-packages/**` and should stay harness-focused.

## Adding Or Updating A Plugin

1. Create or update the plugin shape

   ```text
   plugins/<plugin-name>/
     .claude-plugin/plugin.json
     skills/<skill-name>/SKILL.md
     commands/<command-name>.md
   ```

2. Keep manifests minimal and synchronized

   - `plugins/<plugin-name>/.claude-plugin/plugin.json` must stay valid JSON.
   - `.claude-plugin/marketplace.json` must contain a matching entry with the
     same `name`, `version`, and `source`.
   - Any plugin change requires a version bump in both files.

3. Keep skills small and portable

   - Descriptions should state purpose and a narrow activation trigger; omit
     implementation inventories, personas, and "use for anything" language.
   - `SKILL.md` should expose the outcome, decision boundaries, and a small
     router for multiple workflows. Load only the selected lane's references.
   - Keep real invariants, prerequisites, exact-target evidence, and required
     gates. Remove generic reminders, forced finding quotas, and redundant
     approval pauses for already-authorized, verified-safe work.
   - Define completion and consequential stop conditions. Reuse valid checks
     for unchanged inputs instead of repeating them for each named phase.
   - Keep shared instructions model-neutral. For model-specific updates, use
     the repo-docs skill's [source-dated guidance](plugins/repo-docs/skills/repo-docs-generator/references/model-guidance.md);
     verify newer official claims rather than treating a model label as authority.
   - Keep each changed `SKILL.md` at or below 500 lines.
   - Move long procedures into `references/` and reusable logic into `scripts/`.
   - Quote YAML frontmatter strings when they contain special characters.

4. Keep slash commands thin

   - Every skill needs at least one command under `plugins/<plugin>/commands/`.
   - Command files should invoke the skill and add only command-specific
     context; they should not duplicate the full skill body.

5. Preserve repo-local policy docs

   - Update `docs/plugins/catalog.md` when plugin inventory or slash commands
     change.
   - Update the root `README.md` only when its basic install/update/uninstall
     flow, top-level repository summary, or documentation routes change.
   - Keep complete plugin inventory and slash commands in
     `docs/plugins/catalog.md`; keep detailed installation and troubleshooting in
     `docs/runbooks/distribution.md`.
   - Update `docs/runbooks/distribution.md` when Claude Code, Pi, Codex, or
     Antigravity CLI distribution guidance changes.
   - Update `AGENTS.md` when repo-wide navigation, commands, or agent-facing
     rules change.
   - If the plugin touches code-oriented Python workflows, reflect the typing
     policy in `docs/python-typing-and-ty-best-practices.md`.

## Adding Or Updating A Pi Package

Pi-native packages live under `pi-packages/<package>/` when the workflow needs a
pi extension, TUI component, or pi-local skill that does not fit the Claude Code
marketplace plugin shape.

Keep the package `README.md`, `package.json`, `docs/runbooks/distribution.md`,
and `docs/plugins/catalog.md` in sync when commands, shortcuts, install paths, or
packaged resources change. Update the top-level `README.md` only when its shared
Pi install entrypoint or top-level package summary changes.

**When adding or removing a pi package**, update the root `package.json`
`pi.extensions` and `pi.skills` arrays so the git-based install stays accurate.
The root manifest is the single entrypoint that lets `pi install
git:github.com/DiversioTeam/agent-skills-marketplace` discover every
sub-package. If you add a package without updating the root manifest, git
install users won't see it. If a package exposes an
interactive TUI, document its keybindings in terms of Pi keybinding ids when
possible (for example, `app.message.followUp`) so custom user bindings still
make sense. Bump the package version when publishing an update rather than only
editing source files.

For local extension smoke tests, prefer `pi -e ./pi-packages/<package>` so the
package loads for the current run without mutating user or project settings.
Use `pi install -l` only when testing project-local install, `/reload`, or
settings persistence behavior.

## Validation

Run the guardrails that match your change:

```bash
bash scripts/validate-skills.sh
bash scripts/validate-skills.sh --all
jq -e . .claude-plugin/marketplace.json >/dev/null
jq -e . plugins/<plugin>/.claude-plugin/plugin.json >/dev/null
jq -e . pi-packages/<package>/package.json >/dev/null
(cd pi-packages/<package> && npm pack --dry-run --json >/tmp/<package>-pack.json)
printf '{"id":"cmds","type":"get_commands"}\n' | PI_OFFLINE=1 pi --mode rpc --no-session --no-context-files --no-extensions -e ./pi-packages/<package> --no-prompt-templates --no-skills
```

The `Validate Marketplace` GitHub workflow also checks:

- JSON parses cleanly
- marketplace plugin names are unique
- every marketplace entry has a matching `plugins/<name>` directory
- every plugin manifest name and version matches the marketplace entry
- each plugin has at least one `SKILL.md`

## Review Checklist

Before opening a PR or pushing directly:

- [ ] Plugin manifest and marketplace entry are in sync.
- [ ] Every changed skill still has at least one command wrapper.
- [ ] Changed `SKILL.md` files stay within the 500-line budget.
- [ ] `docs/plugins/catalog.md` reflects any added, removed, or renamed plugins
      and commands.
- [ ] Focused catalog/package docs reflect inventory and command changes;
      `README.md` still provides an accurate quickstart and routes to them.
- [ ] `docs/runbooks/distribution.md` still matches the supported Claude Code
      and Codex installation flows.
- [ ] `README.md` and `AGENTS.md` still point to the right docs.
- [ ] No application code or secrets were added.
