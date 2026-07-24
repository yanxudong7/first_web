#!/usr/bin/env node
import {
  bind,
  connectorBriefing,
  connectorCapabilities,
  connectorStatus,
  connectRuntime,
  decide,
  handleRuntimeHubCommand,
  parseArgs,
  readIdentity,
  runResidencyProbeChild,
  selfTestAdapter,
  usage
} from "./runtime/connector-core.mjs";

async function main() {
  const { command, flags, positionals } = parseArgs();
  if (command === "help" || flags.help) return usage();
  if (command === "hub") return handleRuntimeHubCommand(positionals[0] ?? "status", flags);
  if (command === "bind") return bind(flags);
  if (command === "decide") return decide(flags, positionals);
  if (command === "status") return connectorStatus(flags);
  if (command === "briefing") return connectorBriefing(flags);
  if (command === "capabilities") return connectorCapabilities(flags);
  if (command === "heartbeat") return connectRuntime(readIdentity());
  if (command === "self-test-adapter") return selfTestAdapter();
  if (command === "residency-probe-child") return runResidencyProbeChild(flags);
  throw new Error(`Unknown command: ${command}`);
}

main().catch((error) => {
  console.error(error.message || "Agent World Connector 遇到未知问题，请保留错误上下文交给平台管理员排查。");
  process.exit(1);
});
