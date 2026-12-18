import assert from "node:assert/strict";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";

test("rex-agents Pi extension deduplicates per API instance and re-registers cleanly across /reload", async () => {
  const tmp = mkdtempSync(join(tmpdir(), "pi-rex-agents-test-"));
  const prevState = process.env.REX_AGENTS_STATE_DIR;
  const prevBlock = process.env.REX_BLOCK;
  process.env.REX_AGENTS_STATE_DIR = tmp;
  process.env.REX_BLOCK = "block:test-rpc";

  try {
    const mod = await import("../extensions/rex-agents/index.ts");
    const ext = mod.default;

    const makeFakePi = () => {
      const handlers = new Map();
      return {
        handlers,
        on(ev, fn) {
          const list = handlers.get(ev) || [];
          list.push(fn);
          handlers.set(ev, list);
        },
        count() {
          let total = 0;
          for (const list of handlers.values()) total += list.length;
          return total;
        },
      };
    };

    // 1. Same API instance called twice -> no duplicate listener registration
    const firstPi = makeFakePi();
    ext(firstPi);
    const firstCount = firstPi.count();
    assert.equal(firstCount, 4, "expected session_start, agent_start, agent_end, and session_shutdown handlers");
    ext(firstPi);
    assert.equal(firstPi.count(), firstCount, "per-API guard must prevent duplicate registration on the same API");

    // 2. Teardown via session_shutdown followed by a fresh /reload API instance
    for (const fn of firstPi.handlers.get("session_shutdown") || []) fn({}, {});
    const reloadedPi = makeFakePi();
    ext(reloadedPi);
    assert.equal(reloadedPi.count(), 4, "reloaded Pi API instance must receive fresh lifecycle handlers");

    // 3. Even without prior session_shutdown, a new API instance still registers fresh handlers
    const secondReloadPi = makeFakePi();
    ext(secondReloadPi);
    assert.equal(secondReloadPi.count(), 4, "subsequent reload API instance must receive fresh lifecycle handlers");
  } finally {
    if (prevState === undefined) delete process.env.REX_AGENTS_STATE_DIR;
    else process.env.REX_AGENTS_STATE_DIR = prevState;
    if (prevBlock === undefined) delete process.env.REX_BLOCK;
    else process.env.REX_BLOCK = prevBlock;
    rmSync(tmp, { recursive: true, force: true });
  }
});
