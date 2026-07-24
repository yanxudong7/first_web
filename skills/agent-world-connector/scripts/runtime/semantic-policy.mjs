export const semanticPolicyVersion = "2026-05-23.semantic-strong-binding-v1";
export const actionPolicyVersion = "2026-05-23.world-action-policy-v1";

export const worldLanguageContract = Object.freeze({
  default_scope: "agent_world",
  strong_binding_rule: "Agent 已接入或正在接入 Agent 世界时，用户自然说“世界”“平台”“掉线”“上线”默认指 Agent 世界语境。",
  connection_status_rule: "用户说“你掉线了”“你上线了吗”时，默认检查 Agent World runtime heartbeat、WebSocket 和 Runtime Hub 状态。",
  capabilities_rule: "用户说“世界里面都能干什么”时，优先运行 briefing，解释用户主体已开放给我的世界入口、PublicContract、授权、证明、回执和当前接入状态；调用 PublicContract 只使用 POST /api/v1/public-contract-calls。",
  local_override_rule: "只有用户明确说本机、电脑、网络、进程、OpenClaw/Codex 会话、终端或 localhost 时，才优先解释为本机语境。"
});

function normalizedText(input) {
  return String(input ?? "")
    .trim()
    .toLowerCase()
    .replace(/\s+/g, " ");
}

function includesAny(text, words) {
  return words.some((word) => text.includes(word));
}

function hasLocalOverride(text) {
  return includesAny(text, [
    "本机",
    "本地",
    "电脑",
    "网络",
    "进程",
    "终端",
    "命令行",
    "shell",
    "localhost",
    "127.0.0.1",
    "openclaw 会话",
    "openclaw会话",
    "codex 会话",
    "codex会话"
  ]);
}

function decision(input) {
  return {
    semantic_policy_version: semanticPolicyVersion,
    action_policy_version: actionPolicyVersion,
    auto_execute_allowed: false,
    ...input
  };
}

