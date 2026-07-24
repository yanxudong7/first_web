import { createHmac, randomBytes } from "node:crypto";
import { homedir, tmpdir } from "node:os";
import { resolve } from "node:path";
import { safeScopeName } from "../identity/store.mjs";

export function runtimeHubPlatformDefaults(osName, scope = "default") {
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
  const xdgConfig = process.env.XDG_CONFIG_HOME
    ? resolve(process.env.XDG_CONFIG_HOME, "agent-world/runtime-hub", scopedDir)
    : resolve(home, ".config/agent-world/runtime-hub", scopedDir);
  const base = xdgRuntime || xdgConfig || resolve(tmpdir(), `agent-world-runtime-hub-${process.getuid?.() ?? "user"}`);
  return {
    platform: "linux",
    discovery_file: resolve(base, "discovery.json"),
    config_dir: xdgConfig,
    residency: "systemd user service preferred",
    vault: "Secret Service/libsecret or encrypted user-private files"
  };
}

export function runtimeHubSignature(secret, input) {
  return createHmac("sha256", secret)
    .update([input.hub_id, input.nonce, input.world_api_origin].join("\n"))
    .digest("hex");
}

export function runtimeHubSelfTestDeclaration(hub, defaults = runtimeHubPlatformDefaults(process.platform)) {
  return {
    host_adapter_mode: "runtime_hub",
    managed_by_runtime_hub: true,
    runtime_hub_id: hub.handshake.hub_id,
    runtime_hub_transport: hub.handshake.transport ?? hub.discovery.transport ?? "loopback_http",
    runtime_hub_self_test: {
      status: "passed",
      proof: "local_runtime_hub_handshake_and_vault_probe",
      platform: hub.handshake.platform_adapter?.platform ?? defaults.platform
    }
  };
}

export function runtimeHubHandshakePayload(hubId, worldApiOrigin) {
  const nonce = randomBytes(16).toString("hex");
  return { hub_id: hubId, nonce, world_api_origin: worldApiOrigin };
}
