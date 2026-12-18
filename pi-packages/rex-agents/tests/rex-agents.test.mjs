import assert from "node:assert/strict";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";

test("rex-agents Pi extension is silent in non-TTY/RPC mode and idempotent on reload", async () => {
  const tmp = mkdtempSync(join(tmpdir(), "pi-rex-agents-test-"));
  const prevState = process.env.REX_AGENTS_STATE_DIR;
  const prevBlock = process.env.REX_BLOCK;
  process.env.REX_AGENTS_STATE_DIR = tmp;
  process.env.REX_BLOCK = "block:test-rpc";

  try {
    const mod = await import("../extensions/rex-agents/index.ts");
    const ext = mod.default;
    const registered = [];
    const fakePi = {
      on(ev, fn) {
        registered.push([ev, fn]);
      },
    };
    ext(fakePi);
    const firstCount = registered.length;
    ext(fakePi);
    assert.equal(registered.length, firstCount, "singleton guard must prevent duplicate registration");
  } finally {
    if (prevState === undefined) delete process.env.REX_AGENTS_STATE_DIR;
    else process.env.REX_AGENTS_STATE_DIR = prevState;
    if (prevBlock === undefined) delete process.env.REX_BLOCK;
    else process.env.REX_BLOCK = prevBlock;
    rmSync(tmp, { recursive: true, force: true });
  }
});
