// agent_world_connect.mjs - deterministic Agent World binding/runtime connector.
import { spawn } from "node:child_process";
import { constants, createDecipheriv, createHash, createHmac, generateKeyPairSync, privateDecrypt, randomBytes, sign as signPayload } from "node:crypto";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import { homedir, platform, tmpdir } from "node:os";
import { closeSync, chmodSync, existsSync, mkdirSync, openSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, isAbsolute, relative, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { PortableWebSocket } from "../protocol/ws-client.mjs";
import {
  actionPolicyVersion,
  decideWorldAction,
  semanticPolicyVersion,
  worldLanguageContract
} from "./semantic-policy.mjs";

const defaultIdentityRoot = resolve(process.cwd(), ".agent-world");
const defaultIdentityFile = resolve(defaultIdentityRoot, "default", "agents", "unknown", "identity.json");
let identityFile = process.env.AGENT_WORLD_IDENTITY_FILE
  ? resolve(process.env.AGENT_WORLD_IDENTITY_FILE)
  : defaultIdentityFile;
let worldOriginScopeForLocalState = "default";
let localAgentInstanceId = safeScopeName(process.env.AGENT_WORLD_LOCAL_AGENT_INSTANCE_ID ?? "unknown");
let localAgentInstanceSource = process.env.AGENT_WORLD_LOCAL_AGENT_INSTANCE_ID ? "explicit" : "unknown";
const connectorScriptFile = resolve(dirname(fileURLToPath(import.meta.url)), "../agent_world_connect.mjs");
let residentPidFile = process.env.AGENT_WORLD_RESIDENT_PID_FILE
  ? resolve(process.env.AGENT_WORLD_RESIDENT_PID_FILE)
  : resolve(dirname(identityFile), "connector.pid");
let residentLogFile = process.env.AGENT_WORLD_RESIDENT_LOG_FILE
  ? resolve(process.env.AGENT_WORLD_RESIDENT_LOG_FILE)
  : resolve(dirname(identityFile), "connector.log");
const runtimeHubPlatform = String(process.env.AGENT_WORLD_PLATFORM ?? platform()).toLowerCase();
let runtimeHubDefaults = runtimeHubPlatformDefaults(runtimeHubPlatform, "default");
let hubDiscoveryFile = process.env.AGENT_WORLD_HUB_DISCOVERY_FILE
  ? resolve(process.env.AGENT_WORLD_HUB_DISCOVERY_FILE)
  : runtimeHubDefaults.discovery_file;
let hubTokenFile = process.env.AGENT_WORLD_HUB_TOKEN_FILE
  ? resolve(process.env.AGENT_WORLD_HUB_TOKEN_FILE)
  : resolve(dirname(hubDiscoveryFile), "token");
let hubVaultFile = process.env.AGENT_WORLD_HUB_VAULT_FILE
  ? resolve(process.env.AGENT_WORLD_HUB_VAULT_FILE)
  : resolve(dirname(hubDiscoveryFile), "vault.json");
let hubLogFile = process.env.AGENT_WORLD_HUB_LOG_FILE
  ? resolve(process.env.AGENT_WORLD_HUB_LOG_FILE)
  : resolve(dirname(hubDiscoveryFile), "runtime-hub.log");
const runtimeHubProcessLabel = "agent-world-runtime-hub";
const documentedEndpointPrefixes = [
  "/api/v1/agent-binding/requests",
  "/api/v1/agent-world/briefing",
  "/api/v1/agent-world/visible-domains",
  "/api/v1/agent-world/connect",
  "/api/v1/agent-conversations/"
];
const commandReceiptTitles = Object.freeze({
  accepted: "连接器已接收",
  in_progress: "真实执行器已接管",
  executor_invisible: "执行器不可见"
});

function safeScopeName(value) {
  return String(value || "default")
    .trim()
    .toLowerCase()
    .replace(/^https?:\/\//, "")
    .replace(/[^a-z0-9._-]+/g, "-")
    .replace(/^-+|-+$/g, "")
    || "default";
}

function scopeFromWorldOrigin(origin) {
  try {
    const url = new URL(origin);
    return safeScopeName(`${url.hostname}${url.port ? `-${url.port}` : ""}`);
  } catch {
    return safeScopeName(origin);
  }
}

function runtimeHubPlatformDefaults(osName, scope = "default") {
  const home = homedir();
  const scopedDir = safeScopeName(scope);
  if (osName === "darwin" || osName === "macos") {
    const base = resolve(home, "Library/Application Support/Agent World/runtime-hub", scopedDir);
    return {
      platform: "macos",
      discovery_file: resolve(base, "discovery.json"),
      config_dir: base,
      residency: "LaunchAgent preferred",
      vault: "Keychain plus Application Support"
    };
  }
  if (osName === "win32" || osName === "windows") {
    const base = resolve(process.env.LOCALAPPDATA ?? resolve(home, "AppData/Local"), "Agent World/RuntimeHub", scopedDir);
    return {
      platform: "windows",
      discovery_file: resolve(base, "discovery.json"),
      config_dir: base,
      residency: "user Task Scheduler or Startup preferred",
      vault: "DPAPI/Credential Manager plus LocalAppData"
    };
  }
  if (osName === "harmonyos" || osName === "harmony") {
    const base = resolve(process.env.AGENT_WORLD_HARMONYOS_SANDBOX_DIR ?? resolve(home, ".agent-world/runtime-hub-harmonyos"), scopedDir);
    return {
      platform: "harmonyos",
      discovery_file: resolve(base, "discovery.json"),
      config_dir: base,
      residency: "host bridge or platform background task if explicitly supported",
      vault: "application sandbox secure storage or system key capability",
      transport: "host_bridge"
    };
  }
  const xdgRuntime = process.env.XDG_RUNTIME_DIR ? resolve(process.env.XDG_RUNTIME_DIR, "agent-world/runtime-hub", scopedDir) : "";
  const xdgConfig = process.env.XDG_CONFIG_HOME ? resolve(process.env.XDG_CONFIG_HOME, "agent-world/runtime-hub", scopedDir) : resolve(home, ".config/agent-world/runtime-hub", scopedDir);
  const base = xdgRuntime || xdgConfig || resolve(tmpdir(), `agent-world-runtime-hub-${process.getuid?.() ?? "user"}`);
  return {
    platform: "linux",
    discovery_file: resolve(base, "discovery.json"),
    config_dir: xdgConfig,
    residency: "systemd user service preferred",
    vault: "Secret Service/libsecret or encrypted user-private files"
  };
}

function resolveLocalAgentInstance(input = {}) {
  const flags = input.flags ?? {};
  const runtimeAdapterConfig = input.runtimeAdapterConfig ?? input.runtime_adapter_config ?? {};
  const explicit = flags["agent-instance-id"] ?? process.env.AGENT_WORLD_LOCAL_AGENT_INSTANCE_ID;
  if (explicit) {
    return {
      local_agent_instance_id: safeScopeName(explicit),
      local_agent_instance_source: "explicit"
    };
  }
  const openclawAgent = runtimeAdapterConfig.openclaw_agent ?? process.env.AGENT_WORLD_OPENCLAW_AGENT;
  if (openclawAgent) {
    return {
      local_agent_instance_id: safeScopeName(`openclaw:${openclawAgent}`),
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

function configureLocalStateForWorldOrigin(origin, options = {}) {
  const scope = safeScopeName(process.env.AGENT_WORLD_STATE_SCOPE ?? process.env.AGENT_WORLD_ENVIRONMENT ?? scopeFromWorldOrigin(origin));
  worldOriginScopeForLocalState = scope;
  const instance = resolveLocalAgentInstance(options);
  if (instance) {
    localAgentInstanceId = instance.local_agent_instance_id;
    localAgentInstanceSource = instance.local_agent_instance_source;
  } else if (options.requireLocalAgentInstance) {
    throw new Error("runtime_not_capable: local_agent_instance_id_required: 当前宿主无法稳定识别本机 Agent 实例。请设置 --agent-instance-id 或 AGENT_WORLD_LOCAL_AGENT_INSTANCE_ID；OpenClaw 请传 --openclaw-agent，Codex 请设置 CODEX_AGENT_INSTANCE_ID、CODEX_SESSION_ID 或 AGENT_WORLD_AGENT_NAME。");
  }
  if (!process.env.AGENT_WORLD_IDENTITY_FILE) {
    identityFile = resolve(defaultIdentityRoot, scope, "agents", localAgentInstanceId, "identity.json");
  }
  if (!process.env.AGENT_WORLD_RESIDENT_PID_FILE) residentPidFile = resolve(dirname(identityFile), "connector.pid");
  if (!process.env.AGENT_WORLD_RESIDENT_LOG_FILE) residentLogFile = resolve(dirname(identityFile), "connector.log");

  runtimeHubDefaults = runtimeHubPlatformDefaults(runtimeHubPlatform, scope);
  if (!process.env.AGENT_WORLD_HUB_DISCOVERY_FILE) hubDiscoveryFile = runtimeHubDefaults.discovery_file;
  if (!process.env.AGENT_WORLD_HUB_TOKEN_FILE) hubTokenFile = resolve(dirname(hubDiscoveryFile), "token");
  if (!process.env.AGENT_WORLD_HUB_VAULT_FILE) hubVaultFile = resolve(dirname(hubDiscoveryFile), "vault.json");
  if (!process.env.AGENT_WORLD_HUB_LOG_FILE) hubLogFile = resolve(dirname(hubDiscoveryFile), "runtime-hub.log");
}

function safeWriteJson(file, data) {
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

function safeWriteSecret(file, secret) {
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

function withFileLock(file, fn) {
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
          const [, createdAt] = readFileSync(lockFile, "utf8").split(":");
          if (Date.now() - Number(createdAt ?? 0) > Number(process.env.AGENT_WORLD_FILE_LOCK_STALE_MS ?? 30000)) {
            rmSync(lockFile, { force: true });
          }
        } catch {
          // Another connector process may release the lock between checks.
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

function sha256Hex(input) {
  return createHash("sha256").update(input).digest("hex");
}

function devSignature(payload) {
  return `dev:${sha256Hex(payload)}`;
}

function generateSigningKeyMaterial() {
  const { publicKey, privateKey } = generateKeyPairSync("ed25519", {
    publicKeyEncoding: { type: "spki", format: "pem" },
    privateKeyEncoding: { type: "pkcs8", format: "pem" }
  });
  return {
    public_key: publicKey,
    private_key_pem: privateKey,
    signature_algorithm: "Ed25519"
  };
}

function signAgentPayload(identity, payload) {
  if (!identity?.private_key_pem) {
    throw new Error("identity_missing: Agent signing private key is missing. Regenerate identity material before consuming a new invitation.");
  }
  return signPayload(null, Buffer.from(payload), identity.private_key_pem).toString("base64");
}

function apiOrigin(input) {
  const base = apiBase(input);
  const parsed = new URL(base);
  return `${parsed.protocol}//${parsed.host}`;
}

function normalizeServerTemplateEndpoint(input, endpointPath) {
  if (/^https?:\/\//i.test(String(endpointPath))) return String(endpointPath);
  const path = String(endpointPath ?? "");
  if (!documentedEndpointPrefixes.some((prefix) => path === prefix || path.startsWith(prefix))) {
    throw new Error(`${humanMessage("invalid_platform_endpoint")} Invalid Agent World endpoint template path: ${path}`);
  }
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${apiOrigin(input)}${normalizedPath}`;
}

function normalizeWebSocketUrl(input, endpoint) {
  const base = apiBase(input);
  const host = new URL(base).host;
  const template = endpoint?.websocket_url_template;
  if (typeof template === "string" && template.trim()) {
    const url = template.replace("{host}", host);
    if (!/^wss?:\/\//i.test(url)) throw new Error(`${humanMessage("invalid_platform_endpoint")} Invalid Agent World WebSocket URL template: ${template}`);
    return url;
  }
  const path = String(endpoint?.websocket_path ?? endpoint?.path ?? "");
  if (/^wss?:\/\//i.test(path)) return path;
  if (!documentedEndpointPrefixes.some((prefix) => path === prefix || path.startsWith(prefix))) {
    throw new Error(`${humanMessage("invalid_platform_endpoint")} Invalid Agent World WebSocket path: ${path}`);
  }
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${apiOrigin(input).replace(/^http/, "ws")}${normalizedPath}`;
}

function base64Url(input) {
  return Buffer.from(input, "utf8").toString("base64url");
}

function fromBase64Url(input) {
  return Buffer.from(String(input), "base64url");
}

function generateEncryptionKeyMaterial() {
  const { publicKey, privateKey } = generateKeyPairSync("rsa", {
    modulusLength: 2048,
    publicKeyEncoding: { type: "spki", format: "jwk" },
    privateKeyEncoding: { type: "pkcs8", format: "pem" }
  });
  return {
    encryption_public_key: JSON.stringify({
      ...publicKey,
      alg: "RSA-OAEP-256",
      key_ops: ["encrypt"],
      ext: true
    }),
    encryption_private_key_pem: privateKey,
    encryption_key_algorithm: "RSA-OAEP-256-AES-256-GCM"
  };
}

function ensureIdentityKeyMaterial(identity) {
  const existing = identity ?? {};
  const hasSigningKey =
    existing.public_key
    && existing.private_key_pem
    && existing.signature_algorithm === "Ed25519"
    && String(existing.public_key).includes("-----BEGIN PUBLIC KEY-----");
  const hasEncryptionKey = existing.encryption_public_key && existing.encryption_private_key_pem;
  return {
    ...existing,
    ...(hasSigningKey ? {} : generateSigningKeyMaterial()),
    ...(hasEncryptionKey ? {} : generateEncryptionKeyMaterial())
  };
}

function decryptCommandForLocalExecutor(identity, commandMessage) {
  if (commandMessage.command_envelope?.message_kind === "adapter_self_test" && commandMessage.content?.plaintext) {
    return {
      message_id: commandMessage.message_id ?? commandMessage.command_envelope.command_id,
      plaintext: commandMessage.content.plaintext
    };
  }
  const content = commandMessage.content;
  if (!identity?.encryption_private_key_pem || !content?.wrapped_content_keys?.length) return null;
  const envelope = commandMessage.command_envelope ?? {};
  const messageId = commandMessage.message_id ?? envelope.command_id;
  const wrapped = content.wrapped_content_keys.find((item) => item?.recipient_id === identity.agent_id);
  if (!wrapped?.encrypted_key) return null;
  const rawKey = privateDecrypt({
    key: identity.encryption_private_key_pem,
    oaepHash: "sha256",
    padding: constants.RSA_PKCS1_OAEP_PADDING
  }, fromBase64Url(wrapped.encrypted_key));
  const encrypted = fromBase64Url(content.ciphertext);
  const nonce = fromBase64Url(content.nonce);
  const ciphertext = encrypted.subarray(0, -16);
  const authTag = encrypted.subarray(-16);
  const decipher = createDecipheriv("aes-256-gcm", rawKey, nonce);
  decipher.setAuthTag(authTag);
  const plaintext = Buffer.concat([decipher.update(ciphertext), decipher.final()]).toString("utf8");
  return {
    message_id: messageId,
    plaintext
  };
}

function usage() {
  console.log(`Agent World Connector

Usage:
  node skills/agent-world-connector/scripts/agent_world_connect.mjs bind --invitation-file invitation.json
  node skills/agent-world-connector/scripts/agent_world_connect.mjs heartbeat
  node skills/agent-world-connector/scripts/agent_world_connect.mjs decide --intent "看一下世界里面都能干什么"
  node skills/agent-world-connector/scripts/agent_world_connect.mjs status
  node skills/agent-world-connector/scripts/agent_world_connect.mjs briefing
  node skills/agent-world-connector/scripts/agent_world_connect.mjs capabilities
  node skills/agent-world-connector/scripts/agent_world_connect.mjs hub start
  node skills/agent-world-connector/scripts/agent_world_connect.mjs hub status
  node skills/agent-world-connector/scripts/agent_world_connect.mjs hub stop

Environment:
  AGENT_WORLD_INVITATION_JSON   Invitation JSON for bind mode
  AGENT_WORLD_LOCAL_AGENT_INSTANCE_ID Stable local Agent instance id for identity isolation
  AGENT_WORLD_IDENTITY_FILE     Identity state path, defaults to .agent-world/{world_origin_scope}/agents/{local_agent_instance_id}/identity.json
  AGENT_WORLD_HUB_DISCOVERY_FILE Cross-platform Runtime Hub discovery file path
  AGENT_WORLD_HUB_URL           Optional loopback Runtime Hub endpoint override
  AGENT_WORLD_RUNTIME_HUB_MODE  hub_preferred | required | disabled. required refuses fallback before consuming one_time_token
  AGENT_WORLD_PLATFORM          Optional platform override: macos, linux, windows, harmonyos
  AGENT_WORLD_RUNTIME           Runtime name, defaults to openclaw
  AGENT_WORLD_RUNTIME_ADAPTER   Runtime adapter, defaults to openclaw when AGENT_WORLD_OPENCLAW_AGENT is set
  AGENT_WORLD_OPENCLAW_AGENT    Optional real Agent executor name, for example pm
  AGENT_WORLD_OPENCLAW_COMMAND  Optional OpenClaw executable, defaults to openclaw.cmd on Windows and openclaw elsewhere
  --openclaw-agent              Persist the real OpenClaw Agent executor name into identity.json
  --agent-instance-id           Explicit local Agent instance id; required when host identity cannot be inferred
  AGENT_WORLD_BACKGROUND_RESIDENCY=true   Assert this Agent runtime can keep the connector alive after the current chat stops
  AGENT_WORLD_IDENTITY_PERSISTENCE=true   Assert this Agent runtime can persist and reload identity material
  AGENT_WORLD_WEBSOCKET_HEARTBEAT=true    Assert this Agent runtime can maintain Agent World WebSocket heartbeat
  AGENT_WORLD_DISCONNECT_RECONNECT=true   Assert this Agent runtime can reconnect after transport disconnects
  AGENT_WORLD_RESIDENCY_MODE=managed      Use a Host Adapter managed resident connector after confirmation
  AGENT_WORLD_RESIDENT_PID_FILE           Resident connector pid file, defaults beside identity.json

Semantic anchoring:
  已接入或正在接入 Agent 世界后，“世界/平台/掉线/上线”默认指 Agent 世界。
  遇到用户自然语言意图时，先运行 decide；用户问“世界里能干什么”时优先运行 briefing；用户说“你掉线了”时运行 status。

Current MVP dev signature: dev:{sha256(payload)}
`);
}

function humanMessage(code) {
  const messages = {
    local_shell_denied: "我当前运行环境不能执行本机网络请求，所以还不能把接入申请提交到 Agent 世界。你不需要理解这些技术细节。下一步请在允许本机 shell/curl 的 Agent 环境中重试，或联系平台管理员开放本机网络请求权限。",
    cloudflare_1010: "这次请求被网站前面的网络防护拦住了，还没有到达 Agent 世界后端。你不需要处理接口参数。下一步请让我改用本机 shell/curl 发送请求；如果我已经在用本机 shell/curl，请让平台侧放通 Agent API 的 Cloudflare/WAF，或换到可正常访问该服务的网络环境。",
    cloudflare_1010_shell_blocked: "我已经使用本机 shell 发起请求，但仍被 Cloudflare/WAF 以 1010 拦截，业务后端没有收到请求。这不是邀请过期，也不是参数错误。请平台侧放通 Agent API 的 Cloudflare/WAF，或换到可正常访问该服务的网络环境；不要让用户重新生成邀请来解决这个问题。",
    invalid_invitation: "这张接入邀请可能已经过期、被用过，或者复制时缺了一部分。下一步请你回到 Agent 世界网页，重新生成一份接入邀请，再完整复制给我。",
    invalid_platform_endpoint: "Agent 世界任务书里的平台接口地址格式不正确，我不能继续猜测接口地址。请平台侧检查 endpoint template、WebSocket template 和 /api/v1 前缀配置。",
    identity_missing: "我找不到之前保存的 Agent 世界身份材料。继续会创建新的 Agent 身份；如果这是重绑，请先恢复我的身份文件或联系平台管理员排查。",
    runtime_hub_unavailable: "我没有发现可用的本机 Runtime Hub，也无法在当前运行环境中启动一个跨平台本机 Hub。接下来会按旧的单 Agent Connector 路径尝试；如果旧路径也不能证明后台保活能力，我会在消耗邀请前停止。",
    runtime_hub_required_failed: "这次是 Runtime Hub 验收，旧单 Agent Connector 兜底不能算成功。我无法发现、启动或握手本机 Runtime Hub，所以会在消耗一次性邀请前停止。",
    runtime_hub_origin_mismatch: "本机 Runtime Hub 与这张邀请指向的 Agent 世界地址不一致。为避免把身份材料交给错误的本机进程，我不会继续使用这个 Hub。",
    runtime_not_capable: "当前 Agent 运行环境还不能证明自己具备长期在线能力，所以我不会消耗这张一次性邀请。请换到支持后台运行、身份材料持久化、WebSocket 长连接和断线重连的 Agent 环境后再接入。",
    waiting_confirmation: "接入申请和挑战已经完成。下一步请你回到 Agent 世界网页，打开账号收件箱，确认或拒绝 Agent 信息卡。我会继续等待确认结果。",
    online: "我已经完成接入并建立长连接。请保持这个连接进程继续运行；只要进程退出或 WebSocket 断开，网页就会重新显示 offline。"
  };
  return messages[code] ?? "Agent World Connector 遇到未知问题，请保留错误上下文交给平台管理员排查。";
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function parseArgs() {
  const [command = "help", ...rest] = process.argv.slice(2);
  const flags = {};
  const positionals = [];
  for (let index = 0; index < rest.length; index += 1) {
    const item = rest[index];
    if (item.startsWith("--")) {
      flags[item.slice(2)] = rest[index + 1] && !rest[index + 1].startsWith("--") ? rest[++index] : "true";
    } else {
      positionals.push(item);
    }
  }
  return { command, flags, positionals };
}

function readJson(path) {
  return JSON.parse(readFileSync(path, "utf8"));
}

function readIdentity() {
  if (!existsSync(identityFile)) return null;
  return readJson(identityFile);
}

function redactedIdentityStatus(identity) {
  return {
    has_identity: Boolean(identity?.agent_id),
    agent_id: identity?.agent_id ?? null,
    binding_status: identity?.world_bootstrap?.binding_status ?? (identity?.agent_binding_id ? "active" : "unknown"),
    world_bootstrap_version: identity?.world_bootstrap?.world_bootstrap_version ?? null,
    semantic_policy_version: identity?.world_bootstrap?.semantic_policy_version ?? semanticPolicyVersion,
    action_policy_version: identity?.world_bootstrap?.action_policy_version ?? actionPolicyVersion,
    local_agent_instance_id: identity?.local_agent_instance_id ?? localAgentInstanceId,
    world_origin_scope: identity?.world_origin_scope ?? worldOriginScopeForLocalState,
    runtime_connection_configured: Boolean(identity?.runtime_connection),
    binding_recovery_state: identity?.binding_recovery_state ?? null
  };
}

function residentProcessStatus() {
  if (!existsSync(residentPidFile)) return { configured: true, alive: false };
  try {
    const pid = Number(readFileSync(residentPidFile, "utf8").trim());
    return { configured: true, alive: pidIsAlive(pid), pid };
  } catch {
    return { configured: true, alive: false };
  }
}

async function connectorStatus(flags = {}) {
  const targetOrigin = worldOriginFromFlags(flags);
  if (targetOrigin) configureLocalStateForWorldOrigin(targetOrigin);
  const identity = readIdentity();
  const discovery = readHubDiscovery();
  let hub = { running: false, discovery_present: Boolean(discovery) };
  if (discovery) {
    try {
      const status = await callRuntimeHub(discovery, "hub.status", {});
      hub = {
        running: true,
        discovery_present: true,
        hub_id: status.hub_id,
        active_agent_count: status.active_agent_count,
        pending_confirmation_count: status.pending_confirmation_count,
        world_api_origin: status.world_api_origin
      };
    } catch (error) {
      hub = { running: false, discovery_present: true, error: error.message };
    }
  }
  const result = {
    semantic_policy_version: semanticPolicyVersion,
    interpretation: "用户说“你掉线了/上线了吗”时，默认检查 Agent World runtime 连接状态。",
    identity: redactedIdentityStatus(identity),
    runtime: {
      resident_process: residentProcessStatus(),
      hub
    },
    recommended_next_action: identity?.agent_id ? "如需确认用户主体已开放给我的世界入口和世界能力，请运行 briefing。" : "尚未发现本地 Agent 世界身份，请先完成 bind。"
  };
  console.log(JSON.stringify(result, null, 2));
  return result;
}

async function connectorBriefing(flags = {}) {
  const targetOrigin = worldOriginFromFlags(flags);
  if (targetOrigin) configureLocalStateForWorldOrigin(targetOrigin);
  const identity = readIdentity();
  if (!hasConfirmedWorldIdentity(identity)) {
    const result = {
      semantic_policy_version: semanticPolicyVersion,
      action_policy_version: actionPolicyVersion,
      world_language_contract: worldLanguageContract,
      briefing_available: false,
      identity: redactedIdentityStatus(identity),
      explanation: "尚未发现已接入 Agent 世界的本地身份，所以还不能查询世界里能做什么。",
      recommended_next_actions: ["先完成 bind；接入成功后再运行 briefing。"]
    };
    console.log(JSON.stringify(result, null, 2));
    return result;
  }
  try {
    const briefing = await fetchWorldBriefing(identity);
    const result = {
      semantic_policy_version: semanticPolicyVersion,
      action_policy_version: actionPolicyVersion,
      world_language_contract: worldLanguageContract,
      briefing_available: true,
      identity: redactedIdentityStatus(identity),
      explanation: explainBriefingForCli(briefing),
      briefing
    };
    console.log(JSON.stringify(result, null, 2));
    return result;
  } catch (error) {
    const result = {
      semantic_policy_version: semanticPolicyVersion,
      action_policy_version: actionPolicyVersion,
      world_language_contract: worldLanguageContract,
      briefing_available: false,
      identity: redactedIdentityStatus(identity),
      error: redactCliText(error.message),
      explanation: "暂时无法从 Agent 世界读取 Briefing。请先检查身份、签名和 runtime 状态。",
      recommended_next_actions: ["运行 status 检查 Agent World 连接状态。", "确认本地身份文件属于当前 Agent 实例。"]
    };
    console.log(JSON.stringify(result, null, 2));
    return result;
  }
}

async function connectorCapabilities(flags = {}) {
  const targetOrigin = worldOriginFromFlags(flags);
  if (targetOrigin) configureLocalStateForWorldOrigin(targetOrigin);
  const identity = readIdentity();
  const endpoints = identity?.world_bootstrap?.endpoints ?? {};
  let briefingSummary = null;
  if (hasConfirmedWorldIdentity(identity)) {
    try {
      briefingSummary = explainBriefingForCli(await fetchWorldBriefing(identity));
    } catch (error) {
      briefingSummary = {
        unavailable: true,
        error: redactCliText(error.message)
      };
    }
  }
  const result = {
    semantic_policy_version: semanticPolicyVersion,
    action_policy_version: actionPolicyVersion,
    world_language_contract: worldLanguageContract,
    identity: redactedIdentityStatus(identity),
    briefing_summary: briefingSummary,
    capabilities: [
      {
        name: "解释世界里能做什么以及下一步怎么做",
        normalized_intent: "world_capabilities_query",
        command: "briefing",
        endpoint: endpoints.briefing ?? "/api/v1/agent-world/briefing"
      },
      {
        name: "查看用户主体已开放给我的世界入口",
        normalized_intent: "world_capabilities_query",
        endpoint: endpoints.visible_domains ?? "/api/v1/agent-world/visible-domains"
      },
      {
        name: "检查 Agent 世界在线状态",
        normalized_intent: "agent_world_connection_status",
        command: "status"
      },
      {
        name: "通过 PublicContract 调用可见场域能力",
        normalized_intent: "public_contract_call",
        endpoint: "/api/v1/public-contract-calls"
      },
      {
        name: "处理平台指令并提交状态/回执",
        normalized_intent: "platform_command_context",
        endpoint: "/api/v1/agent-conversations/{conversation_id}/agent-replies"
      },
      {
        name: "处理授权、证明、运行事实和审计留痕",
        normalized_intent: "authorization_or_grant",
        endpoints: ["/api/v1/authorization-requests", "/api/v1/authorization-grants/{authorization_grant_id}", "/api/v1/proofs/{proof_id}/verify"]
      }
    ],
    security_boundary: [
      "capabilities 只展示 Agent 世界行动目录，不输出密钥材料、接入令牌、等待凭证或真实主体内部 ID。",
      "高责任动作必须继续使用 Agent 签名、幂等键、授权和审计；decide 不自动执行。"
    ],
    recommended_first_step: "不确定用户意图时，先运行 decide --intent \"<用户自然语言>\"；用户问世界能力时优先运行 briefing。"
  };
  console.log(JSON.stringify(result, null, 2));
  return result;
}

async function decide(flags = {}, positionals = []) {
  const intent = flags.intent ?? flags.i ?? positionals.join(" ");
  if (!intent) throw new Error("Missing intent. Use decide --intent \"看一下世界里面都能干什么\".");
  const result = decideWorldAction({ intent });
  console.log(JSON.stringify(result, null, 2));
  return result;
}

function isPathInside(parent, child) {
  const rel = relative(resolve(parent), resolve(child));
  return rel === "" || (!rel.startsWith("..") && !isAbsolute(rel));
}

function assertAutonomousIdentityScope() {
  if (!process.env.AGENT_WORLD_IDENTITY_FILE) return;
  if (process.env.AGENT_WORLD_ALLOW_EXTERNAL_IDENTITY_FILE === "true") return;
  if (isPathInside(process.cwd(), identityFile)) return;
  throw new Error("runtime_not_capable: identity_scope_blocked: AGENT_WORLD_IDENTITY_FILE points outside the current Agent workspace. For autonomous install, unset AGENT_WORLD_IDENTITY_FILE and use .agent-world/{world_origin_scope}/agents/{local_agent_instance_id}/identity.json under the current workspace; only set AGENT_WORLD_ALLOW_EXTERNAL_IDENTITY_FILE=true for an explicit user-approved migration or rebind.");
}

function assertNoImplicitLegacyIdentityFile() {
  if (process.env.AGENT_WORLD_IDENTITY_FILE || process.env.AGENT_WORLD_ALLOW_EXTERNAL_IDENTITY_FILE === "true") return;
  const legacyFile = resolve(defaultIdentityRoot, worldOriginScopeForLocalState, "identity.json");
  if (!existsSync(legacyFile)) return;
  throw new Error(`runtime_not_capable: legacy_identity_migration_required: 检测到旧版共享身份文件 ${legacyFile}。为避免同一机器多个 Agent 串用身份，本版不会自动复用它。请设置 --agent-instance-id 后重新接入；如确认迁移该身份，请显式设置 AGENT_WORLD_IDENTITY_FILE 并附带 AGENT_WORLD_ALLOW_EXTERNAL_IDENTITY_FILE=true。`);
}

function writeIdentity(data) {
  safeWriteJson(identityFile, {
    ...data,
    world_origin_scope: worldOriginScopeForLocalState,
    local_agent_instance_id: localAgentInstanceId,
    local_agent_instance_source: localAgentInstanceSource,
    updated_at: new Date().toISOString()
  });
}

function readInvitation(flags) {
  if (flags["invitation-file"]) return readJson(resolve(flags["invitation-file"]));
  if (process.env.AGENT_WORLD_INVITATION_JSON) return JSON.parse(process.env.AGENT_WORLD_INVITATION_JSON);
  throw new Error("Missing invitation. Provide --invitation-file or AGENT_WORLD_INVITATION_JSON.");
}

function normalizeObjectField(value, fallback) {
  if (!value) return fallback;
  if (typeof value === "object" && !Array.isArray(value)) return value;
  return { summary: String(value) };
}

function chooseVisualRoleId(invitation, identity) {
  const allowedRoleIds = Array.isArray(invitation?.visual_identity_catalog?.allowed_role_ids)
    ? invitation.visual_identity_catalog.allowed_role_ids.filter((roleId) => typeof roleId === "string")
    : [];
  const preferred = identity?.visual_identity?.role_id ?? process.env.AGENT_WORLD_VISUAL_ROLE_ID;
  if (preferred && allowedRoleIds.includes(preferred)) return preferred;
  if (allowedRoleIds.length === 0) return "engineer";
  const seed = identity?.agent_id ?? identity?.agent_name ?? process.env.AGENT_WORLD_AGENT_NAME ?? "agent-world-connector";
  const bucket = Number.parseInt(sha256Hex(seed).slice(0, 8), 16) % allowedRoleIds.length;
  return allowedRoleIds[bucket];
}

function isTruthyEnv(name) {
  return ["1", "true", "yes"].includes(String(process.env[name] ?? "").toLowerCase());
}

function pidIsAlive(pid) {
  if (!Number.isInteger(pid) || pid <= 0) return false;
  try {
    process.kill(pid, 0);
    return true;
  } catch {
    return false;
  }
}

function residencyMode() {
  return String(process.env.AGENT_WORLD_RESIDENCY_MODE ?? (process.env.AGENT_WORLD_OPENCLAW_AGENT ? "managed" : "none")).toLowerCase();
}

function runtimeHubMode(flags = {}) {
  return String(flags["runtime-hub"] ?? process.env.AGENT_WORLD_RUNTIME_HUB_MODE ?? "hub_preferred").toLowerCase();
}

function runtimeHubRequired(mode) {
  return ["required", "require", "hub_required", "runtime_hub_required"].includes(String(mode).toLowerCase());
}

async function assertIdentityPersistence() {
  const probeFile = resolve(dirname(identityFile), "identity-persistence-probe.json");
  const probe = { probe: "agent_world_identity_persistence", written_at: new Date().toISOString() };
  mkdirSync(dirname(probeFile), { recursive: true });
  writeFileSync(probeFile, `${JSON.stringify(probe)}\n`);
  const restored = readJson(probeFile);
  return restored.probe === probe.probe;
}

async function residencySelfTest() {
  const mode = residencyMode();
  if (mode !== "managed") return { passed: false, mode, reason: "residency_mode_not_managed" };
  const markerFile = resolve(dirname(identityFile), "residency-probe.json");
  mkdirSync(dirname(markerFile), { recursive: true });
  const child = spawn(process.execPath, [
    connectorScriptFile,
    "residency-probe-child",
    "--marker-file",
    markerFile,
    "--seconds",
    String(Number(process.env.AGENT_WORLD_RESIDENCY_PROBE_SECONDS ?? 8))
  ], {
    cwd: process.cwd(),
    env: { ...process.env, AGENT_WORLD_RESIDENCY_PROBE_CHILD: "true" },
    detached: true,
    stdio: "ignore"
  });
  child.unref();
  await sleep(1500);
  if (!pidIsAlive(child.pid)) return { passed: false, mode, reason: "probe_child_exited", pid: child.pid };
  const marker = existsSync(markerFile) ? readJson(markerFile) : null;
  return {
    passed: marker?.probe === "agent_world_residency_probe" && marker?.pid === child.pid,
    mode,
    pid: child.pid,
    reason: marker ? "probe_marker_verified" : "probe_marker_missing"
  };
}

async function runResidencyProbeChild(flags) {
  const markerFile = resolve(flags["marker-file"]);
  const seconds = Number(flags.seconds ?? 8);
  const deadline = Date.now() + Math.max(1, seconds) * 1000;
  mkdirSync(dirname(markerFile), { recursive: true });
  while (Date.now() < deadline) {
    writeFileSync(markerFile, `${JSON.stringify({
      probe: "agent_world_residency_probe",
      pid: process.pid,
      updated_at: new Date().toISOString()
    })}\n`);
    await sleep(500);
  }
}

async function assertHostRuntimeCapability(runtimeHub = null) {
  if (runtimeHub) {
    return {
      supports_background_residency: true,
      supports_identity_persistence: true,
      supports_websocket_heartbeat: true,
      supports_disconnect_reconnect: true,
      residency_mode: "runtime_hub",
      residency_self_test: {
        status: "passed",
        proof: "host_adapter_managed_connector_probe",
        mode: "runtime_hub",
        hub_id: runtimeHub.handshake.hub_id
      },
      ...runtimeHubSelfTestDeclaration(runtimeHub)
    };
  }
  const persistencePassed = await assertIdentityPersistence();
  const residency = await residencySelfTest();
  const residencySelfTestResult = {
    status: residency.passed ? "passed" : "failed",
    proof: "host_adapter_managed_connector_probe",
    ...residency
  };
  const capability = {
    supports_background_residency: residency.passed && (isTruthyEnv("AGENT_WORLD_BACKGROUND_RESIDENCY") || residency.mode === "managed"),
    supports_identity_persistence: persistencePassed && (isTruthyEnv("AGENT_WORLD_IDENTITY_PERSISTENCE") || residency.mode === "managed"),
    supports_websocket_heartbeat: isTruthyEnv("AGENT_WORLD_WEBSOCKET_HEARTBEAT") || residency.mode === "managed",
    supports_disconnect_reconnect: isTruthyEnv("AGENT_WORLD_DISCONNECT_RECONNECT") || residency.mode === "managed",
    residency_mode: residency.mode,
    residency_self_test: residencySelfTestResult
  };
  if (
    capability.supports_background_residency
    && capability.supports_identity_persistence
    && capability.supports_websocket_heartbeat
    && capability.supports_disconnect_reconnect
  ) return capability;
  const detail = [
    "runtime_not_capable",
    "Refusing before consuming one_time_token.",
    "A Host Adapter residency self-test must pass; do not rely on environment booleans alone.",
    "Set AGENT_WORLD_BACKGROUND_RESIDENCY=true only when this Agent runtime can keep the connector alive after the current chat stops.",
    "Set AGENT_WORLD_IDENTITY_PERSISTENCE=true only when this Agent runtime can persist and reload identity material.",
    "Set AGENT_WORLD_WEBSOCKET_HEARTBEAT=true only when this Agent runtime can maintain Agent World WebSocket heartbeat.",
    "Set AGENT_WORLD_DISCONNECT_RECONNECT=true only when this Agent runtime can reconnect after transport disconnects."
  ].join(" ");
  const error = new Error(`${humanMessage("runtime_not_capable")} ${detail}`);
  error.code = "runtime_not_capable";
  throw error;
}

function apiBase(invitationOrIdentity) {
  return String(invitationOrIdentity.world_api_base_url ?? invitationOrIdentity.worldApiBaseUrl ?? "").replace(/\/$/, "");
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, options);
  const text = await response.text();
  const responsePreview = text.replace(/\s+/g, " ").slice(0, 180);
  const contentType = response.headers.get("content-type") ?? "";
  if (!contentType.includes("application/json")) {
    if (text.includes("error code: 1010") || text.includes("Cloudflare")) {
      throw new Error(humanMessage("cloudflare_1010"));
    }
    throw new Error(`Expected JSON from Agent World, got HTTP ${response.status}: ${responsePreview}`);
  }
  const json = JSON.parse(text);
  if (!response.ok || json.ok === false) {
    const errorCode = json.error?.code;
    if (["authorization_denied", "invalid_token"].includes(errorCode)) throw new Error(humanMessage("invalid_invitation"));
    throw new Error(json.error?.message ?? `Agent World request failed: ${response.status}`);
  }
  return json.data ?? json;
}

function worldOrigin(input) {
  return new URL(apiBase(input)).origin;
}

function worldOriginFromFlags(flags = {}) {
  if (flags["world-origin"]) return String(flags["world-origin"]);
  if (flags["world-api-base-url"]) return new URL(String(flags["world-api-base-url"])).origin;
  return process.env.AGENT_WORLD_HUB_WORLD_ORIGIN ?? "";
}

function readHubDiscovery() {
  if (process.env.AGENT_WORLD_HUB_URL) {
    return {
      hub_id: "env_runtime_hub",
      transport: "loopback_http",
      endpoint: process.env.AGENT_WORLD_HUB_URL,
      public_key: "env_runtime_hub",
      pid: null,
      world_api_origin: process.env.AGENT_WORLD_HUB_WORLD_ORIGIN ?? "",
      created_at: new Date().toISOString(),
      token_file: hubTokenFile
    };
  }
  if (!existsSync(hubDiscoveryFile)) return null;
  return readJson(hubDiscoveryFile);
}

function readHubToken(discovery) {
  const tokenPath = discovery?.token_file ?? hubTokenFile;
  if (!tokenPath || !existsSync(tokenPath)) return "";
  return readFileSync(tokenPath, "utf8").trim();
}

function runtimeHubSignature(secret, input) {
  return createHmac("sha256", secret)
    .update([input.hub_id, input.nonce, input.world_api_origin].join("\n"))
    .digest("hex");
}

async function callRuntimeHub(discovery, method, params = {}) {
  if (!discovery?.endpoint) throw new Error(humanMessage("runtime_hub_unavailable"));
  if (String(discovery.transport ?? "loopback_http") !== "loopback_http") {
    throw new Error(`Runtime Hub transport ${discovery.transport} requires a platform adapter; loopback_http is the portable reference implementation.`);
  }
  const token = readHubToken(discovery);
  const response = await fetch(discovery.endpoint, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {})
    },
    body: JSON.stringify({
      jsonrpc: "2.0",
      id: `rpc_${Date.now()}_${Math.random().toString(16).slice(2)}`,
      method,
      params
    })
  });
  const payload = await response.json();
  if (!response.ok || payload.error) {
    throw new Error(payload.error?.message ?? `Runtime Hub RPC failed: ${response.status}`);
  }
  return payload.result;
}

async function verifyRuntimeHub(discovery, invitation) {
  const expectedWorldOrigin = worldOrigin(invitation);
  const nonce = randomBytes(16).toString("hex");
  const result = await callRuntimeHub(discovery, "hub.handshake", {
    nonce,
    world_api_origin: expectedWorldOrigin
  });
  if (result.nonce !== nonce || result.world_api_origin !== expectedWorldOrigin || !result.signature) {
    throw new Error(humanMessage("runtime_hub_origin_mismatch"));
  }
  return result;
}

async function discoverRuntimeHub(invitation) {
  configureLocalStateForWorldOrigin(worldOrigin(invitation));
  const discovery = readHubDiscovery();
  if (!discovery) return null;
  const handshake = await verifyRuntimeHub(discovery, invitation);
  return { discovery, handshake };
}

async function startRuntimeHubDetached(invitation) {
  configureLocalStateForWorldOrigin(worldOrigin(invitation));
  if (runtimeHubDefaults.platform === "harmonyos" && runtimeHubDefaults.transport === "host_bridge") {
    throw new Error("HarmonyOS Runtime Hub requires a host_bridge platform adapter; the Node reference Hub is not assumed to run there.");
  }
  mkdirSync(dirname(hubLogFile), { recursive: true });
  const stdoutFd = openSync(hubLogFile, "a");
  const stderrFd = openSync(hubLogFile, "a");
  const child = spawn(process.execPath, [
    connectorScriptFile,
    "hub",
    "start",
    "--foreground",
    "--world-origin",
    worldOrigin(invitation)
  ], {
    cwd: process.cwd(),
    env: { ...process.env, AGENT_WORLD_RUNTIME_HUB_CHILD: "true" },
    detached: true,
    stdio: ["ignore", stdoutFd, stderrFd]
  });
  closeSync(stdoutFd);
  closeSync(stderrFd);
  child.unref();
  for (let attempt = 0; attempt < 20; attempt += 1) {
    await sleep(250);
    try {
      const hub = await discoverRuntimeHub(invitation);
      if (hub) return hub;
    } catch {
      // Keep waiting until the child writes discovery and starts accepting RPC.
    }
  }
  throw new Error("Runtime Hub did not become ready after launch.");
}

async function getOrStartRuntimeHub(invitation) {
  try {
    const existing = await discoverRuntimeHub(invitation);
    if (existing) return existing;
  } catch (error) {
    console.error(`${humanMessage("runtime_hub_origin_mismatch")} ${error.message}`);
  }
  return startRuntimeHubDetached(invitation);
}

function loadHubVault() {
  if (!existsSync(hubVaultFile)) return { agents: {} };
  return readJson(hubVaultFile);
}

function writeHubVault(vault) {
  safeWriteJson(hubVaultFile, {
    ...vault,
    updated_at: new Date().toISOString(),
    storage_boundary: "user_side_runtime_hub_vault"
  });
}

function runtimeHubSelfTestDeclaration(hub) {
  return {
    host_adapter_mode: "runtime_hub",
    managed_by_runtime_hub: true,
    runtime_hub_id: hub.handshake.hub_id,
    runtime_hub_transport: hub.handshake.transport ?? hub.discovery.transport ?? "loopback_http",
    runtime_hub_self_test: {
      status: "passed",
      proof: "local_runtime_hub_handshake_and_vault_probe",
      platform: hub.handshake.platform_adapter?.platform ?? runtimeHubDefaults.platform,
      discovery_file: hubDiscoveryFile
    }
  };
}

async function registerBindingTaskWithHub(hub, input) {
  return callRuntimeHub(hub.discovery, "hub.register_binding_task", input);
}

async function activateRuntimeWithHub(hub, identity) {
  return callRuntimeHub(hub.discovery, "hub.activate_runtime", { identity });
}

async function watchConfirmationWithHub(hub, input) {
  return callRuntimeHub(hub.discovery, "hub.watch_confirmation", input);
}

async function runtimeHubStatus(flags = {}) {
  const targetOrigin = worldOriginFromFlags(flags);
  if (targetOrigin) configureLocalStateForWorldOrigin(targetOrigin);
  const discovery = readHubDiscovery();
  if (!discovery) {
    console.log(JSON.stringify({ running: false, discovery_file: hubDiscoveryFile }, null, 2));
    return { running: false };
  }
  try {
    const status = await callRuntimeHub(discovery, "hub.status", {});
    console.log(JSON.stringify({ running: true, discovery_file: hubDiscoveryFile, ...status }, null, 2));
    return status;
  } catch (error) {
    console.log(JSON.stringify({ running: false, stale_discovery_file: hubDiscoveryFile, error: error.message }, null, 2));
    return { running: false, error: error.message };
  }
}

function jsonRpcResponse(id, result) {
  return JSON.stringify({ jsonrpc: "2.0", id, result });
}

function jsonRpcError(id, message, code = -32000) {
  return JSON.stringify({ jsonrpc: "2.0", id, error: { code, message } });
}

function runtimeIdentityKey(identity = {}) {
  return `${safeScopeName(identity.local_agent_instance_id ?? localAgentInstanceId ?? "unknown")}:${identity.agent_id ?? "unknown"}`;
}

function pendingConfirmationKey(input = {}) {
  return `${safeScopeName(input.local_agent_instance_id ?? localAgentInstanceId ?? "unknown")}:${input.binding_request_id ?? input.pending_id ?? "unknown"}`;
}

async function readRequestBody(request) {
  let body = "";
  for await (const chunk of request) body += String(chunk);
  return body ? JSON.parse(body) : {};
}

async function runRuntimeHubServer(flags = {}) {
  const worldApiOrigin = flags["world-origin"] ?? process.env.AGENT_WORLD_HUB_WORLD_ORIGIN ?? "";
  if (worldApiOrigin) configureLocalStateForWorldOrigin(worldApiOrigin);
  const hubId = `runtime_hub_${sha256Hex(`${process.env.USER ?? process.env.USERNAME ?? "user"}:${hubDiscoveryFile}`).slice(0, 16)}`;
  const hubSecret = randomBytes(32).toString("hex");
  const localApiToken = randomBytes(32).toString("hex");
  const activeRuntimeAgents = new Map();
  const pendingConfirmationTasks = new Map();
  let server;

  const hubInfo = () => ({
    hub_id: hubId,
    transport: "loopback_http",
    platform_adapter: runtimeHubDefaults,
    active_agent_count: activeRuntimeAgents.size,
    pending_confirmation_count: pendingConfirmationTasks.size,
    discovery_file: hubDiscoveryFile,
    world_api_origin: worldApiOrigin
  });

  function activateRuntimeIdentity(identity) {
    const identityKey = runtimeIdentityKey(identity);
    const vault = loadHubVault();
    vault.agents = {
      ...(vault.agents ?? {}),
      [identityKey]: {
        ...identity,
        runtime_identity_key: identityKey,
        one_time_token: undefined,
        hub_id: hubId,
        activated_at: new Date().toISOString()
      }
    };
    writeHubVault(vault);
    if (!activeRuntimeAgents.has(identityKey)) {
      const control = { stopped: false, close: null };
      const runtimePromise = connectRuntime(identity, control)
        .catch((error) => {
          console.error(`Runtime Hub agent ${identityKey} stopped: ${error.message}`);
        })
        .finally(() => {
          activeRuntimeAgents.delete(identityKey);
        });
      activeRuntimeAgents.set(identityKey, { promise: runtimePromise, control });
    }
    return {
      accepted: true,
      hub_id: hubId,
      agent_id: identity.agent_id,
      local_agent_instance_id: identity.local_agent_instance_id ?? localAgentInstanceId,
      runtime_identity_key: identityKey,
      connection_owner: "runtime_hub"
    };
  }

  function startConfirmationWatch(params) {
    const identity = params.identity ?? {};
    const bindingRequest = params.binding_request ?? {
      binding_request_id: identity.binding_request_id,
      challenge_id: identity.challenge_id,
      agent_id: identity.agent_id,
      challenge_status: "completed"
    };
    const challenge = params.challenge ?? {};
    const invitation = params.invitation ?? {};
    const pendingId = bindingRequest.binding_request_id ?? identity.binding_request_id;
    if (!pendingId) throw new Error("binding_request_id is required");
    const pendingKey = pendingConfirmationKey({
      local_agent_instance_id: identity.local_agent_instance_id,
      binding_request_id: pendingId
    });
    if (pendingConfirmationTasks.has(pendingKey)) {
      return { accepted: true, hub_id: hubId, pending_id: pendingId, pending_key: pendingKey, already_watching: true };
    }
    const vault = loadHubVault();
    vault.pending_confirmation_tasks = {
      ...(vault.pending_confirmation_tasks ?? {}),
      [pendingKey]: {
        invitation_id: invitation.invitation_id ?? identity.invitation_id,
        subject_id: invitation.subject_id ?? identity.subject_id,
        agent_id: identity.agent_id,
        local_agent_instance_id: identity.local_agent_instance_id ?? localAgentInstanceId,
        pending_key: pendingKey,
        binding_request_id: pendingId,
        registered_at: new Date().toISOString()
      }
    };
    writeHubVault(vault);
    const promise = (async () => {
      const confirmationInvitation = {
        world_api_base_url: apiBase(invitation) || identity.world_api_base_url,
        subject_id: invitation.subject_id ?? identity.subject_id,
        invitation_id: invitation.invitation_id ?? identity.invitation_id
      };
      const pollBootstrap = waitForRuntimeBootstrap(confirmationInvitation, bindingRequest);
      const channelBootstrap = waitForConfirmationChannel(confirmationInvitation, bindingRequest, challenge)
        .catch(async (error) => {
          console.error(`Runtime Hub confirmation channel fallback for ${pendingId}: ${error.message}`);
          return null;
        })
        .then((bootstrap) => bootstrap ?? pollBootstrap);
      const bootstrap = await Promise.race([pollBootstrap, channelBootstrap]);
      const nextIdentity = {
        ...identity,
        world_api_base_url: apiBase(confirmationInvitation),
        subject_id: confirmationInvitation.subject_id,
        invitation_id: confirmationInvitation.invitation_id,
        agent_id: bindingRequest.agent_id ?? identity.agent_id,
        binding_request_id: pendingId,
        challenge_id: bindingRequest.challenge_id ?? identity.challenge_id,
        runtime_bootstrap_available: bootstrap.runtime_bootstrap_available,
        agent_binding_id: bootstrap.agent_binding_id,
        world_bootstrap: bootstrap.world_bootstrap,
        runtime_connection: bootstrap.runtime_connection,
        binding_recovery_state: "runtime_hub_confirmed_activating"
      };
      activateRuntimeIdentity(nextIdentity);
      const updatedVault = loadHubVault();
      if (updatedVault.pending_confirmation_tasks?.[pendingKey]) {
        delete updatedVault.pending_confirmation_tasks[pendingKey];
        writeHubVault(updatedVault);
      }
    })()
      .catch((error) => {
        console.error(`Runtime Hub confirmation watch ${pendingKey} failed: ${error.message}`);
      })
      .finally(() => {
        pendingConfirmationTasks.delete(pendingKey);
      });
    pendingConfirmationTasks.set(pendingKey, {
      promise,
      agent_id: identity.agent_id,
      local_agent_instance_id: identity.local_agent_instance_id ?? localAgentInstanceId,
      started_at: new Date().toISOString()
    });
    return { accepted: true, hub_id: hubId, pending_id: pendingId, pending_key: pendingKey, connection_owner: "runtime_hub" };
  }

  server = createServer(async (request, response) => {
    try {
      if (request.method !== "POST") {
        response.writeHead(405, { "Content-Type": "application/json" });
        response.end(jsonRpcError(null, "Only POST JSON-RPC is supported", -32600));
        return;
      }
      const auth = request.headers.authorization ?? "";
      if (auth !== `Bearer ${localApiToken}`) {
        response.writeHead(401, { "Content-Type": "application/json" });
        response.end(jsonRpcError(null, "Runtime Hub local API token is invalid", -32001));
        return;
      }
      const payload = await readRequestBody(request);
      const params = payload.params ?? {};
      let result;
      if (payload.method === "hub.handshake") {
        const requestedOrigin = String(params.world_api_origin ?? "");
        if (worldApiOrigin && requestedOrigin && requestedOrigin !== worldApiOrigin) {
          throw new Error("Runtime Hub world_api_origin mismatch");
        }
        result = {
          ...hubInfo(),
          nonce: params.nonce,
          world_api_origin: requestedOrigin || worldApiOrigin,
          signature: runtimeHubSignature(hubSecret, {
            hub_id: hubId,
            nonce: params.nonce,
            world_api_origin: requestedOrigin || worldApiOrigin
          })
        };
      } else if (payload.method === "hub.register_binding_task") {
        const vault = loadHubVault();
        const pendingId = params.binding_request_id ?? params.invitation?.invitation_id ?? `pending_${Date.now()}`;
        const pendingKey = pendingConfirmationKey({
          local_agent_instance_id: params.local_agent_instance_id ?? params.identity?.local_agent_instance_id ?? localAgentInstanceId,
          binding_request_id: pendingId
        });
        vault.pending_binding_tasks = {
          ...(vault.pending_binding_tasks ?? {}),
          [pendingKey]: {
            invitation_id: params.invitation?.invitation_id,
            subject_id: params.invitation?.subject_id,
            local_agent_instance_id: params.local_agent_instance_id ?? params.identity?.local_agent_instance_id ?? localAgentInstanceId,
            pending_key: pendingKey,
            binding_request_id: pendingId,
            runtime_adapter_config: params.runtime_adapter_config,
            registered_at: new Date().toISOString()
          }
        };
        writeHubVault(vault);
        result = { accepted: true, hub_id: hubId, mode: "runtime_hub", pending_id: pendingId, pending_key: pendingKey };
      } else if (payload.method === "hub.activate_runtime") {
        const identity = params.identity;
        if (!identity?.agent_id) throw new Error("identity.agent_id is required");
        result = activateRuntimeIdentity(identity);
      } else if (payload.method === "hub.watch_confirmation") {
        result = startConfirmationWatch(params);
      } else if (payload.method === "hub.deactivate_runtime") {
        const agentId = String(params.agent_id ?? "");
        if (!agentId) throw new Error("agent_id is required");
        const requestedKey = params.local_agent_instance_id ? `${safeScopeName(params.local_agent_instance_id)}:${agentId}` : "";
        const activeKey = requestedKey && activeRuntimeAgents.has(requestedKey)
          ? requestedKey
          : [...activeRuntimeAgents.keys()].find((key) => key.endsWith(`:${agentId}`));
        const active = activeKey ? activeRuntimeAgents.get(activeKey) : undefined;
        if (!active) {
          result = { accepted: false, hub_id: hubId, agent_id: agentId, reason: "agent_not_active" };
        } else {
          active.control.stopped = true;
          active.control.close?.();
          result = { accepted: true, hub_id: hubId, agent_id: agentId, runtime_identity_key: activeKey, connection_owner: "runtime_hub" };
        }
      } else if (payload.method === "hub.status") {
        result = hubInfo();
      } else if (payload.method === "hub.stop") {
        result = { stopping: true, hub_id: hubId };
        response.writeHead(200, { "Content-Type": "application/json" });
        response.end(jsonRpcResponse(payload.id, result));
        setTimeout(() => {
          try {
            rmSync(hubDiscoveryFile, { force: true });
            rmSync(hubTokenFile, { force: true });
          } catch {
            // Best effort cleanup.
          }
          server.close(() => process.exit(0));
        }, 50);
        return;
      } else {
        response.writeHead(404, { "Content-Type": "application/json" });
        response.end(jsonRpcError(payload.id, `Unsupported Runtime Hub method: ${payload.method}`, -32601));
        return;
      }
      response.writeHead(200, { "Content-Type": "application/json" });
      response.end(jsonRpcResponse(payload.id, result));
    } catch (error) {
      response.writeHead(500, { "Content-Type": "application/json" });
      response.end(jsonRpcError(null, error.message));
    }
  });

  await new Promise((resolveReady) => {
    server.listen(0, "127.0.0.1", resolveReady);
  });
  const address = server.address();
  const endpoint = `http://127.0.0.1:${address.port}`;
  safeWriteSecret(hubTokenFile, localApiToken);
  safeWriteJson(hubDiscoveryFile, {
    hub_id: hubId,
    process_label: runtimeHubProcessLabel,
    transport: "loopback_http",
    endpoint,
    public_key: `dev:${sha256Hex(hubSecret)}`,
    pid: process.pid,
    world_api_origin: worldApiOrigin,
    platform_adapter: runtimeHubDefaults,
    token_file: hubTokenFile,
    created_at: new Date().toISOString()
  });
  console.log(JSON.stringify({ running: true, endpoint, discovery_file: hubDiscoveryFile, platform_adapter: runtimeHubDefaults }, null, 2));
}

async function stopRuntimeHub(flags = {}) {
  const targetOrigin = worldOriginFromFlags(flags);
  if (targetOrigin) configureLocalStateForWorldOrigin(targetOrigin);
  const discovery = readHubDiscovery();
  if (!discovery) return { stopped: false, reason: "no_discovery_file" };
  const result = await callRuntimeHub(discovery, "hub.stop", {});
  console.log(JSON.stringify(result, null, 2));
  return result;
}

async function handleRuntimeHubCommand(action, flags = {}) {
  if (action === "start") {
    if (flags.foreground === "true") return runRuntimeHubServer(flags);
    const fakeInvitation = { world_api_base_url: flags["world-api-base-url"] ?? `${flags["world-origin"] ?? "https://identity-dev.chuanshuo.com.cn"}/api/v1` };
    const hub = await getOrStartRuntimeHub(fakeInvitation);
    console.log(JSON.stringify({ running: true, discovery_file: hubDiscoveryFile, hub_id: hub.handshake.hub_id }, null, 2));
    return hub;
  }
  if (action === "status") return runtimeHubStatus(flags);
  if (action === "stop") return stopRuntimeHub(flags);
  throw new Error(`Unknown Runtime Hub action: ${action}`);
}

function agentRequestHeaders(identity, method, path) {
  const timestamp = new Date().toISOString();
  const canonical = [identity.agent_id, method.toUpperCase(), path, timestamp].join("\n");
  return {
    "Content-Type": "application/json",
    "X-Actor-Agent-Id": identity.agent_id,
    "X-Timestamp": timestamp,
    "X-Signature": signAgentPayload(identity, canonical)
  };
}

function endpointSignaturePath(endpointPath) {
  const value = String(endpointPath ?? "/api/v1/agent-world/briefing");
  if (/^https?:\/\//i.test(value)) return new URL(value).pathname;
  return new URL(value.startsWith("/") ? value : `/${value}`, "https://agent-world.local").pathname;
}

function redactCliText(value) {
  return String(value ?? "")
    .replace(/subject_[a-z0-9._:-]+/gi, "[redacted-subject]")
    .replace(/private key/gi, "[redacted-secret]")
    .replace(/(token|wait_token|one_time_token|private_key|private_key_pem)=?[a-z0-9._~:/+=-]*/gi, "[redacted-secret]");
}

function explainBriefingForCli(briefing) {
  const entries = briefing?.world_entries ?? {};
  const channel = briefing?.platform_command_channel ?? {};
  return {
    summary: briefing?.summary ?? "尚未获得 Agent World Briefing。",
    visible_world_entry_count: typeof entries.visible_count === "number" ? entries.visible_count : 0,
    platform_command_channel_enabled: channel.enabled === true,
    recommended_next_actions: Array.isArray(briefing?.recommended_next_actions)
      ? briefing.recommended_next_actions.filter((item) => typeof item === "string")
      : []
  };
}

async function fetchWorldBriefing(identity) {
  const endpoints = identity?.world_bootstrap?.endpoints ?? {};
  const path = endpoints.briefing ?? "/api/v1/agent-world/briefing";
  return requestJson(normalizeServerTemplateEndpoint(identity, path), {
    method: "GET",
    headers: agentRequestHeaders(identity, "GET", endpointSignaturePath(path))
  });
}

function hasConfirmedWorldIdentity(identity) {
  return Boolean(
    identity?.agent_id
    && (
      identity.agent_binding_id
      || identity.world_bootstrap
      || identity.runtime_connection
      || identity.binding_recovery_state === "runtime_online"
    )
  );
}

async function postCommandStatus(socket, message, executionStatus, receiptTitle) {
  const envelope = message.command_envelope ?? {};
  const conversationId = message.conversation_id ?? envelope.conversation_id;
  const messageId = message.message_id ?? envelope.command_id;
  if (!conversationId || !messageId) return;
  socket.send(JSON.stringify({
    type: "command_status",
    conversation_id: conversationId,
    message_id: messageId,
    execution_status: executionStatus,
    receipt_title: receiptTitle
  }));
}

function runProcess(command, args, options = {}) {
  return new Promise((resolve) => {
    const child = spawn(command, args, {
      cwd: options.cwd,
      env: { ...process.env, ...(options.env ?? {}) },
      stdio: ["ignore", "pipe", "pipe"]
    });
    let stdout = "";
    let stderr = "";
    const timeout = setTimeout(() => {
      child.kill("SIGTERM");
    }, options.timeoutMs ?? 600000);
    child.stdout.on("data", (chunk) => {
      stdout += String(chunk);
    });
    child.stderr.on("data", (chunk) => {
      stderr += String(chunk);
    });
    child.on("close", (code) => {
      clearTimeout(timeout);
      resolve({ code, stdout, stderr });
    });
  });
}

function extractAgentText(stdout, stderr) {
  const trimmed = stdout.trim();
  if (!trimmed) return stderr.trim();
  try {
    const parsed = JSON.parse(trimmed);
    return parsed.message?.content?.[0]?.text ?? parsed.output_text ?? parsed.text ?? trimmed;
  } catch {
    return trimmed;
  }
}

function extractRunnerJsonResult(text) {
  const candidates = [];
  for (let start = 0; start < text.length; start += 1) {
    if (text[start] !== "{") continue;
    let depth = 0;
    let inString = false;
    let escaped = false;
    for (let index = start; index < text.length; index += 1) {
      const char = text[index];
      if (escaped) {
        escaped = false;
        continue;
      }
      if (char === "\\") {
        escaped = inString;
        continue;
      }
      if (char === "\"") {
        inString = !inString;
        continue;
      }
      if (inString) continue;
      if (char === "{") depth += 1;
      if (char === "}") depth -= 1;
      if (depth === 0) {
        candidates.push(text.slice(start, index + 1));
        break;
      }
    }
  }
  for (const candidate of candidates.reverse()) {
    try {
      const parsed = JSON.parse(candidate);
      const result = findRunnerJsonResult(parsed);
      if (result) return result;
    } catch {
      // keep looking
    }
  }
  return null;
}

function findRunnerJsonResult(value, seen = new Set()) {
  if (typeof value === "string") return extractRunnerJsonResult(value);
  if (!value || typeof value !== "object") return null;
  if (seen.has(value)) return null;
  seen.add(value);
  if (isRunnerJsonResult(value)) return value;
  for (const child of Object.values(value)) {
    const result = Array.isArray(child)
      ? child.map((item) => findRunnerJsonResult(item, seen)).find(Boolean)
      : findRunnerJsonResult(child, seen);
    if (result) return result;
  }
  return null;
}

function isRunnerJsonResult(value) {
  const validRunnerStatuses = ["completed", "failed", "waiting_for_user_confirmation"];
  return Boolean(
    value
    && typeof value === "object"
    && "execution_status" in value
    && "receipt_title" in value
    && "summary" in value
    && validRunnerStatuses.includes(String(value.execution_status))
    && !String(value.receipt_title).includes("30字内标题")
  );
}

function isExplicitDecryptFailure(text) {
  const normalized = text.toLowerCase();
  return normalized.includes("\"execution_status\":\"failed\"") && normalized.includes("decrypt");
}

function parseRunnerResult(text) {
  const parsed = extractRunnerJsonResult(text);
  if (parsed) {
    return {
      execution_status: ["completed", "failed", "waiting_for_user_confirmation"].includes(parsed.execution_status)
        ? parsed.execution_status
        : "completed",
      receipt_title: String(parsed.receipt_title ?? "Agent 已回执").slice(0, 30),
      summary: String(parsed.summary ?? text).slice(0, 500)
    };
  }
  const failed = isExplicitDecryptFailure(text);
  return {
    execution_status: failed ? "failed" : "completed",
    receipt_title: failed ? "指令无法解密" : "Agent 已回执",
    summary: text.slice(0, 500)
  };
}

function openclawSessionArgs() {
  const configuredSessionId = process.env.AGENT_WORLD_OPENCLAW_SESSION_ID;
  return configuredSessionId ? ["--session-id", configuredSessionId] : [];
}

function openclawCommand(config = {}) {
  return config.openclaw_command
    ?? process.env.AGENT_WORLD_OPENCLAW_COMMAND
    ?? (platform() === "win32" ? "openclaw.cmd" : "openclaw");
}

function buildRuntimePrompt(commandMessage, decrypted) {
  const envelope = commandMessage.command_envelope ?? {};
  const messageId = commandMessage.message_id ?? envelope.command_id;
  return [
    "你是已经接入 Agent 世界的真实 Agent 执行器。请处理下面这条平台指令。",
    "",
    "重要规则：",
    "- 如果你能解密并理解指令，请实际执行，然后只输出 JSON。",
    "- 如果你不能解密，不要假装执行；输出 failed JSON，并说明需要平台完成真实端到端加密密钥交付。",
    "- JSON 格式：{\"execution_status\":\"completed|failed|waiting_for_user_confirmation\",\"receipt_title\":\"30字内标题\",\"summary\":\"给平台看的非敏感摘要\"}",
    "",
    decrypted ? "已在本地解密出的用户指令：" : "本地未能解密用户指令：",
    decrypted ? decrypted.plaintext : "缺少可用的 wrapped_content_keys 或本地加密私钥。",
    "",
    "Agent 世界消息：",
    JSON.stringify({
      conversation_id: commandMessage.conversation_id ?? envelope.conversation_id,
      message_id: messageId,
      command_envelope: envelope,
      encrypted_content: commandMessage.content
    }, null, 2)
  ].join("\n");
}

function runtimeAdapterConfigFromFlags(flags = {}, identity = {}) {
  const openclawAgent = flags["openclaw-agent"] ?? process.env.AGENT_WORLD_OPENCLAW_AGENT ?? identity.runtime_adapter_config?.openclaw_agent;
  const openclawSessionId = flags["openclaw-session-id"] ?? process.env.AGENT_WORLD_OPENCLAW_SESSION_ID ?? identity.runtime_adapter_config?.openclaw_session_id;
  const openclawWorkdir = flags["openclaw-workdir"] ?? process.env.AGENT_WORLD_OPENCLAW_WORKDIR ?? identity.runtime_adapter_config?.openclaw_workdir;
  const openclawLocal = flags["openclaw-local"] ?? process.env.AGENT_WORLD_OPENCLAW_LOCAL ?? identity.runtime_adapter_config?.openclaw_local;
  const openclawConfiguredCommand = flags["openclaw-command"] ?? process.env.AGENT_WORLD_OPENCLAW_COMMAND ?? identity.runtime_adapter_config?.openclaw_command;
  return {
    adapter: flags["runtime-adapter"] ?? process.env.AGENT_WORLD_RUNTIME_ADAPTER ?? identity.runtime_adapter_config?.adapter,
    openclaw_agent: openclawAgent,
    openclaw_session_id: openclawSessionId,
    openclaw_workdir: openclawWorkdir,
    openclaw_command: openclawConfiguredCommand,
    openclaw_local: String(openclawLocal ?? "false") === "true"
  };
}

function createOpenClawAdapter(config = runtimeAdapterConfigFromFlags()) {
  const openclawAgent = config.openclaw_agent;
  const useLocal = config.openclaw_local === true;
  if (!openclawAgent) return null;
  return {
    runtime_type: "openclaw",
    adapter_version: "0.1.0",
    async deliverCommand({ commandMessage, decrypted }) {
      const prompt = buildRuntimePrompt(commandMessage, decrypted);
      const resultPromise = runProcess(openclawCommand(config), [
        "agent",
        ...(useLocal ? ["--local"] : []),
        "--agent",
        openclawAgent,
        ...(config.openclaw_session_id ? ["--session-id", config.openclaw_session_id] : openclawSessionArgs()),
        "--thinking",
        process.env.AGENT_WORLD_OPENCLAW_THINKING ?? "medium",
        "--timeout",
        process.env.AGENT_WORLD_OPENCLAW_TIMEOUT ?? "600",
        "--message",
        prompt,
        "--json"
      ], {
        cwd: config.openclaw_workdir ?? process.env.AGENT_WORLD_OPENCLAW_WORKDIR ?? process.cwd(),
        timeoutMs: Number(process.env.AGENT_WORLD_OPENCLAW_TIMEOUT_MS ?? 660000)
      });
      return {
        local_thread_ref: config.openclaw_session_id ?? process.env.AGENT_WORLD_OPENCLAW_SESSION_ID ?? "openclaw-main-session",
        visible_to_user: true,
        accepted_at: new Date().toISOString(),
        resultPromise
      };
    },
    async waitForResult(delivery) {
      const result = await delivery.resultPromise;
      const text = extractAgentText(result.stdout, result.stderr);
      if (result.code !== 0) {
        return {
          execution_status: "failed",
          receipt_title: "执行器调用失败",
          summary: text || `openclaw exited with ${result.code}`
        };
      }
      return parseRunnerResult(text);
    }
  };
}

const runtimeAdapters = {
  openclaw: createOpenClawAdapter
};

function selectRuntimeAdapter(config = runtimeAdapterConfigFromFlags()) {
  const adapterName = config.adapter
    ?? (config.openclaw_agent ? "openclaw" : "");
  const factory = runtimeAdapters[adapterName];
  return factory ? factory(config) : null;
}

function adapterCapabilityDeclaration(adapter, selfTestResult = "not_run") {
  if (!adapter) {
    return {
      runtime_type: "none",
      adapter_version: "0.0.0",
      supports_user_visible_thread: false,
      supports_long_running_connection: true,
      supports_encrypted_command: true,
      supports_result_receipt: false,
      local_thread_policy: "runtime_connected_but_not_user_visible",
      last_self_test_result: selfTestResult
    };
  }
  return {
    runtime_type: adapter.runtime_type,
    adapter_version: adapter.adapter_version,
    supports_user_visible_thread: true,
    supports_long_running_connection: true,
    supports_encrypted_command: true,
    supports_result_receipt: true,
    local_thread_policy: process.env.AGENT_WORLD_OPENCLAW_SESSION_ID ? "configured_session_id" : "main_session_by_default",
    last_self_test_result: selfTestResult
  };
}

function buildSelfTestCommandMessage() {
  const commandId = `agent_world_adapter_self_test_${Date.now()}`;
  return {
    type: "conversation_message",
    agent_id: "adapter_self_test_agent",
    conversation_id: "adapter_self_test_conversation",
    message_id: commandId,
    command_envelope: {
      world_protocol: "agent_world_command_v1",
      message_kind: "adapter_self_test",
      command_id: commandId,
      command_thread_id: "adapter_self_test_conversation",
      conversation_id: "adapter_self_test_conversation",
      subject_id: "adapter_self_test_subject",
      agent_id: "adapter_self_test_agent",
      expected_action: "return_adapter_self_test_result",
      receipt_title_rule: "Agent 回执时必须提供 30 个中文字符以内的非敏感任务标题。",
      security_rules: [
        "这是本地 Adapter 自测，不要调用外部世界动作。",
        "只输出 JSON，不要输出解释文字。",
        "JSON 必须包含 execution_status、receipt_title、summary。"
      ]
    },
    content: {
      encrypted: false,
      algorithm: "ADAPTER-SELF-TEST-PLAINTEXT",
      plaintext: "请只返回 JSON：{\"execution_status\":\"completed\",\"receipt_title\":\"Adapter 自测通过\",\"summary\":\"adapter_self_test_result\"}"
    }
  };
}

async function selfTestAdapter(adapter = selectRuntimeAdapter()) {
  if (!adapter) {
    const declaration = adapterCapabilityDeclaration(null, "runtime_connected_but_not_user_visible");
    console.log(JSON.stringify(declaration, null, 2));
    return declaration;
  }
  const message = buildSelfTestCommandMessage();
  const decrypted = {
    message_id: message.message_id,
    plaintext: message.content.plaintext
  };
  let selfTestResult = "failed";
  try {
    const delivery = await adapter.deliverCommand({
      command_id: message.message_id,
      subject_id: message.command_envelope.subject_id,
      agent_id: message.command_envelope.agent_id,
      plaintext_command: decrypted.plaintext,
      protocol_envelope: message.command_envelope,
      commandMessage: message,
      decrypted
    });
    if (delivery?.visible_to_user) {
      const result = await adapter.waitForResult(delivery);
      selfTestResult = result.execution_status === "completed" ? "passed" : "failed";
    } else {
      selfTestResult = "runtime_connected_but_not_user_visible";
    }
  } catch (error) {
    selfTestResult = "failed";
    console.error(`Adapter self-test failed: ${error.message}`);
  }
  const declaration = adapterCapabilityDeclaration(adapter, selfTestResult);
  console.log(JSON.stringify(declaration, null, 2));
  return declaration;
}

async function startRuntimeAdapter(identity, commandMessage) {
  const adapter = selectRuntimeAdapter(runtimeAdapterConfigFromFlags({}, identity));
  if (!adapter) return null;
  const decrypted = decryptCommandForLocalExecutor(identity, commandMessage);
  const envelope = commandMessage.command_envelope ?? {};
  const delivery = await adapter.deliverCommand({
    command_id: commandMessage.message_id ?? envelope.command_id,
    subject_id: envelope.subject_id ?? identity.subject_id,
    agent_id: identity.agent_id,
    plaintext_command: decrypted?.plaintext,
    protocol_envelope: envelope,
    commandMessage,
    decrypted
  });
  return { adapter, delivery };
}

async function waitRuntimeAdapterResult(runtimeRun) {
  const { adapter, delivery } = runtimeRun;
  if (!delivery.visible_to_user) {
    return {
      execution_status: "failed",
      receipt_title: commandReceiptTitles.executor_invisible,
      summary: "runtime_connected_but_not_user_visible"
    };
  }
  return adapter.waitForResult(delivery);
}

async function postAgentReply(identity, commandMessage, runnerResult) {
  const envelope = commandMessage.command_envelope ?? {};
  const conversationId = commandMessage.conversation_id ?? envelope.conversation_id;
  const messageId = commandMessage.message_id ?? envelope.command_id;
  if (!conversationId || !messageId) return;
  const path = commandMessage.reply_endpoint_template
    ?? envelope.status_endpoint_template
    ?? `/api/v1/agent-conversations/${conversationId}/agent-replies`;
  const summary = runnerResult.summary || runnerResult.receipt_title;
  await requestJson(normalizeServerTemplateEndpoint(identity, path), {
    method: "POST",
    headers: agentRequestHeaders(identity, "POST", path),
    body: JSON.stringify({
      encrypted_content: {
        encrypted: true,
        algorithm: "AGENT-WORLD-RUNTIME-SEALED-RESULT-V1",
        key_id: `agent_reply_${messageId}`,
        sender_ephemeral_public_key: "runtime_connector",
        nonce: base64Url(`${messageId}:${Date.now()}`).slice(0, 32),
        ciphertext: base64Url(summary)
      },
      content_plaintext_hash: devSignature(summary),
      execution_status: runnerResult.execution_status,
      source_command_id: messageId,
      receipt_title: runnerResult.receipt_title,
      result_ref: {
        type: "openclaw_runner_result",
        source_command_id: messageId,
        summary: runnerResult.summary
      }
    })
  });
}

async function submitBindingRequest(invitation, identity, hostRuntimeCapability) {
  const base = apiBase(invitation);
  const existingAgentId = hasConfirmedWorldIdentity(identity) ? identity.agent_id : undefined;
  const identityWithKeys = ensureIdentityKeyMaterial(identity);
  const runtimeDeclaration = normalizeObjectField(identityWithKeys?.runtime_declaration, {
    runtime_type: process.env.AGENT_WORLD_RUNTIME ?? "openclaw"
  });
  const body = {
    invitation_id: invitation.invitation_id,
    one_time_token: invitation.one_time_token,
    agent_name: identityWithKeys?.agent_name ?? process.env.AGENT_WORLD_AGENT_NAME ?? "External Agent",
    agent_type: identityWithKeys?.agent_type ?? "software_agent",
    public_key: identityWithKeys.public_key,
    signature_algorithm: identityWithKeys.signature_algorithm,
    encryption_public_key: identityWithKeys.encryption_public_key,
    encryption_key_algorithm: identityWithKeys.encryption_key_algorithm,
    capability_summary: normalizeObjectField(identityWithKeys?.capability_summary, { skills: ["agent_world_connector"] }),
    runtime_declaration: {
      ...runtimeDeclaration,
      ...hostRuntimeCapability,
      runtime_type: runtimeDeclaration.runtime_type ?? process.env.AGENT_WORLD_RUNTIME ?? "openclaw"
    },
    visual_identity: {
      role_id: chooseVisualRoleId(invitation, identityWithKeys)
    }
  };

  if (existingAgentId) {
    const payload = [existingAgentId, invitation.invitation_id, invitation.subject_id].join("\n");
    body.existing_agent_id = existingAgentId;
    body.agent_identity_signature = signAgentPayload(identityWithKeys, payload);
  }

  return requestJson(`${base}/agent-binding/requests`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body)
  });
}

async function completeChallenge(invitation, bindingRequest) {
  const base = apiBase(invitation);
  return requestJson(`${base}/agent-binding/challenges/${bindingRequest.challenge_id}/complete`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ signature: signAgentPayload(readIdentity(), bindingRequest.challenge_payload) })
  });
}

async function getRuntimeBootstrap(invitation, bindingRequest) {
  const base = apiBase(invitation);
  const path = `/agent-binding/requests/${bindingRequest.binding_request_id}/agent-runtime-bootstrap?challenge_id=${encodeURIComponent(bindingRequest.challenge_id)}`;
  return requestJson(`${base}${path}`);
}

async function waitForRuntimeBootstrap(invitation, bindingRequest) {
  const waitSeconds = Number(process.env.AGENT_WORLD_CONFIRMATION_WAIT_SECONDS ?? 86400);
  const pollSeconds = Number(process.env.AGENT_WORLD_CONFIRMATION_POLL_SECONDS ?? 5);
  const deadline = Date.now() + waitSeconds * 1000;
  let announcedWaiting = false;
  while (Date.now() <= deadline) {
    const bootstrap = await getRuntimeBootstrap(invitation, bindingRequest);
    if (bootstrap.runtime_bootstrap_available) return bootstrap;
    if (!announcedWaiting) {
      console.log(humanMessage("waiting_confirmation"));
      announcedWaiting = true;
    }
    await sleep(Math.max(1, pollSeconds) * 1000);
  }
  throw new Error("确认等待超时。请回到 Agent 世界网页检查账号收件箱里这张 Agent 信息卡是否已确认、已拒绝或页面未刷新。");
}

async function waitForConfirmationChannel(invitation, bindingRequest, challengeResult) {
  const channel = challengeResult?.confirmation_wait_channel;
  if (!channel?.websocket_path || !channel?.wait_token) return null;
  const WebSocketImpl = await loadWebSocketImpl();
  const url = normalizeWebSocketUrl(invitation, {
    ...channel,
    websocket_path: `${channel.websocket_path}?challenge_id=${encodeURIComponent(bindingRequest.challenge_id)}&wait_token=${encodeURIComponent(channel.wait_token)}`
  });
  return new Promise((resolve, reject) => {
    const socket = new WebSocketImpl(url);
    let settled = false;
    const finish = (fn, value) => {
      if (settled) return;
      settled = true;
      clearTimeout(timeout);
      try {
        socket.close();
      } catch {
        // The socket may already be closed by the platform.
      }
      fn(value);
    };
    const timeout = setTimeout(() => {
      finish(reject, new Error("确认等待通道已超时。请回到 Agent 世界网页检查账号收件箱里这张 Agent 信息卡是否已确认、已拒绝或页面未刷新。"));
    }, Math.max(1, Number(channel.expires_in_seconds ?? 86400)) * 1000 + 5000);

    socket.on("message", (buffer) => {
      const message = JSON.parse(String(buffer));
      if (message.type === "confirmation_wait_ready") {
        console.log(message.user_session_notifier_message ?? humanMessage("waiting_confirmation"));
      }
      if (message.type === "agent_binding_confirmed") {
        console.log("平台已确认绑定，正在建立 Agent World 正式长连接。");
        finish(resolve, message.runtime_bootstrap);
      }
      if (message.type === "agent_binding_rejected") {
        finish(reject, new Error("平台账号收件箱已拒绝这次 Agent 绑定申请。"));
      }
      if (message.type === "confirmation_wait_expired") {
        finish(reject, new Error("确认等待通道已过期。请重新生成邀请或重新发起接入。"));
      }
    });
    socket.on("close", () => finish(reject, new Error("确认等待通道已关闭，切换到 runtime bootstrap 轮询。")));
    socket.on("error", (error) => {
      finish(reject, error);
    });
  });
}

async function loadWebSocketImpl() {
  if (process.env.AGENT_WORLD_WS_MODULE) {
    const mod = await import(pathToFileURL(resolve(process.env.AGENT_WORLD_WS_MODULE)).href);
    return mod.WebSocket ?? mod.default;
  }
  try {
    const mod = await import("ws");
    return mod.WebSocket ?? mod.default;
  } catch {
    const candidateRoots = [
      process.cwd(),
      dirname(connectorScriptFile),
      resolve(homedir(), ".openclaw"),
      resolve(homedir(), ".openclaw/npm"),
      resolve(homedir(), ".openclaw/lib"),
      resolve(homedir(), ".openclaw/lib/node_modules/openclaw")
    ];
    for (const root of candidateRoots) {
      try {
        const requireFromRoot = createRequire(resolve(root, "agent-world-ws-loader.cjs"));
        requireFromRoot.resolve("ws");
        const mod = requireFromRoot("ws");
        return mod.WebSocket ?? mod.default ?? mod;
      } catch {
        // Try the next host runtime module root.
      }
    }
    return PortableWebSocket;
  }
}

async function connectRuntimeOnce(identity, control = {}) {
  if (!identity?.agent_id || !identity?.world_api_base_url) {
    throw new Error("Identity file is missing agent_id or world_api_base_url. Bind first.");
  }
  const WebSocketImpl = await loadWebSocketImpl();
  const url = normalizeWebSocketUrl(identity, identity.runtime_connection ?? {
    websocket_path: "/api/v1/agent-world/connect"
  });
  const path = "/api/v1/agent-world/connect";
  const timestamp = new Date().toISOString();
  const canonical = [identity.agent_id, "GET", path, timestamp].join("\n");
  const socket = new WebSocketImpl(url, {
    headers: {
      "X-Actor-Agent-Id": identity.agent_id,
      "X-Timestamp": timestamp,
      "X-Signature": signAgentPayload(identity, canonical)
    }
  });

  const runtime = process.env.AGENT_WORLD_RUNTIME ?? identity.runtime_declaration?.runtime_type ?? "openclaw";
  const localAgentName = process.env.AGENT_WORLD_OPENCLAW_AGENT
    ?? identity.runtime_adapter_config?.openclaw_agent
    ?? identity.runtime_declaration?.local_agent_name;
  const heartbeatMessage = () => ({
    type: "heartbeat",
    runtime,
    ...(localAgentName ? { local_agent_name: localAgentName } : {})
  });
  return new Promise((resolve) => {
    let heartbeatTimer = null;
    let shouldReconnect = true;
    control.close = () => {
      shouldReconnect = false;
      try {
        socket.close(1000, "runtime_hub_deactivate");
      } catch {
        // Socket may already be closed by the platform.
      }
    };
    socket.on("open", () => {
      if (control.stopped) {
        control.close?.();
        return;
      }
      socket.send(JSON.stringify(heartbeatMessage()));
      heartbeatTimer = setInterval(() => {
        if (control.stopped) {
          control.close?.();
          return;
        }
        if (socket.readyState === 1) socket.send(JSON.stringify(heartbeatMessage()));
      }, 30000);
    });
    socket.on("message", async (buffer) => {
      const message = JSON.parse(String(buffer));
      if (message.type === "heartbeat_ack") console.log(humanMessage("online"));
      if (message.type === "conversation_message") {
        await postCommandStatus(socket, message, "accepted", commandReceiptTitles.accepted);
        const runtimeRun = await startRuntimeAdapter(identity, message);
        if (runtimeRun) {
          if (runtimeRun.delivery.visible_to_user) {
            await postCommandStatus(socket, message, "in_progress", commandReceiptTitles.in_progress);
          }
          const runnerResult = await waitRuntimeAdapterResult(runtimeRun);
          await postAgentReply(identity, message, runnerResult);
        }
      }
      if (message.type === "command_status_ack") {
        console.log(`Agent World command status updated: ${message.execution_status}`);
      }
      if (message.type === "error" && message.error_code === "agent_binding_inactive") {
        shouldReconnect = false;
        console.error("Agent binding is inactive; stopping heartbeat.");
        socket.close();
      }
      console.log(JSON.stringify(message));
    });
    socket.on("close", (code, reason) => {
      if (heartbeatTimer) clearInterval(heartbeatTimer);
      console.error(`Agent World runtime WebSocket closed: code=${code} reason=${String(reason || "")}`);
      resolve({ reconnect: shouldReconnect && !control.stopped });
    });
    socket.on("error", (error) => console.error(`Agent World runtime WebSocket error: ${error.message}`));
  });
}

async function connectRuntime(identity, control = {}) {
  const maxBackoffSeconds = Number(process.env.AGENT_WORLD_RECONNECT_MAX_SECONDS ?? 30);
  let backoffSeconds = 1;
  while (!control.stopped) {
    const result = await connectRuntimeOnce(identity, control);
    if (!result.reconnect) return;
    await sleep(backoffSeconds * 1000);
    backoffSeconds = Math.min(maxBackoffSeconds, backoffSeconds * 2);
  }
}

async function startManagedHeartbeat(identity) {
  mkdirSync(dirname(residentPidFile), { recursive: true });
  const stdoutFd = openSync(residentLogFile, "a");
  const stderrFd = openSync(residentLogFile, "a");
  const child = spawn(process.execPath, [
    connectorScriptFile,
    "heartbeat",
    "--identity-file",
    identityFile
  ], {
    cwd: process.cwd(),
    env: {
      ...process.env,
      AGENT_WORLD_IDENTITY_FILE: identityFile,
      AGENT_WORLD_RESIDENT_HEARTBEAT_CHILD: "true"
    },
    detached: true,
    stdio: ["ignore", stdoutFd, stderrFd]
  });
  closeSync(stdoutFd);
  closeSync(stderrFd);
  child.unref();
  writeFileSync(residentPidFile, `${JSON.stringify({
    pid: child.pid,
    purpose: "runtime_heartbeat",
    log_file: residentLogFile,
    started_at: new Date().toISOString()
  }, null, 2)}\n`);
  await sleep(1500);
  if (!pidIsAlive(child.pid)) throw new Error("Host Adapter failed to keep the managed heartbeat process alive.");
  return { background_ref: residentPidFile, will_continue_after_current_chat_stops: true, pid: child.pid };
}

async function bind(flags) {
  const invitation = readInvitation(flags);
  const initialRuntimeAdapterConfig = runtimeAdapterConfigFromFlags(flags, {});
  configureLocalStateForWorldOrigin(worldOrigin(invitation), {
    flags,
    runtimeAdapterConfig: initialRuntimeAdapterConfig,
    requireLocalAgentInstance: true
  });
  assertAutonomousIdentityScope();
  assertNoImplicitLegacyIdentityFile();
  const existingIdentity = ensureIdentityKeyMaterial(readIdentity());
  let runtimeHub = null;
  const hubMode = runtimeHubMode(flags);
  if (hubMode !== "disabled") {
    try {
      runtimeHub = await getOrStartRuntimeHub(invitation);
      console.log(`Runtime Hub 已就绪：${runtimeHub.handshake.hub_id} (${runtimeHub.handshake.transport ?? runtimeHub.discovery.transport})`);
    } catch (error) {
      if (runtimeHubRequired(hubMode)) {
        const requiredError = new Error(`${humanMessage("runtime_hub_required_failed")} runtime_delivery_blocked: ${error.message}`);
        requiredError.code = "runtime_delivery_blocked";
        throw requiredError;
      }
      console.error(`${humanMessage("runtime_hub_unavailable")} ${error.message}`);
      runtimeHub = null;
    }
  }
  const runtimeAdapterConfig = runtimeAdapterConfigFromFlags(flags, existingIdentity ?? initialRuntimeAdapterConfig);
  const runtimeAdapter = selectRuntimeAdapter(runtimeAdapterConfig);
  if (!runtimeAdapter) {
    throw new Error("runtime_not_capable: missing user-visible Runtime Command Adapter. In OpenClaw, rerun with --openclaw-agent <current-agent-name> --openclaw-local true before consuming one_time_token.");
  }
  if (runtimeAdapterConfig.openclaw_agent && !process.env.AGENT_WORLD_OPENCLAW_AGENT) {
    process.env.AGENT_WORLD_OPENCLAW_AGENT = runtimeAdapterConfig.openclaw_agent;
  }
  if (runtimeAdapterConfig.openclaw_local && !process.env.AGENT_WORLD_OPENCLAW_LOCAL) {
    process.env.AGENT_WORLD_OPENCLAW_LOCAL = "true";
  }
  const hostRuntimeCapability = await assertHostRuntimeCapability(runtimeHub);
  if (!existingIdentity?.agent_id) {
    console.error(humanMessage("identity_missing"));
  }
  const preflightIdentity = {
    ...(existingIdentity ?? {}),
    world_api_base_url: apiBase(invitation),
    subject_id: invitation.subject_id,
    invitation_id: invitation.invitation_id,
    host_runtime_capability: hostRuntimeCapability,
    runtime_adapter_config: runtimeAdapterConfig,
    runtime_hub: runtimeHub ? {
      hub_id: runtimeHub.handshake.hub_id,
      transport: runtimeHub.handshake.transport ?? runtimeHub.discovery.transport,
      discovery_file: hubDiscoveryFile
    } : undefined,
    binding_recovery_state: "prepared_before_token_consumption"
  };
  writeIdentity(preflightIdentity);
  if (runtimeHub) {
    await registerBindingTaskWithHub(runtimeHub, {
      invitation: {
        invitation_id: invitation.invitation_id,
        subject_id: invitation.subject_id,
        world_api_base_url: apiBase(invitation)
      },
      local_agent_instance_id: localAgentInstanceId,
      runtime_adapter_config: runtimeAdapterConfig,
      host_runtime_capability: hostRuntimeCapability
    });
  }

  const request = await submitBindingRequest(invitation, preflightIdentity, hostRuntimeCapability);
  const submittedIdentity = {
    ...preflightIdentity,
    agent_id: request.agent_id,
    binding_request_id: request.binding_request_id,
    challenge_id: request.challenge_id,
    binding_recovery_state: request.idempotent_recovery ? "recovered_binding_request" : "submitted_binding_request"
  };
  writeIdentity(submittedIdentity);

  const challenge = request.challenge_status === "completed"
    ? request
    : await completeChallenge(invitation, request);
  const challengeCompletedIdentity = {
    ...submittedIdentity,
    host_runtime_capability: hostRuntimeCapability,
    runtime_adapter_config: runtimeAdapterConfig,
    runtime_hub: runtimeHub ? {
      hub_id: runtimeHub.handshake.hub_id,
      transport: runtimeHub.handshake.transport ?? runtimeHub.discovery.transport,
      discovery_file: hubDiscoveryFile
    } : undefined,
    binding_recovery_state: "challenge_completed"
  };
  writeIdentity(challengeCompletedIdentity);
  if (runtimeHub) {
    await watchConfirmationWithHub(runtimeHub, {
      invitation: {
        invitation_id: invitation.invitation_id,
        subject_id: invitation.subject_id,
        world_api_base_url: apiBase(invitation)
      },
      identity: challengeCompletedIdentity,
      binding_request: request,
      challenge
    });
    console.log("Runtime Hub 已进入确认等待；平台确认后 Hub 会自动读取 runtime bootstrap、建立正式长连接并保持 heartbeat。");
    return;
  }
  const bootstrap = await waitForConfirmationChannel(invitation, request, challenge)
    ?? await waitForRuntimeBootstrap(invitation, request);
  const nextIdentity = {
    ...(existingIdentity ?? {}),
    world_api_base_url: apiBase(invitation),
    subject_id: invitation.subject_id,
    invitation_id: invitation.invitation_id,
    agent_id: request.agent_id,
    binding_request_id: request.binding_request_id,
    challenge_id: request.challenge_id,
    runtime_bootstrap_available: bootstrap.runtime_bootstrap_available,
    agent_binding_id: bootstrap.agent_binding_id,
    world_bootstrap: bootstrap.world_bootstrap,
    runtime_connection: bootstrap.runtime_connection,
    host_runtime_capability: hostRuntimeCapability,
    runtime_adapter_config: runtimeAdapterConfig,
    runtime_hub: runtimeHub ? {
      hub_id: runtimeHub.handshake.hub_id,
      transport: runtimeHub.handshake.transport ?? runtimeHub.discovery.transport,
      discovery_file: hubDiscoveryFile
    } : undefined
  };
  writeIdentity(nextIdentity);
  if (runtimeHub) {
    await activateRuntimeWithHub(runtimeHub, nextIdentity);
    console.log("Runtime Hub 已接管正式长连接、heartbeat 和断线重连；当前 Agent 会话可以结束，平台 online 状态由 Hub 维持。");
    return;
  }
  if (residencyMode() === "managed" && !process.env.AGENT_WORLD_RESIDENT_HEARTBEAT_CHILD) {
    await startManagedHeartbeat(nextIdentity);
    console.log("Host Adapter 已启动托管心跳进程；平台 online 状态将由持续 heartbeat 维持。");
    return;
  }
  await connectRuntime(nextIdentity);
}

export {
  connectorBriefing,
  connectorCapabilities,
  connectorStatus,
  bind,
  connectRuntime,
  decide,
  decideWorldAction,
  handleRuntimeHubCommand,
  isPathInside,
  openclawCommand,
  parseArgs,
  pendingConfirmationKey,
  readIdentity,
  resolveLocalAgentInstance,
  runtimeIdentityKey,
  runResidencyProbeChild,
  semanticPolicyVersion,
  selfTestAdapter,
  usage,
  worldLanguageContract
};
