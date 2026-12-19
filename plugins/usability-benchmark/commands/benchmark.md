---
description: Write and run a usability benchmark for a change, feature or product, then report an honest scoreboard.
argument-hint: "[task or feature] [--small | --feature | --whole-product] [--limit <minutes>] [--install]"
---

Use your `usability-benchmark` Skill.

Arguments: `$ARGUMENTS`

1. Read the skill's `references/guide.md` (in the skill's base directory) in full before planning.
2. Pick the size (honour `--small`, `--feature` or `--whole-product` if given) and state the time limit (`--limit`, else propose one), rounds and helpers.
3. For anything larger than small, write `USABILITY.md` first, show the human one concrete example and the questions, and wait for answers.
4. Build or measure as the guide says, and start every report with its scoreboard.

`--install`: instead of running a benchmark, copy `references/guide.md` to `docs/usability-guide.md` in the current repository and add `references/snippet.md` to its `AGENTS.md` (or `CLAUDE.md` / `GEMINI.md`), then show the diff. Change nothing else.
