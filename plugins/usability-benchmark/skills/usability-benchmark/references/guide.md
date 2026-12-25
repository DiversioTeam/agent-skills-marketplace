# Build it so people can use it

Passing tests don't show that somebody got their job done. This guide is how you find out, and how you decide what to build next.

**The loop:** write down what people must be able to do → talk it through with your human → use the real thing → fix the worst problem → use it again.

## 1. Pick the size and limits

Start your first reply with `Usability: small`, `feature` or `whole product`, and name the jobs touched.

**Small:** no new behaviour or material risk. Try the changed job and the likeliest mistake, rerun any existing task it touches, report and stop.

For other work, use the **light process** in section 5, including for small new products. Use the **full process** for material risks to money, privacy, access or work that cannot readily be restored, or when requested. Saving data alone does not trigger it. The light process replaces other required steps; keep the safe-copy rules, direct outcome checks and honest records.

**Before starting, state a total time limit,** any enforceable cost limit and planned rounds. Use limits already supplied. Include planning, building, testing, repairs, helpers and waiting. Use at most three helpers in total, including their helpers. Give every background job a timeout within the remaining budget.

## 2. Write the benchmark first

Write `USABILITY.md` before you change the product, in plain sentences an outsider could follow. If it exists, add to it. Use these headings: *Scoreboard, People and jobs, What should exist, Tasks, Answers, Records*.

### People and jobs

Who uses this, and what are they trying to get done? Use the request, complaints, support messages and what people do by hand today. Write each job in their words, say where it came from, and mark every guess. Follow it from what sets it off until the last person affected can stop thinking about it. Mark the **main jobs**: the reasons people come here, and the jobs they can't afford to get wrong.

### What should exist

For each thing people work on, and each action you build, ask about:

- **the opposite:** contains / does not contain, share / stop sharing
- **nothing, one, many:** blank values, an empty list, hundreds at once
- **the edges:** before, on and after; less, equal and more
- **what people call it:** its name, not its number; part of the name; other capitals, accents or apostrophes; two things with nearly the same name
- **together:** two conditions at once; this *or* that
- **changing your mind:** cancel, undo, edit, a wrong but valid choice
- **the next step:** what people do straight afterwards
- **other people:** the receiver, someone who shouldn't see it, two people changing it at once
- **coming back:** finding it a week later and carrying on

Check consequences first. Ask before unrequested additions change permissions, money, external actions, stored data or the job's meaning, unless your human has already authorized those effects. Ask when the meaning is unclear. Otherwise build and report only small, reversible additions necessary for the agreed job.

Keep other ideas as proposals until accepted. Missing required behaviour gets a failing task; unapproved proposals get no pass or fail mark. Apply this distinction when writing tasks and receiving another tester's suggestions.

### Tasks

Give every main job a task on each way in you ship, such as the web page and the command line. Give every missing thing one too. With several jobs, make a third of the tasks chain them in one sitting: make it, share it, get it wrong, undo it, carry on. For each task write:

- **Goal:** what the person wants, in their words, without giving away the route.
- **Start:** where they really begin, such as signed out at the front page.
- **Done:** the exact result you will check, worked out without the code you're testing, and what must never happen, even for a moment.
- **Tries:** which ways, and how many times. Set this before you see results.

Run the existing tasks your change touches once before you edit. For something that plainly doesn't exist, look once, note what people do today, and move on within a couple of minutes. Write the first job's tasks in full and the rest as one line each. Write each of those in full before you build its job.

## 3. Talk it through with your human

You want to be corrected, not approved. Show a concrete example, not just a description.

For a feature or whole product, put this **in your message, on one screen**. A link to the file doesn't count.

0. The size line (`Usability: feature`, light or full process) and your time limit, rounds and helpers, from section 1.
1. The people and their jobs in order, with main jobs and guesses marked.
2. One main job step by step, with the words they'd see and the result that counts as done.
3. What happened when you tried today's version, if there is one.
4. What you'll build that they didn't mention, and each thing you'd leave out, by name.
5. What must never happen, and what you can't test.

Then ask at most four questions, only where the answer changes what you build or test:

- **About what happens,** ask openly and never hint at the answer: "Tell me about the last time someone did this. Where did they get stuck?"
- **About a choice,** give lettered options, your pick first, with what each costs, so they can reply "1A, 2B".

Never ask what you could find out yourself, whether the keyboard should work, or "does this look right?"

**Then end your turn and wait,** unless your human already answered these points. Later, dropping a task or making it easier always needs a yes to that exact thing. Any other question holds up only the part it is about; the rest goes on.

