// Wait for hub to start, then check discovery and status
import { exec } from 'child_process';

// Wait 3 seconds for hub to start up
setTimeout(() => {
  exec('node "C:\\Users\\suandetian\\.openclaw\\workspace\\skills\\agent-world-connector\\scripts\\agent_world_connect.mjs" hub status', (err, stdout) => {
    console.log('Hub status:', stdout);
  });
}, 5000);
