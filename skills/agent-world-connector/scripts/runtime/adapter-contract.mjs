export const validRunnerStatuses = new Set([
  "completed",
  "failed",
  "waiting_for_user_confirmation",
  "runtime_connected_but_not_user_visible"
]);

export function isRunnerJsonResult(value) {
  return Boolean(
    value
    && typeof value === "object"
    && validRunnerStatuses.has(value.status)
    && typeof value.receipt_title === "string"
    && value.receipt_title.trim()
    && !String(value.receipt_title).includes("30字内标题")
  );
}

export function findRunnerJsonResult(value, seen = new Set()) {
  if (!value || typeof value !== "object") return null;
  if (seen.has(value)) return null;
  seen.add(value);
  if (isRunnerJsonResult(value)) return value;
  if (Array.isArray(value)) {
    for (const item of value) {
      const found = findRunnerJsonResult(item, seen);
      if (found) return found;
    }
    return null;
  }
  for (const item of Object.values(value)) {
    const found = findRunnerJsonResult(item, seen);
    if (found) return found;
  }
  return null;
}

export function extractRunnerJsonResult(text) {
  const trimmed = String(text ?? "").trim();
  if (!trimmed) return null;
  try {
    const parsed = JSON.parse(trimmed);
    const direct = findRunnerJsonResult(parsed);
    if (direct) return direct;
  } catch {
    // Keep scanning mixed stdout/stderr output below.
  }
  const jsonCandidates = trimmed.match(/\{[\s\S]*\}/g) ?? [];
  for (const candidate of jsonCandidates) {
    try {
      const found = findRunnerJsonResult(JSON.parse(candidate));
      if (found) return found;
    } catch {
      // Ignore malformed log fragments.
    }
  }
  return null;
}

export function parseRunnerResult(text) {
  const parsed = extractRunnerJsonResult(text);
  if (parsed) return parsed;
  return {
    status: "failed",
    receipt_title: "执行器未返回结构化结果",
    receipt_summary: String(text ?? "").slice(0, 120),
    raw_output: String(text ?? "")
  };
}

export function adapterCapabilityDeclaration(adapter, selfTestResult = "not_run") {
  return {
    runtime_adapter: adapter?.name ?? "unknown",
    supports_user_visible_thread: Boolean(adapter?.supports_user_visible_thread),
    supports_result_receipt: Boolean(adapter?.supports_result_receipt),
    local_thread_policy: adapter?.local_thread_policy ?? "unknown",
    last_self_test_result: selfTestResult
  };
}
