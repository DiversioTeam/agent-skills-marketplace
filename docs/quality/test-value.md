# Test Value

Use this guide when you write, change, review, or delete tests in this
repository. It decides whether a test is worth keeping and whether it can
actually fail. [`docs/quality/gates.md`](./gates.md) covers how the validation
scripts and test suites run. Adapted from the backend's
[test value best practices](https://github.com/DiversioTeam/Django4Lyfe/blob/dev/docs/test-value-best-practices.md)
for a marketplace of workflow helpers, publishing gates, and Pi extensions.

## Main Goal

Every test should fail when real behavior breaks, and only then.

A test earns its maintenance cost when it protects observable behavior, a
safety invariant, or an independent contract, and a credible regression would
make it fail. A test that cannot fail, passes for a different reason than its
name claims, or leaks into host machine state is a cost with no benefit.

## Authoring Gate

Answer these four questions before adding a test. If you cannot answer one, do
not add it yet.

1. **What does it protect?** Name the observable behavior, safety guard, or
   contract (for example, "refuse to upload an HTML page that fails
   `check_page.py` before calling `cloudflared`").
2. **What credible regression makes it fail?** Name a concrete change, such as
   "drop the `matchesCommitTree` check" or "skip redacting tool inputs before
   JSON serialization".
3. **Why doesn't existing coverage already catch that regression?** Keep one
   primary owner test per contract at the strongest practical boundary (the CLI
   `main()` / subprocess entrypoint, registered Pi extension handler, or real
   temporary Git repository) rather than repeating it at helper and wrapper
   layers. Prefer adding a row to an existing table or `subTest` loop over
   copy-pasting a new test method.
4. **Does it need a production seam?** Do not add flags, exports, or hooks that
   only tests use. Pass real dependencies that production already accepts (a
   temporary directory, root path override, or injected command runner).

A bug regression test must fail on the pre-fix code for the intended reason and
pass after the fix.

## Junk Patterns

Every pattern below came up in this repository:

- **Cannot fail / self-comparisons.** Building the expected payload manually
  inside the test instead of invoking the production entrypoint (as
  `test_review_and_worktree_roots_are_applied` did without calling
  `resolve_review_batch.main`), or asserting only truthiness/non-crash when the
  output matters.
- **Passes for the wrong reason.**
  - A negative test stopped by an earlier guard than the one it names: setting
    `worktree_tree_hash = 'different'` in `ci-status` failed the hex-format
    check (`hasValidHashes`) and never reached `matchesCommitTree`; use a valid
    40-hex SHA so the equality guard is actually exercised.
  - Tests kept after production was simplified so their names promise behavior
    that no longer exists (for example, `agent-session` hook tests written for
    removed path-matching and shell-masking logic that kept passing only
    through the fallback scan).
- **Reads or writes host machine state.** Omitting `codex_root=empty` in
  `tests/test_agent_session.py` caused tests to scan the developer's real
  `~/.codex/sessions` directory (hundreds of megabytes, hanging >2 minutes and
  risking host-data contamination). Always isolate session roots
  (`projects_root`, `pi_root`, `codex_root`), `AGENT_SESSION_HOME`,
  `XDG_CONFIG_HOME`, and `GIT_DIR`/`GIT_WORK_TREE`, and clean up temporary
  directories created with `mkdtempSync`.
- **Silently uncollected or skipped tests.** Placing
  `if __name__ == "__main__": unittest.main()` in the middle of a test file
  skipped all later `TestCase` classes on direct execution. Keep entrypoints at
  the bottom of the file. Only skip when an optional external binary
  (`ffmpeg`/`ffprobe`, Chrome, or pinned `pi`) is absent, with a clear reason.
- **Duplicates a stronger owner or copy-pasted scenarios.** Testing an internal
  helper (`ensure_publishable`) when `main()` already owns the contract,
  repeating the same CircleCI JSON error case in a second loop, or copy-pasting
  per-repo `parse_pr_url` tests instead of one `subTest` table.
- **Oversized synthetic fixtures.** Generating 400 × 3 KB records against a
  400 KB limit took 13 seconds when 40 × 1 KB against an 80 KB limit exercises
  the exact same page-splitting and subagent-hoisting paths in under a second.
- **Brittle prose assertions.** Never assert exact Markdown prose inside
  `SKILL.md`, command wrappers, or `references/` unless a structural contract
  (frontmatter, manifest JSON, or an agent-facing CLI output format such as
  `agent-session check`) requires it.

## Retention Bar

Keep **one strong owner test per contract**, at the strongest boundary, for:

- **Catalog, manifest, and discovery integrity**: `.claude-plugin/marketplace.json`,
  per-plugin `plugin.json`, `pi-packages/*/package.json`, `SKILL.md` size
  budgets, and `skills-bridge` root precedence, filtering, reload, and real
  marketplace inventory parity.
- **Security and safety guards**:
  - `agent-session`: secret/PII redaction, credential-file and prod/staging
    output withholding, cross-repo session isolation, and PR body hook checks
    (`check_pr_hook.py` and Pi's `agent-session` extension).
  - `image-router`: explicit consent before any vision provider request, no
    silent fallback to unapproved providers, and persistence of user choice.
  - `ci-status`: CircleCI token non-forwarding, SSRF/private-IP/DNS-rebinding
    refusal, redirect blocking, and error message scrubbing.
  - `browser-walkthrough-recording`: localhost-only URL and redirect refusal,
    and keeping the Chromium sandbox enabled.
  - `cloud-agent-onboarding`: refusing to run without `CDP_PORT`, contacting
    only that port, and refusing to overwrite a non-empty composer textarea.
  - `pi-monitor`: launch-flag rejection, approval gating/timeout/abort, and
    process-group cleanup including SIGKILL escalation.
- **Publishing gates and deterministic workflow helpers**:
  - `visual-explainer`: `check_page.py` readable-page rules (matching Courage's
    gate), shipped template compliance, and TOCTOU-safe staging/auth ordering
    in `publish_internal_share.py`.
  - `agent-session`: multipart upload conflict handling, rollback, and cleanup
    debt tracking.
  - `backend-release`: `get_release_scope.py` commit/tree scope isolation
    against moving branches and inherited `GIT_*` variables.
  - `monolith-review-orchestrator`: batch path resolution, GraphQL pagination
    and deduplication, dirty worktree recreation, and review-state schema
    compatibility.
- **Pi extension behavioral invariants and error handling**: `pi-monitor` line
  buffering, rate limiting, and real Pi RPC delivery/compaction/tree cleanup;
  `ci-status` exact job identity, commit-status discovery, and local-ci receipt
  and snapshot provenance verification.
- **Real bug regressions**: any production or review-finding regression whose
  failure mode remains credible and is not already covered above.

## Deleting or Consolidating Safely

Before removing or merging a test, record:

1. Exact test name and file location.
2. What failure it can actually detect.
3. The stronger remaining owner test (read it and confirm it is not skipped).
4. Any dead test helper or production seam that becomes removable.

For any contract on the [Retention Bar](#retention-bar), prove the remaining
owner with a **mutation check**:

1. Make one targeted break in the production owner that the deleted test would
   have caught (flip a guard, swap call order, bypass a filter).
2. Run only the remaining owner test (`python3 -m unittest <dotted.path>` or
   `node --experimental-vm-modules --test --test-name-pattern="<name>" <file>`).
   It must fail for the expected assertion.
3. Restore the production file cleanly (`git diff --quiet -- <file>`).
4. If the owner test does not fail, move the missing assertion into it first
   and repeat the check; otherwise keep the old test.

When consolidating into a table or `subTest` loop, keep every distinct case and
document removed/consolidated tests and their remaining owners in the commit
message.

## Quick Smell Checks

Stop and inspect if you see any of these:

- a test that builds and asserts against local variables without calling the
  code under test
- a negative test that does not assert which guard rejected the input
- a test that omits a root/config override and touches `$HOME` or a real checkout
- `unittest.main()` placed above other test classes in the same file
- multiple near-identical test methods differing only in input rows
- a helper test duplicating a contract already enforced through `main()` or a
  registered Pi tool/command
- a multi-second test whose fixture size can be shrunk 10x without losing the
  invariant
- a test that passes when you delete or invert the production guard it names