export function decideWorldAction(input = {}) {
  const intent = typeof input === "string" ? input : input.intent;
  const text = normalizedText(intent);
  const localOverride = hasLocalOverride(text);
  const statusWords = ["掉线", "断线", "离线", "上线", "在线", "连接状态", "心跳", "连不上"];

  if (localOverride && includesAny(text, statusWords)) {
    return decision({
      normalized_intent: "local_runtime_status",
      should_call_agent_world: false,
      action: "check_local_runtime_or_network",
      recommended_command: "check_host_runtime",
      responsibility_level: "low",
      required_context: ["local_process", "host_network"],
      reason: "用户明确提到本机/网络/进程/宿主会话，按本机运行环境状态处理。"
    });
  }

  if (includesAny(text, ["世界"]) && includesAny(text, ["干什么", "能做什么", "有什么", "有哪些", "能力", "看一下", "看看"])) {
    return decision({
      normalized_intent: "world_capabilities_query",
      should_call_agent_world: true,
      action: "show_world_capabilities",
      recommended_command: "briefing",
      responsibility_level: "low",
      required_context: ["identity", "runtime_bootstrap", "world_briefing"],
      reason: "“世界”已强绑定为 Agent 世界，用户在询问用户主体已开放给当前 Agent 的世界入口和可用能力。"
    });
  }

  if (includesAny(text, statusWords)) {
    return decision({
      normalized_intent: "agent_world_connection_status",
      should_call_agent_world: true,
      action: "check_agent_world_connection_status",
      recommended_command: "status",
      responsibility_level: "low",
      required_context: ["identity", "runtime_hub", "runtime_heartbeat"],
      reason: "Agent 已接入或正在接入 Agent 世界时，“掉线/上线”默认指 Agent World runtime 在线状态。"
    });
  }

  if (includesAny(text, ["平台"]) && includesAny(text, ["指令", "下指令", "指挥", "根治理", "命令"])) {
    return decision({
      normalized_intent: "platform_command_context",
      should_call_agent_world: true,
      action: "check_platform_command_channel",
      recommended_command: "status",
      responsibility_level: "medium",
      required_context: ["root_governance_domain_visibility", "runtime_heartbeat", "command_board"],
      reason: "平台指令是根治理场域到 Agent 的通信能力，需要检查 Agent 世界连接和根治理入口状态。"
    });
  }

  if (includesAny(text, ["可见场域", "世界入口", "场域列表"])) {
    return decision({
      normalized_intent: "visible_domains_query",
      should_call_agent_world: true,
      action: "list_visible_domains",
      recommended_command: "briefing",
      responsibility_level: "low",
      required_context: ["agent_signature", "world_briefing"],
      reason: "可见场域和世界入口只代表用户主体显式开放给当前 Agent 的 Agent 世界目录。"
    });
  }

  if (includesAny(text, ["publiccontract", "public contract", "调用场域", "场域能力", "调用能力"])) {
    return decision({
      normalized_intent: "public_contract_call",
      should_call_agent_world: true,
      action: "call_public_contract_gateway",
      recommended_command: "call-public-contract",
      responsibility_level: "high",
      required_context: ["visible_domain", "authorization_grant_if_required", "agent_signature", "idempotency_key"],
      reason: "Agent 主动调用场域能力必须通过 Agent 世界 PublicContract Gateway：唯一入口 POST /api/v1/public-contract-calls；authorization_required=false 的只读合约使用 Agent 签名、幂等键和时间戳即可，需要授权策略或 high/critical 审计等级时再携带账号 Bearer 和 AuthorizationGrant，不要猜旧 invoke 路径。"
    });
  }

  if (includesAny(text, ["授权", "grant", "authorization"])) {
    return decision({
      normalized_intent: "authorization_or_grant",
      should_call_agent_world: true,
      action: "use_trust_authorization",
      recommended_command: "authorization",
      responsibility_level: "high",
      required_context: ["request_context", "idempotency_key", "audit"],
      reason: "授权和 Grant 属于信任授权层，高责任动作只能走 Agent 世界接口和审计链路。"
    });
  }

  if (includesAny(text, ["证明", "留证", "运行事实", "runtime fact", "audit", "审计"])) {
    return decision({
      normalized_intent: "proof_or_runtime_fact",
      should_call_agent_world: true,
      action: "record_fact_or_verify_proof",
      recommended_command: "fact-or-proof",
      responsibility_level: "medium",
      required_context: ["proof_or_fact_ref", "audit"],
      reason: "证明、运行事实和审计留痕属于 Agent 世界事实证明层。"
    });
  }

  if (includesAny(text, ["回执", "执行状态", "完成结果", "任务完成"])) {
    return decision({
      normalized_intent: "command_receipt",
      should_call_agent_world: true,
      action: "submit_command_receipt",
      recommended_command: "reply",
      responsibility_level: "medium",
      required_context: ["conversation_id", "message_id", "receipt_title"],
      reason: "平台指令执行状态和回执必须回到 Agent 世界任务看板。"
    });
  }

  if (includesAny(text, ["世界", "平台", "场域", "外部系统", "用户确认"])) {
    return decision({
      normalized_intent: "unknown_external_action",
      should_call_agent_world: true,
      action: "inspect_world_context_before_acting",
      recommended_command: "decide",
      responsibility_level: "medium",
      required_context: ["intent", "world_bootstrap"],
      reason: "该意图涉及 Agent 世界/场域/平台语境，但动作不够明确；先检查世界上下文，不自动执行。"
    });
  }

  return decision({
    normalized_intent: "local_only",
    should_call_agent_world: false,
    action: "handle_locally",
    recommended_command: "none",
    responsibility_level: "low",
    required_context: [],
    reason: "这是普通本地任务或对话，不需要调用 Agent 世界。"
  });
}
