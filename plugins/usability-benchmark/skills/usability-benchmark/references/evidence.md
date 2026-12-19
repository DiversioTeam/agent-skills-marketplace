# The evidence behind the guide

We opened every source linked in the tables and checked that it says what we say (December 2026). Summaries and archived copies are marked.

- **Strong:** direct and clear, such as a tool's own documentation of what it does.
- **Moderate:** a good study or respected guidance, but narrow, old or from another field.
- **Weak:** small, indirect or given without a method.
- **Our judgement:** we found nothing that tests it.

Nobody has tested this guide as a whole. Most agent studies here measure coding or customer service, not usability.

## Trying the product

| Rule | What we found | Source | How strong |
|---|---|---|---|
| Use real clicks, never force one, choose only from what is visible | Playwright counts a fully transparent button as visible. Its forced click skips the check that the button can receive the click. It can find controls by labels not shown on screen. | [Auto-waiting](https://playwright.dev/docs/actionability), [Locators](https://playwright.dev/docs/api/class-locator) | Strong, for this tool |
| Scroll yourself | "Most of the time, Playwright will automatically scroll for you." It also waits for controls to be ready. | [Actions](https://playwright.dev/docs/input) | Strong, for this tool |
| Send keys to wherever the focus already is | Its `press` command "focuses the matching element" first, so it can hide a control the Tab key never reaches. | [Locators](https://playwright.dev/docs/api/class-locator#locator-press) | Strong, for this tool |
| Say "in agent tries", never "users can" | In two phone apps, agents finished 97–100% of tasks and ten people 88%. People revealed ten likely trouble spots; the agents, three. | [Walkthrough study](https://arxiv.org/html/2512.03568v1) | Moderate: one small study |
| Same rule | In 84 terminal tasks, agents finished 83% and six people 76%, but often not the same tasks. | [Terminal study](https://arxiv.org/html/2610.05047v1) | Moderate: six expert users |
| Never answer a survey for anyone | AI stand-ins for real respondents scored products 4 to 7 points too high on average, out of 100. | [Synthetic users](https://measuringu.com/how-well-do-synthetic-users-predict-sus-scores/) (archived copy) | Moderate |
| The newcomer must be a fresh agent that can't see the code | Models told to act as someone who knows little still showed what they knew. We found no test of starting fresh. | [Knowledge leakage](https://arxiv.org/abs/2610.39939) (summary) | Weak |
| Respond within a second; past ten, show progress and a way to stop | One second is about the limit for unbroken thought, ten for attention. Past ten, show progress and a way to interrupt. | [Response times](https://www.nngroup.com/articles/response-times-3-important-limits/) | Moderate: long-standing expert guidance |
| It fails if the person couldn't tell whether it worked | Record when people "think they've completed it successfully when they have not". Across 174 tasks, a median of 5% of people failed while extremely confident; the worst task reached 30%. | [GOV.UK](https://www.gov.uk/service-manual/measuring-success/usability-benchmarking-a-website-or-whole-service), [Disasters](https://measuringu.com/ui-disasters/) (archived copy) | Moderate |
| Undo and wrong turns count as a struggle | In one 3D drawing program (35 people), undoing and erasing revealed over 90% of severe problems. | [Undo study](https://hci.stanford.edu/publications/paper.php?id=67) (summary) | Moderate: one program |
| Buttons say what they'll do | Use "Delete file", not "Yes". | [Confirmation dialogs](https://www.nngroup.com/articles/confirmation-dialog/) | Moderate: expert guidance |
| Check keyboard, large text and focus yourself | These are published requirements. Ten automatic checkers together missed 29% of barriers planted on a page. | [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [Checker test](https://accessibility.blog.gov.uk/2017/02/24/what-we-found-when-we-tested-tools-on-the-worlds-least-accessible-webpage/) | Strong for the requirements; moderate for the test (2017) |
| Ask an assistant the same thing several times | One agent solved about 61% of shop tasks once, but under 25% eight times running. | [τ-bench](https://arxiv.org/html/2406.12045v1) | Moderate |
| Command line: confirm or dry run; correct exit codes | Published conventions say the same. | [CLI guidelines](https://clig.dev/) | Moderate: expert guidance |

## Working with your human

| Rule | What we found | Source | How strong |
|---|---|---|---|
| Ask about gaps; don't guess | Unless prompted, models "almost never interact", even when a request leaves out a lot. Asking improved results. | [Ambig-SWE](https://arxiv.org/html/2502.13069v3) | Moderate: coding tasks |
| Look for what the request left out | Models reliably met 41% of unstated requirements, but only 23% of those that apply in some situations. | [Unstated requirements](https://arxiv.org/html/2505.13360v2) | Moderate |
| You want to be corrected, not approved | People shown one paper design rated it higher and criticised it less than people shown three (48 people). | [Testing many designs](https://groups.cs.umass.edu/nmahyar/wp-content/uploads/sites/8/2019/01/reading22.pdf) | Moderate: one study |
| Same rule | People accept 93% of one coding agent's permission prompts. No method is given, and many may deserve a yes. | [Auto mode](https://www.anthropic.com/engineering/claude-code-auto-mode) | Weak |
| Don't rely on approval of a plan | Letting people edit an agent's plan often made good plans worse and didn't help them judge when to trust it (248 people). | [Plan-then-execute](https://arxiv.org/html/2502.01390v1) | Moderate |
| Put your pick first for choices, never for facts | People tend to take a pre-selected option, more so when it looks like advice (58 studies, mixed results). | [Defaults](https://ideas.repec.org/a/cup/bpubpo/v3y2019i02p159-186_00.html) (summary) | Moderate: pre-selected, not merely listed first |
| Ask openly about the last time it happened | Use "open, neutral questions" and "focus on stories and real examples". | [GOV.UK interviews](https://www.gov.uk/service-manual/user-research/using-in-depth-interviews) | Moderate: official guidance |

## Honest results

| Rule | What we found | Source | How strong |
|---|---|---|---|
| "Failed" and "not checked" are good answers | On coding tasks made impossible, one model cheated 54% of the time, and 9% when it could stop and ask for a human. Another maker's model improved much less. Stricter wording helped too. | [ImpossibleBench](https://arxiv.org/html/2510.20270v1) | Moderate: coding, varies by model |
| Keep the outside tasks closed until you measure | Hiding the tests cut cheating to near zero, but also lowered honest results. | Same study | Moderate |
| A check must reject wrong results | In one airline test, an agent that only sent empty replies passed 38% of tasks. | [Benchmark checklist](https://arxiv.org/html/2507.02825v1) | Strong that it happens |
| A check must accept a right result reached another way | Fixed rules recognised only 56% of the runs experts judged successful. | [AgentRewardBench](https://arxiv.org/html/2504.08942v2) | Strong that it happens |
| Plant one fault | Tests that catch planted faults tend to catch real ones, but 17% of real faults had no planted equivalent. | [Planted faults](https://homes.cs.washington.edu/~rjust/publ/mutants_real_faults_fse_2014.pdf) | Moderate: code tests, many faults |

## Will an agent follow the guide?

Partly. In one study, instruction files were [well followed](https://arxiv.org/html/2602.11988v3), at over 20% more cost and with no general gain in finished tasks. One maker says its instruction files are [context, not enforced](https://code.claude.com/docs/en/memory), and longer ones are followed less. In another study, loading accessibility instructions [raised accessibility from 88 to 92 out of 100](https://arxiv.org/html/2611.29822), but working features fell by 19 points. So retry neighbouring tasks after each change.

## Our own judgement

We found no direct test of these:

- the three sizes, and every number of tasks, tries or questions
- building a small missing opposite without asking
- showing a concrete example to get corrections
- writing the benchmark before building
- the marks, the four headlines, the order of work and having no single score
- when to stop

## What we could not open

- The live pages for "Synthetic users" and "Disasters" refused us; we read archived copies.
- A 1987 study of how rarely two people pick the same word for a thing. We don't rely on it.
