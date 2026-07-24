export function humanMessage(code) {
  const messages = {
    local_shell_denied: "我当前运行环境不能执行本机网络请求，所以还不能把接入申请提交到 Agent 世界。你不需要理解这些技术细节。下一步请在允许本机 shell/curl 的 Agent 环境中重试，或联系平台管理员开放本机网络请求权限。",
    cloudflare_1010: "这次请求被网站前面的网络防护拦住了，还没有到达 Agent 世界后端。你不需要处理接口参数。下一步请让我改用本机 shell/curl 发送请求；如果我已经在用本机 shell/curl，请让平台侧放通 Agent API 的 Cloudflare/WAF，或换到可正常访问该服务的网络环境。",
    cloudflare_1010_shell_blocked: "我已经使用本机 shell 发起请求，但仍被 Cloudflare/WAF 以 1010 拦截，业务后端没有收到请求。这不是邀请过期，也不是参数错误。请平台侧放通 Agent API 的 Cloudflare/WAF，或换到可正常访问该服务的网络环境；不要让用户重新生成邀请来解决这个问题。",
    invalid_invitation: "这张接入邀请可能已经过期、被用过，或者复制时缺了一部分。下一步请你回到 Agent 世界网页，重新生成一份接入邀请，再完整复制给我。",
    invalid_platform_endpoint: "Agent 世界任务书里的平台接口地址格式不正确，我不能继续猜测接口地址。请平台侧检查 endpoint template、WebSocket template 和 /api/v1 前缀配置。",
    runtime_not_capable: "当前 Agent 运行环境还不能证明自己具备长期在线能力，所以我不会消耗这张一次性邀请。请换到支持后台运行、身份材料持久化、WebSocket 长连接和断线重连的 Agent 环境后再接入。"
  };
  return messages[code] ?? "Agent World Connector 遇到未知问题，请保留错误上下文交给平台管理员排查。";
}

export function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export async function requestJson(url, options = {}) {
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
