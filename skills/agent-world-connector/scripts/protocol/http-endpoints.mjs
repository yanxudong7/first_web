const documentedEndpointPrefixes = [
  "/api/v1/agent-binding/requests",
  "/api/v1/agent-world/briefing",
  "/api/v1/agent-world/visible-domains",
  "/api/v1/agent-world/connect",
  "/api/v1/agent-conversations/"
];

function humanMessage(code) {
  const messages = {
    invalid_platform_endpoint: "Agent 世界任务书里的平台接口地址格式不正确，我不能继续猜测接口地址。请平台侧检查 endpoint template、WebSocket template 和 /api/v1 前缀配置。"
  };
  return messages[code] ?? "Agent World Connector 遇到未知问题，请保留错误上下文交给平台管理员排查。";
}

export function apiBase(invitationOrIdentity) {
  return String(invitationOrIdentity.world_api_base_url ?? invitationOrIdentity.worldApiBaseUrl ?? "").replace(/\/$/, "");
}

export function apiOrigin(input) {
  const base = apiBase(input);
  const parsed = new URL(base);
  return `${parsed.protocol}//${parsed.host}`;
}

export function normalizeServerTemplateEndpoint(input, endpointPath) {
  if (/^https?:\/\//i.test(String(endpointPath))) return String(endpointPath);
  const path = String(endpointPath ?? "");
  if (!documentedEndpointPrefixes.some((prefix) => path === prefix || path.startsWith(prefix))) {
    throw new Error(`${humanMessage("invalid_platform_endpoint")} Invalid Agent World endpoint template path: ${path}`);
  }
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${apiOrigin(input)}${normalizedPath}`;
}

export function normalizeWebSocketUrl(input, endpoint) {
  const base = apiBase(input);
  const host = new URL(base).host;
  const template = endpoint?.websocket_url_template;
  if (typeof template === "string" && template.trim()) {
    const url = template.replace("{host}", host);
    if (!/^wss?:\/\//i.test(url)) {
      throw new Error(`${humanMessage("invalid_platform_endpoint")} Invalid Agent World WebSocket URL template: ${template}`);
    }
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

export { documentedEndpointPrefixes };