**If nobody can reply,** because a script started you or you were told not to ask, post the same screen, go with your own picks, and build in a safe copy. Publish nothing, message nobody, and widen nobody's access. Put "Benchmark not agreed yet" under every scoreboard. A quiet chat is not a yes.

Turn each answer into a task, a limit or a "must never happen". Write it under Answers with the date, and tell them what changed.

## 4. Use the real thing

**Build the most important job first, end to end, and try it before you build the next.** Show your human what happened and carry on.

Use the real browser, app, terminal or chat box, on a safe copy with made-up data. Reset before each try and check the starting point. Never risk anyone's real work, money or privacy. Reading code, or a picture of a screen you didn't operate, isn't a try. If you can't operate it, mark it "Not checked" and give your human the tasks.

### Don't let your tool cheat for you

Some test tools press transparent buttons, read hidden labels, scroll by themselves and wait out a delay. These four rules are for every tester, including helpers:

- Choose only from what is on the visible screen. Look at a picture of it after every step.
- Scroll yourself. Use real clicks. Never force one.
- Send keys to wherever the focus already is. Never tell the tool which control should receive them.
- If the tool did something a person couldn't, that step proves nothing. Do it again the ordinary way.

### Try each main job three ways

1. **As a newcomer, who must be someone else,** with a mouse or by touch. Start a fresh agent in an empty folder that can't see your conversation, the code or earlier tries. Give it the goal, the start, the help a real person would have, the four rules above, and these:

   > Before each step, say what you expect. If the words are unclear, say you're guessing and pick as someone in a hurry would. After the third wrong turn, stop and say you're stuck. At the end, say what happened and how you know.

   Check its log for anything it shouldn't have read. If you can't start one, do this try yourself and write "Separate newcomer: not checked".
2. **By keyboard alone,** from start to finish, if it has a screen on a computer.
3. **As someone who does it every day,** with hundreds of items, duplicates, long names, blanks and accents.

Across the tasks, also check:

- **Waiting:** does something respond within a second? Past ten seconds, is there progress and a way to stop? Does a second click do it twice?
- **Words:** do buttons say what they'll do ("Delete 3 files", not "OK")? Do errors say what happened and what to do next, and keep what was typed? Is every sentence still true after the button is pressed?
- **Interruptions:** go back, reload, lose the connection, sign in again. Is the work still there?
- **Small screen, large text:** can everything be reached, with nothing cut off?
- **Before committing:** is it clear who will see it, what it costs and whether it can be undone?

**Check the result itself,** not the message saying it worked: open the file, look as the receiver, look as someone who shouldn't have access. Check what happened on the way too.

### Mark it and keep the record

- **Failed:** wrong result, harm, stuck, needed a hint, or the person couldn't tell whether it worked.
- **Struggled:** right in the end, but with a wrong turn, a guess between unclear words, an avoidable error, a wait with no sign of life, or needless work, such as typing something twice or tabbing past every row.
- **Clean:** none of these.
- **Not checked:** say exactly what you lacked. Something you could set up yourself isn't a reason.
- **Void:** your own tool broke the try. Keep the proof and run it again.

Write the record as you go, and save the pictures or terminal text with it. Without them it's "Not checked".

```
Task 7, round 3, version 18. Separate newcomer agent, mouse and typing.
Told:     "Next Tuesday's visit is off. The later ones are still on."
Did:      opened the visit → chose "Cancel series", expecting one visit
          → saw a warning about 11 visits, went back → "This visit only"
Result:   Tuesday cancelled, later visits kept (checked in the calendar)
Effort:   7 clicks, 1 wrong turn
Mark:     Struggled. Two choices with nearly the same words.
Evidence: usability-runs/r3/task-7/
```

**Count in rounds.** A round is every task, tried as often as planned, on one version. Every try counts. An extra try can reveal a problem; it can't erase one. A task passes when every planned try is Clean or Struggled, and is clean when every one is Clean. A job passes when all its tasks do. A pass counts only for the version it was tried on. After a change, the rest are "not retried". Compare rounds only on tasks in both.

## 5. Let the result choose the work

Put this at the top of `USABILITY.md` and of every report, from your records only:

```
NOT USABLE YET: a keyboard user gets stuck choosing a date (task 12)
Next:                 task 12, because it blocks a main job
Main jobs that pass:  4 of 5    (round 1: 1 of 5)

All tasks that pass:  14 of 20  (round 1: 7 of the same 20)
Clean, no struggle:   9 of 20   (round 1: 2 of 20)
Built unasked:        "does not contain" on every filter
Left out:             bulk edit (agreed 4 May); print view (not agreed)
Not checked:          screen reader; real people
Based on:             round 3, version 18; 60 tries by agents, 0 by people
Checks:               benchmark agreed 4 May; planted fault caught by task 6
```

