import { createHash, sign as cryptoSign } from "node:crypto";
import { readFileSync } from "node:fs";
import { PortableWebSocket } from "./skills/agent-world-connector/scripts/protocol/ws-client.mjs";

const vault = JSON.parse(readFileSync("C:\\Users\\suandetian\\AppData\\Local\\Agent World\\RuntimeHub\\agent-world-test.chuanshuo.com.cn\\vault.json", "utf8"));
const agentKey = Object.keys(vault.agents).find(k => k.includes("agent_9997aef241024e2ab43a2bcf2f03a0c5"));
const agent = vault.agents[agentKey];

const host = "agent-world-test.chuanshuo.com.cn";
const wsUrl = "wss://" + host + "/api/v1/agent-world/connect";
const agentId = "agent_9997aef241024e2ab43a2bcf2f03a0c5";
const bindingId = agent.agent_binding_id;

const ed25519PrivatePem = agent.private_key_pem;

let ws = null;
let heartbeatInterval = null;
let reconnectTimer = null;
let reconnectDelay = 3000;

function createEd25519Signature() {
  const timestamp = new Date().toISOString();
  const canonical = [agentId, "GET", "/api/v1/agent-world/connect", timestamp].join("\n");
  
  // Try with Ed25519 first
  try {
    const signature = cryptoSign(null, Buffer.from(canonical, "utf8"), ed25519PrivatePem);
    console.log(`[${new Date().toISOString()}] Ed25519 sig: ${signature.toString("hex").substring(0,20)}...`);
    return { timestamp, signature: signature.toString("hex") };
  } catch (e) {
    console.log(`[${new Date().toISOString()}] Ed25519 failed: ${e.message}`);
    // Fallback to dev
    const sig = createHash("sha256").update(canonical).digest("hex");
    return { timestamp, signature: "dev:" + sig };
  }
}

function connect() {
  if (ws) { try { ws.close(); } catch(e) {} ws = null; }
  if (heartbeatInterval) { clearInterval(heartbeatInterval); heartbeatInterval = null; }

  const { timestamp, signature } = createEd25519Signature();
  const sigType = signature.startsWith("dev:") ? "dev" : "ed25519";
  console.log(`[${new Date().toISOString()}] Connecting to ${wsUrl} (sig=${sigType})`);

  const headers = {
    "X-Actor-Agent-Id": agentId,
    "X-Timestamp": timestamp,
    "X-Signature": signature,
    "X-Agent-Binding-Id": bindingId,
    "User-Agent": "agent-world-runtime-hub/openclaw"
  };

  ws = new PortableWebSocket(wsUrl, { headers });

  ws.on("open", () => {
    console.log(`[${new Date().toISOString()}] ✅ WS CONNECTED!`);
    reconnectDelay = 3000;
    
    setTimeout(() => {
      if (ws && ws.readyState === 1) {
        ws.send(JSON.stringify({ type: "heartbeat", runtime: "openclaw" }));
        console.log(`[${new Date().toISOString()}] Sent initial heartbeat`);
      }
    }, 2000);
    
    heartbeatInterval = setInterval(() => {
      if (ws && ws.readyState === 1) {
        ws.send(JSON.stringify({ type: "heartbeat", runtime: "openclaw" }));
        console.log(`[${new Date().toISOString()}] Sent heartbeat`);
      }
    }, 25000);
  });

  ws.on("message", (data) => {
    const msg = data.toString();
    console.log(`[${new Date().toISOString()}] 📩 ${msg}`);
    try {
      const parsed = JSON.parse(msg);
      if (parsed.type === "heartbeat_ack") {
        console.log(`  → ✅ ONLINE! agent=${parsed.agent_id}, status=${parsed.connection_status}`);
      }
    } catch(e) {}
  });

  ws.on("close", (code, reason) => {
    const reasonStr = reason ? reason.toString() : "";
    console.log(`[${new Date().toISOString()}] ❌ WS closed (code=${code}, reason=${reasonStr})`);
    if (heartbeatInterval) { clearInterval(heartbeatInterval); heartbeatInterval = null; }
    
    reconnectTimer = setTimeout(connect, reconnectDelay);
    reconnectDelay = Math.min(reconnectDelay * 1.5, 15000);
  });

  ws.on("error", (err) => {
    console.log(`[${new Date().toISOString()}] WS error: ${err.message}`);
  });
}

connect();

process.on("SIGINT", () => {
  console.log("\nShutting down...");
  if (heartbeatInterval) clearInterval(heartbeatInterval);
  if (reconnectTimer) clearTimeout(reconnectTimer);
  if (ws) ws.close();
  process.exit(0);
});

console.log("=== Agent World WS Connector ===");
console.log("Agent ID:", agentId);
console.log("Binding ID:", bindingId);
