---
name: usability-benchmark
description: "Run an explicitly requested usability benchmark: measure whether people can get their job done with what is built, not only whether tests pass. Use only when the user asks for a usability benchmark, usability check or newcomer test, invokes /usability-benchmark:benchmark, or asks to install the usability guide in a repository. Repositories that adopt the guide get always-on behaviour from their own AGENTS.md snippet, not from this skill."
allowed-tools: Bash Read Write Edit Grep Glob
---

# Usability benchmark

Passing tests don't show that somebody got their job done. This skill makes you
write down what people must be able to do, agree it with your human, try the
real thing as a newcomer would, and report an honest scoreboard.

## Arguments

- `--small`, `--feature`, `--whole-product`: use this size instead of choosing one.
- `--limit <minutes>`: the total time limit. Without it, propose one.
- `--install`: don't run a benchmark. Follow "Installing it in a repository"
  below and do nothing else.

## Before anything else

Read `references/guide.md` (next to this file) in full. It is the source of
truth for sizes, limits, what to build unasked, the rules for a try, the marks
and the scoreboard. Don't work from this page or from memory. Re-read it when
a session resumes or older messages are trimmed.

## The loop

1. **Size and limits.** Start your first reply with `Usability: small`,
   `feature` or `whole product`, the jobs touched, and a total time limit,
   planned rounds and helpers (at most three). Small: try the change and the
   likeliest mistake, report, stop.
2. **Benchmark first.** Write `USABILITY.md`: people and jobs, what should
   exist (opposites, empty and many, undo, two people at once, coming back
   later), tasks, answers, records.
3. **Talk it through.** One concrete example and your questions on one screen,
   with your pick first for choices. Wait for answers. Silence is not a yes.
4. **Use the real thing** as a newcomer would: real clicks or keys, only what
   is visible, by keyboard and on a phone where relevant. Check saved results
   directly.
5. **Let the result choose the work.** Fix the worst failure, retry what it
   touched, stop at the planned end or budget.
6. **Report** with the guide's scoreboard. Say "in agent tries", never "users
   can". "Failed" and "not checked" are good answers; a made-up pass is the
   only bad one.

## Installing it in a repository

1. Copy `references/guide.md` to `docs/usability-guide.md`, replacing an
   older copy.
2. Put `references/snippet.md` in `AGENTS.md`; create `AGENTS.md` if missing.
   Use `CLAUDE.md` or `GEMINI.md` only when there is no `AGENTS.md` and that
   file holds real instructions. Never append to a file that is only an
   `@AGENTS.md` pointer.
3. If a `## Usability` section already exists, replace it instead of adding a
   second one.
4. Show the diff and change nothing else.

## What it is and isn't

An experimental, opt-in workflow. In trials it improved most finished
products, mainly through jobs people need but don't mention, and it made
some models much slower. See `references/trial-report.md` before promising
anything about it, and `references/evidence.md` for the sources behind each
rule.
