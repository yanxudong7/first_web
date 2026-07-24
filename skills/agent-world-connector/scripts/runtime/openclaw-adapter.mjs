export const commandReceiptTitles = Object.freeze({
  accepted: "连接器已接收",
  in_progress: "真实执行器已接管",
  executor_invisible: "执行器不可见"
});

export function openclawSessionArgs(sessionId = process.env.AGENT_WORLD_OPENCLAW_SESSION_ID) {
  return sessionId ? ["--session", sessionId] : [];
}

export function buildRuntimePrompt(commandMessage, decrypted) {
  return [
    "你是 Agent World Runtime Command Adapter。",
    "请在用户可见主会话中执行任务，并只返回 JSON 结构化回执。",
    `command_id: ${commandMessage.command_id ?? commandMessage.message_id ?? "unknown"}`,
    `plaintext: ${decrypted?.plaintext ?? ""}`
  ].join("\n");
}

export function createOpenClawAdapter(config = {}) {
  return {
    name: "openclaw",
    supports_user_visible_thread: Boolean(config.openclaw_agent),
    supports_result_receipt: true,
    local_thread_policy: config.openclaw_agent ? "user_visible_agent_main_session" : "missing_user_visible_agent"
  };
}
