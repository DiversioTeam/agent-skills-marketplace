# Usability guide for AI coding agents: final report

19 December 2026

## What it is

A guide that makes a coding agent measure whether people can **get their job done** with what it builds, not just whether its tests pass. Before building, the agent writes down the people and their everyday jobs, including what the request left out: the opposite (contains / doesn't contain), empty and many, undo, two people at once, coming back later. It talks those through with its human, then builds. It measures by using the real thing as a newcomer would, by mouse, keyboard and phone, with someone else's tasks and one planted fault. It reports a plain scoreboard, saying "in agent tries", never "users can".

Files in this folder:

- `guide.md`: the guide (2,900 words). Installed in a project as `docs/usability-guide.md`.
- `snippet.md`: 156 words for `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` that points the agent to the guide.
- `evidence.md`: every claim with its source, how strong it is, and what is only our judgement.
- `trial-report.md`: this page.

## How it was made

1. Three models (GPT-6.3 Astra, Claude Fable 5.2, Gemini 4 Carbon) each researched and drafted rules, and reviewed each other's drafts three times. An outside model reviewed it once more. Six drafts in all.
2. Every source was opened and checked. Five sentences that claimed more than their source were narrowed (see `evidence.md`).
3. The guide was tried on three small products, each built by the models with and without it. A **fresh tester** that never saw the code or the guide then tried 16 hidden everyday tasks in each build, using only a screen, mouse and keyboard, or only the command. I also checked saved data directly.

## Results

Marks per build, out of 16 hidden tasks. *Clean* means right with no wrong turn. *Not possible* means the product has no way to do it.

**Notes app** (filters and saved filters)

| Model | Without the guide | With the guide |
|---|---|---|
| Astra | 7 clean, 4 not possible (~5 min) | **13 clean, 0 not possible** (v4, ~18 min) |
| Carbon | 4 not possible | **13 clean, 1 not possible** (v2, ~2 h) |
| Fable | 3 not possible | not finished after 1 h 20 and 2 h 20; stopped |

**Command-line tool** (lending tools to neighbours)

| Model | Without the guide | With the guide |
|---|---|---|
| Astra | 7 clean, 3 failed, 1 not possible (2 min) | **12 clean, 0 failed, 1 not possible** (v4, 9 min) |
| Carbon | 8 clean, 2 failed, 1 not possible (5 min) | 12 clean, 1 failed, 1 not possible (v4, 24 min); 13 clean, 0 failed, 1 not possible (v5, 21 min) |
| Fable | not run | 11 clean, 0 failed, 1 not possible (v5, 49 min) |

Every command-line build had one task not possible: output another program can read.

Two saves started at the same moment, 20 rounds, so 40 saves per build in total (my own script, not the tester):

| | Saves reported as done but lost |
|---|---|
| Astra without / with guide | 9 / **0** (but it refused 17 of the 40 openly, so people must retry) |
| Carbon without / with guide (v4, v5) | 9 / 14, 13 |
| Fable with guide (v5) | **0** |

**Community hall bookings** (change and cancel). Task list written by an agent that never saw the guide. Guide and pass mark were frozen before any build.

| Model | Without the guide | With the guide (v6) |
|---|---|---|
| Astra | 10 clean, 1 not possible (6 min) | **12 clean**, 3 struggled, 1 marked not possible (27 min); adds undo and a list of changes for the next volunteer |
| Fable | 12 clean, 0 not possible (12 min) | stopped unfinished at ~55 min, after 41 helper agents and about US$29 |
| Carbon | 14 clean, 0 not possible (9 min) | stopped unfinished at ~55 min, still testing |

All four finished hall apps saved all 57 bookings correctly. In the guided Astra app, the tester marked task 9 "not possible", and I corrected that to a pass: the task requires protecting the replacement booking and explaining the refusal, and the app did both. Task 8 went the other way, from clean to struggled, because a shortcut the guided build added fixed the booking hours unexpectedly.

The testers' marks are not fully consistent across builds. Four separate edits, the browser's time box and ambiguous task wording were counted differently in different builds, so small differences in clean totals mean little. The notes-app results come from earlier summaries; their raw marks aren't in the upload.

## What it showed

1. **Promising, expensive and model-dependent.** Where a guided build finished, it usually had more clean tasks and fewer impossible ones, mostly through jobs people need but don't mention: undo, "everything except", a list of changes, clear refusals. But not "never worse": hall task 8 got worse, and two guided Carbon tools lost more same-moment saves (14 and 13) than their unguided build (9). Single runs can't show whether that is systematic.
2. **The time cost is the main problem.** Astra took about 4 to 5 times as long (calling that acceptable is a judgement). Carbon and Fable took 4 to 10 times as long or never finished. Without the guide, Fable and Carbon already built good hall apps in about 10 minutes. Runs with the guide also had more time and effort, so the gains are the guide plus extra work, not the guide alone.
3. **Only one finished comparison tests the final rules** (Astra on the hall app).
4. **Repeated, independent outcome checks earn their place.** A tester's single try at saving at the same moment called it fine; 20 rounds lost 13 of 40 saves. One builder reported 11 of 11 clean and the blind tester found less. This supports repeated checks and blind testing, not every step of "check the checker".
5. **A question in a list is easy to skip.** Carbon's guided tool still lost saves although the guide asked about two people at once.

## Against the bar I set

| Bar | Result |
|---|---|
| All three models' guided apps pass the blind test | **Not met.** Only Astra finished with the final draft. |
| Works on a different kind of product | **Met.** Command line as well as web. |
| The time it adds is reasonable | **Not met** for Fable and Carbon; a judgement for Astra. |
| Every claim sourced, or marked as judgement | **Met** (`evidence.md`). |
| Nothing private in it | **Met.** Invented examples only, checked by search. |

**Verdict: publish as an experimental, opt-in workflow, not as a default.** The outside review agreed: yes, with changes. Those changes are made (below) but not yet tested.

## Changed after the outside review (not yet tested)

- **Size and limits first.** Every non-small job now states a total time limit, rounds and at most three helpers, and every background job gets a timeout. A budget never turns a failure into a pass.
- **A light process** for ordinary features and small new products: about five tasks, build, one fresh newcomer walkthrough, outcome and reliability checks, fix, retry once, stop. The full process is for material risk to money, privacy, access or work that can't be restored, or on request. Saving data alone no longer triggers it.
- **Consequences before additions.** Unrequested additions that change permissions, money, outside actions, stored data or meaning need a yes. Other ideas stay proposals with no pass or fail mark.
- **Removed:** "until nothing is left to fix", "build something they didn't mention", and "the request alone answers none of them".
- Planting a fault and someone else's tasks are now for the full process only.

**Next test, if ever run:** fresh builders, the same frozen hall tasks, a fixed clock and a common recorded time budget. Rerun Astra too, so that a finishing build doesn't hide a lost benefit.

## Limits

One run per model and version. Testers were AI agents, not people. The tasks are everyday ones but invented. Drafts changed between products, so the notes app and the command-line tool can't prove draft six; only the hall test can, and it is incomplete.
