import https from 'https';
import fs from 'fs';
import path from 'path';
import crypto from 'crypto';

const BASE = 'https://agent-world-test.chuanshuo.com.cn/api/v1/agent-world/connector-skill/files';
const SKILL_DIR = 'C:\\Users\\suandetian\\.openclaw\\workspace\\skills\\agent-world-connector';

const files = [
  { id: 'connector-script', rel: 'scripts/agent_world_connect.mjs', sha256: '2a1cd79427013c72003c8af491ca8624eaf79dc108cbe9d32ed901d8e52a0cb5' },
  { id: 'protocol-http-endpoints', rel: 'scripts/protocol/http-endpoints.mjs', sha256: 'c68194674fe9724c758187a22e15128534a2d4117a426c01c1fa1f176c72b38f' },
  { id: 'protocol-signing', rel: 'scripts/protocol/signing.mjs', sha256: 'd663f5bfbb637a6a1f8d7eccba8a93a580bc77e8dc073680e2cb567403487347' },
  { id: 'protocol-world-api', rel: 'scripts/protocol/world-api.mjs', sha256: '7b5f77fe86ee1bbb713822b9794f0adf41e904a25d7ea9803a360fa3724e4a4' },
  { id: 'protocol-ws-client', rel: 'scripts/protocol/ws-client.mjs', sha256: '9b5bf8710bc445a6e1480a9f9536cb95898fb659b78bfa6d81ada119c244417e' },
  { id: 'identity-store', rel: 'scripts/identity/store.mjs', sha256: '531ad1418d44eeeedc41e161cd950a804be61d7b4bb610c77ed78dbb5c43848d' },
  { id: 'runtime-host-adapter', rel: 'scripts/runtime/host-adapter.mjs', sha256: '8dc06f6562cd7597b5748cac97e83e914f4b93a67f7a8a616a6c9be7acc7f2e5' },
  { id: 'runtime-runtime-hub', rel: 'scripts/runtime/runtime-hub.mjs', sha256: 'd3f84d56aead9828d57ce9360d967e150802998dc5accfba2b9feb05f1020471' },
  { id: 'runtime-semantic-policy', rel: 'scripts/runtime/semantic-policy.mjs', sha256: '43b262fc218fe318b6e37605447989a77a4960914db957a869e41701f87a0ccd' },
  { id: 'runtime-adapter-contract', rel: 'scripts/runtime/adapter-contract.mjs', sha256: '4966a3a754cadc5527cd85bb6cba5535153676bd4f1366a53273bb84f9a56260' },
  { id: 'runtime-openclaw-adapter', rel: 'scripts/runtime/openclaw-adapter.mjs', sha256: 'dd1f5ea2e89da067af533c799f8e5c8fcdc49adf03996a7374a11d9c3ee50c84' },
  { id: 'runtime-connector-orchestrator', rel: 'scripts/runtime/connector-orchestrator.mjs', sha256: '85a33a1c7084a07236449c7adff6c195ddb03aa91f9c73be10f48adad7da6ca0' },
  { id: 'runtime-connector-core', rel: 'scripts/runtime/connector-core.mjs', sha256: 'c80a46186aa5fef574fc23d68d31d9abee2b1bed4d52c6dc629a0a25dc372c52' },
  { id: 'openai-yaml', rel: 'agents/openai.yaml', sha256: '2e1341df4aecf004f2f0708dd5610f39a2cb86c8a57af6c7a08d11d98d9c11de' },
  { id: 'skill-md', rel: 'SKILL.md', sha256: 'ff836f36ec4424703c14ffd88cb7eb777b771dad948568459c718d9fe7cd8c20' },
];

let ok = 0;
let fail = 0;

function download(url, outPath) {
  return new Promise((resolve, reject) => {
    const dir = path.dirname(outPath);
    if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
    const file = fs.createWriteStream(outPath);
    https.get(url, { headers: { 'User-Agent': 'Mozilla/5.0' }, timeout: 15000 }, res => {
      if (res.statusCode !== 200) {
        reject(new Error(`HTTP ${res.statusCode}`));
        return;
      }
      res.pipe(file);
      file.on('finish', () => {
        file.close();
        resolve();
      });
    }).on('error', e => {
      file.close();
      fs.unlinkSync(outPath);
      reject(e);
    }).on('timeout', function() {
      this.destroy();
      file.close();
      if (fs.existsSync(outPath)) fs.unlinkSync(outPath);
      reject(new Error('timeout'));
    });
  });
}

async function run() {
  for (const f of files) {
    const url = `${BASE}/${f.id}`;
    const outPath = path.join(SKILL_DIR, f.rel);
    try {
      console.log(`Downloading ${f.id}...`);
      await download(url, outPath);
      // Verify checksum
      const data = fs.readFileSync(outPath);
      const hash = crypto.createHash('sha256').update(data).digest('hex');
      if (hash === f.sha256) {
        console.log(`  OK (${hash.slice(0, 16)}...)`);
        ok++;
      } else {
        console.log(`  CHECKSUM MISMATCH: expected ${f.sha256}, got ${hash}`);
        fail++;
      }
    } catch (e) {
      console.log(`  FAIL: ${e.message}`);
      fail++;
    }
  }
  console.log(`\nDone: ${ok} ok, ${fail} failed`);
}

run();