The first line is one of these, and no number below can change it:

- **NOT USABLE YET:** on this version, a main job fails or is missing, work was lost, something was sent, paid or deleted by mistake, someone saw what they shouldn't, the keyboard got stuck, or the person couldn't tell whether it worked. Name the problem and its task.
- **NOT CHECKED YET:** no such problem, but a main job, or a required way of doing it, hasn't been tried on this version.
- **WORKS IN AGENT TRIES, STILL NEEDS WORK:** every main job passes, but something else fails, struggles, isn't agreed, or could be checked and isn't. Name the worst.
- **CLEAN IN AGENT TRIES, NOW TRY IT WITH PEOPLE:** every task is clean on the version you're handing over.

Count tasks. Give no percentage and no single score.

**Always work on the highest of these:**

1. Harm, and anything unknown that could hide harm.
2. Main jobs that fail.
3. Missing things and other failing tasks, in the order your human ranked the jobs.
4. Anything you could check but haven't.
5. Struggles: the most wrong turns, keys or clicks, the longest wait, the most confusing words.

Before each change, name the task and say what should get better. Afterwards try that task and its neighbours again. If it didn't help, find out why before adding more.

**Light process:** write about five tasks for the main jobs and necessary gaps; resolve consequential uncertainty; build; run one fresh newcomer walkthrough of those jobs; check outcomes, relevant keyboard and accessibility paths, and applicable reliability checks from section 7; fix failures; retry affected tasks once. Keep the scoreboard and evidence. Skip planted faults and extra full rounds. "Once" limits walkthroughs, not repeated reliability checks.

**Full process:** use the planned rounds within the same budget. Stop at the planned end or when the budget is exhausted. Report remaining failures, skipped checks and results from earlier versions. A budget never turns a failure or an unchecked task into a pass.

## 6. Check the checker

You wrote the tasks, ran them and marked them, so your own "all clean" is weak evidence.

- **Someone else's tasks** (full process), before handing over: ask a fresh agent that knows only the people and the original request, not your build, to write five everyday jobs. Open them only when you measure. Anything the product can't do goes on the scoreboard.
- **Plant one fault** (full process) before handing over. In a throwaway copy, make one result wrong while the screen still says it worked, such as a filter that lets one wrong row through. Run the tasks that touch it, unchanged, and write which one caught it. If none did, fix the benchmark first. Then delete the copy. These tries belong to no round.
- **Both directions.** A check must reject a wrong, partial or empty result, and accept a right one reached another way. If it misjudges, fix it and take back every result it gave.
- **People.** Say "14 of 20 tasks in agent tries", never "users can". Never answer a survey for anyone. As soon as a main job works, ask your human for a few people who do that job. Watch without helping, and ask what they expected, what happened and how they know. What they trip over becomes a task, and stays open until people confirm the fix.
- "Failed" and "not checked" are good answers. A made-up pass is the only bad one.
- **Read-only artifact/screenshot review helpers:** if you use an outside read-only agent (no shell or glob) to critique saved screenshots or design artifacts, always pass the exact list of every file path in its prompt, stage a `.git`-free folder when running Antigravity (a denied `.git` read cancels the turn), and instruct it: *"Do not guess filenames. After 2 missing-file errors, stop and reply `BLOCKED: <path>`. Quote one visible piece of text from every file you open."* Discard any critique that opens fewer files than listed or omits proof-of-sight. A file or screenshot review is **never** a usability try and never earns a scoreboard mark.

## 7. What changes with the kind of product

- **Anything that saves:** make two different changes at the same moment, ten times over. Afterwards both are there, or one of them clearly said it wasn't saved. Then stop it halfway through a save: nothing saved earlier may be lost. This is a required task, even for a tool one person uses.
- **Command line:** the newcomer gets the command's name and finds its help. Deleting asks first or offers a dry run. Scripts get output a program can read, correct exit codes and no surprise questions.
- **API:** the newcomer gets the public docs and normal access. Count the calls, errors and lookups before the first *useful* result. A retry is safe.
- **Assistant or chat:** ask each thing five times in new conversations, worded as people write: short, vague, misspelled, two requests in one. All five must pass. It fails if it claims something it didn't do, names a button that isn't there, or explains how to do a thing it could simply have done. Include a change of mind halfway, "undo that", and something it can't do.
- **Phone:** touch only, with the on-screen keyboard open. Say which device or simulator.
- **Accessibility:** check large text, contrast and visible focus across the whole job. A list of labels doesn't show what a screen reader says. Use one, choosing by what it announces, or write "Not checked".
