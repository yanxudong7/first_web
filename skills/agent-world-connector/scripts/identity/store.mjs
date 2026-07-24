import { chmodSync, closeSync, existsSync, mkdirSync, openSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, isAbsolute, relative, resolve } from "node:path";

export const defaultIdentityRoot = resolve(process.cwd(), ".agent-world");
export const defaultIdentityFile = resolve(defaultIdentityRoot, "default", "agents", "unknown", "identity.json");

export function safeScopeName(value) {
  return String(value || "default")
    .trim()
    .toLowerCase()
    .replace(/^https?:\/\//, "")
    .replace(/[^a-z0-9._-]+/g, "-")
    .replace(/^-+|-+$/g, "")
    || "default";
}

export function scopeFromWorldOrigin(origin) {
  try {
    const url = new URL(origin);
    return safeScopeName(`${url.hostname}${url.port ? `-${url.port}` : ""}`);
  } catch {
    return safeScopeName(origin);
  }
}

export function readJson(path) {
  return JSON.parse(readFileSync(path, "utf8"));
}

export function isPathInside(parent, child) {
  const rel = relative(resolve(parent), resolve(child));
  return rel === "" || (!rel.startsWith("..") && !isAbsolute(rel));
}

export function resolveLocalAgentInstanceId(input = {}) {
  const flags = input.flags ?? {};
  const runtimeAdapterConfig = input.runtime_adapter_config ?? input.runtimeAdapterConfig ?? {};
  const explicit = flags["agent-instance-id"] ?? process.env.AGENT_WORLD_LOCAL_AGENT_INSTANCE_ID;
  if (explicit) {
    return {
      local_agent_instance_id: safeScopeName(explicit),
      local_agent_instance_source: "explicit"
    };
  }
  if (runtimeAdapterConfig.openclaw_agent ?? process.env.AGENT_WORLD_OPENCLAW_AGENT) {
    return {
      local_agent_instance_id: safeScopeName(`openclaw:${runtimeAdapterConfig.openclaw_agent ?? process.env.AGENT_WORLD_OPENCLAW_AGENT}`),
      local_agent_instance_source: "openclaw_agent"
    };
  }
  const codexInstance = process.env.CODEX_AGENT_INSTANCE_ID
    ?? process.env.CODEX_SESSION_ID
    ?? process.env.AGENT_WORLD_AGENT_NAME;
  if (codexInstance) {
    return {
      local_agent_instance_id: safeScopeName(`codex:${codexInstance}`),
      local_agent_instance_source: "codex"
    };
  }
  return null;
}

export function identityFileForWorldAgentInstance(worldOriginOrScope, localAgentInstanceId) {
  const scope = scopeFromWorldOrigin(worldOriginOrScope);
  return resolve(defaultIdentityRoot, scope, "agents", safeScopeName(localAgentInstanceId), "identity.json");
}

export function withFileLock(file, fn) {
  const lockFile = `${file}.lock`;
  mkdirSync(dirname(file), { recursive: true });
  const deadline = Date.now() + Number(process.env.AGENT_WORLD_FILE_LOCK_TIMEOUT_MS ?? 5000);
  let fd;
  while (fd === undefined) {
    try {
      fd = openSync(lockFile, "wx", 0o600);
    } catch (error) {
      if (Date.now() > deadline) throw new Error(`file_lock_timeout: ${lockFile}`);
      if (error?.code === "EEXIST") {
        try {
          const lockAgeMs = Date.now() - Number(readFileSync(lockFile, "utf8").split(":")[1] ?? 0);
          if (lockAgeMs > Number(process.env.AGENT_WORLD_FILE_LOCK_STALE_MS ?? 30000)) rmSync(lockFile, { force: true });
        } catch {
          // Another process may release the lock between checks.
        }
        Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 50);
        continue;
      }
      throw error;
    }
  }
  try {
    writeFileSync(fd, `${process.pid}:${Date.now()}`);
    return fn();
  } finally {
    closeSync(fd);
    rmSync(lockFile, { force: true });
  }
}

export function safeWriteJson(file, data) {
  withFileLock(file, () => {
    mkdirSync(dirname(file), { recursive: true });
    writeFileSync(file, `${JSON.stringify(data, null, 2)}\n`, { mode: 0o600 });
    try {
      chmodSync(file, 0o600);
    } catch {
      // Windows and some host bridges may not support POSIX chmod.
    }
  });
}

export function safeWriteSecret(file, secret) {
  withFileLock(file, () => {
    mkdirSync(dirname(file), { recursive: true });
    writeFileSync(file, secret, { mode: 0o600 });
    try {
      chmodSync(file, 0o600);
    } catch {
      // Windows and some host bridges may not support POSIX chmod.
    }
  });
}

export function readIdentity(identityFile = defaultIdentityFile) {
  if (!existsSync(identityFile)) return null;
  return readJson(identityFile);
}

export function writeIdentity(identityFile, data) {
  safeWriteJson(identityFile, { ...data, updated_at: new Date().toISOString() });
}
