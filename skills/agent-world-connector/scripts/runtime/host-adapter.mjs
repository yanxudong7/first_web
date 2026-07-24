export function residencyMode() {
  return String(process.env.AGENT_WORLD_RESIDENCY_MODE ?? (process.env.AGENT_WORLD_OPENCLAW_AGENT ? "managed" : "none")).toLowerCase();
}

export function runtimeHubMode(flags = {}) {
  return String(flags["runtime-hub"] ?? process.env.AGENT_WORLD_RUNTIME_HUB_MODE ?? "hub_preferred").toLowerCase();
}

export function runtimeHubRequired(mode) {
  return ["required", "require", "hub_required", "runtime_hub_required"].includes(String(mode).toLowerCase());
}

export function hostRuntimeCapabilityFromSelfTest(residency, persistencePassed) {
  const residencySelfTestResult = {
    status: residency.passed ? "passed" : "failed",
    proof: "host_adapter_managed_connector_probe",
    ...residency
  };
  return {
    supports_background_residency: Boolean(residency.passed),
    supports_identity_persistence: Boolean(persistencePassed),
    supports_websocket_heartbeat: Boolean(residency.passed),
    supports_disconnect_reconnect: Boolean(residency.passed),
    residency_mode: residency.mode,
    residency_self_test: residencySelfTestResult
  };
}
