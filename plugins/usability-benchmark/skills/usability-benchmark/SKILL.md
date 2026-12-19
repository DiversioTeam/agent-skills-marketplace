---
name: usability-benchmark
description: "Measure whether people can get their job done with what you build, not only whether tests pass. Use before building or changing anything a person sees, types, clicks, reads, waits for or runs (a screen, a command, an error message, an API, a chat reply), when asked for a usability benchmark, usability check, newcomer test or 'does this actually work for people', or to install the usability guide in a repository."
allowed-tools: Bash Read Write Edit Grep Glob
---

# Usability benchmark

Passing tests don't show that somebody got their job done. This skill makes you
write down what people must be able to do, agree it with your human, try the
real thing as a newcomer would, and report an honest scoreboard.

## Before anything else

Read `references/guide.md` (next to this file) in full. It is the source of truth for sizes,
limits, what to build unasked, the rules for a try, the marks and the
scoreboard. Don't work from this page or from memory. Re-read it when a
session resumes or older messages are trimmed.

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

When asked to install or adopt it: copy `references/guide.md` to
`docs/usability-guide.md` and append `references/snippet.md` to `AGENTS.md`
(or `CLAUDE.md` / `GEMINI.md`). Show the diff and change nothing else.

## What it is and isn't

An experimental, opt-in workflow. In trials it improved most finished
products, mainly through jobs people need but don't mention, and it made
some models much slower. See `references/trial-report.md` before promising
anything about it, and `references/evidence.md` for the sources behind each
rule.
