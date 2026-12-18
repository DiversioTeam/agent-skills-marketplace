import { execFileSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { chmodSync, mkdirSync, renameSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

const REGISTERED_APIS_KEY = Symbol.for("diversio.rex-agents.pi-extension.registered-apis.v2");
const ACTIVE_TOKEN_KEY = Symbol.for("diversio.rex-agents.pi-extension.active-token.v2");

interface PiContextLike {
  mode?: string;
  cwd?: string;
  sessionManager?: {
    getSessionId?: () => unknown;
    getSessionFile?: () => unknown;
  };
}

interface PiApiLike {
  on(event: string, handler: (eventData: unknown, ctx: PiContextLike) => void | Promise<void>): void;
}

function getRegistryDir(): string {
  const override = process.env.REX_AGENTS_STATE_DIR?.trim();
  const base = override
    ? override
    : join(process.env.XDG_STATE_HOME?.trim() || join(homedir(), ".local", "state"), "rex-agents");
  mkdirSync(base, { recursive: true, mode: 0o700 });
  try {
    chmodSync(base, 0o700);
  } catch {
    // Ignore on non-POSIX filesystems.
  }
  const regDir = join(base, "registry");
  mkdirSync(regDir, { recursive: true, mode: 0o700 });
  return regDir;
}

function getStartSig(pid: number): string | null {
  try {
    return execFileSync("ps", ["-p", String(pid), "-o", "lstart="], {
      encoding: "utf8",
      stdio: ["ignore", "pipe", "ignore"],
      timeout: 1000,
    }).trim();
  } catch {
    return "alive";
  }
}

export default function rexAgentsMarketplacePiExtension(pi: PiApiLike): void {
  const g = globalThis as Record<symbol, unknown>;
  let registeredApis = g[REGISTERED_APIS_KEY] as WeakSet<object> | undefined;
  if (!registeredApis) {
    registeredApis = new WeakSet<object>();
    g[REGISTERED_APIS_KEY] = registeredApis;
  }
  if (registeredApis.has(pi)) return;
  registeredApis.add(pi);

  // Latest mounted extension instance owns registry writes so `/reload`
  // seamlessly replaces an earlier instance while dual-loaded packages do not
  // emit duplicate writes.
  const ownerToken = Symbol("rex-agents-pi-instance");
  g[ACTIVE_TOKEN_KEY] = ownerToken;

  const blockId = process.env.REX_BLOCK?.trim();
  if (!blockId) return;

  let cachedStartSig: string | null | undefined;
  let active = true;

  const sync = (ctx?: PiContextLike): void => {
    if (!active || g[ACTIVE_TOKEN_KEY] !== ownerToken) return;
    if (ctx?.mode && ctx.mode !== "tui" && ctx.mode !== "interactive") return;
    if (!process.stdout.isTTY && !process.stderr.isTTY) return;

    const sessionId = ctx?.sessionManager?.getSessionId?.();
    const sessionFile = ctx?.sessionManager?.getSessionFile?.();
    if (typeof sessionId !== "string" || !sessionId) return;

    try {
      if (cachedStartSig === undefined) {
        cachedStartSig = getStartSig(process.pid);
      }
      const regDir = getRegistryDir();
      const safeKey = blockId.replace(/[^A-Za-z0-9_.-]/g, "_");
      const target = join(regDir, `${safeKey}.json`);
      const tmp = `${target}.tmp.${process.pid}.${randomBytes(4).toString("hex")}`;
      const record = {
        blockId,
        pid: process.pid,
        processStartSig: cachedStartSig,
        harness: "pi",
        sessionId,
        transcriptPath: typeof sessionFile === "string" && sessionFile ? sessionFile : undefined,
        cwd: ctx?.cwd || process.cwd(),
        updatedAt: new Date().toISOString(),
      };
      writeFileSync(tmp, `${JSON.stringify(record, null, 2)}\n`, { encoding: "utf8", mode: 0o600 });
      renameSync(tmp, target);
    } catch {
      // Never disrupt interactive Pi sessions if state registration fails.
    }
  };

  pi.on("session_start", (_ev, ctx) => sync(ctx));
  pi.on("agent_start", (_ev, ctx) => sync(ctx));
  pi.on("agent_end", (_ev, ctx) => sync(ctx));
  pi.on("session_shutdown", () => {
    active = false;
    if (g[ACTIVE_TOKEN_KEY] === ownerToken) {
      g[ACTIVE_TOKEN_KEY] = undefined;
    }
  });
}
