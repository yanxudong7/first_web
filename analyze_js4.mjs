import https from 'https';

const url = 'https://agent-world-test.chuanshuo.com.cn/assets/index-CBHn6AiF.js';

https.get(url, {headers: {'User-Agent': 'Mozilla/5.0'}}, res => {
  let data = '';
  res.on('data', chunk => data += chunk);
  res.on('end', () => {
    // Extract component names and meaningful strings
    // Find strings that look like URLs or endpoints (API paths)
    const endpointRe = /['"`](\/[a-z0-9_-]+(?:\/[a-z0-9_-]+)*)['"`]/gi;
    let m;
    const endpoints = new Set();
    while ((m = endpointRe.exec(data)) !== null) {
      const path = m[1];
      if (path.startsWith('/') && path.length > 3 && path.length < 60 && !path.includes('{')) {
        endpoints.add(path);
      }
    }
    console.log('=== Path strings found in JS ===');
    for (const p of [...endpoints].sort()) {
      console.log(`  ${p}`);
    }

    // Look specifically for React component with invite logic
    console.log('\n=== Extract meaningful strings near invite-related code ===');
    // The hash fragment contains task_access_token
    // Find where the invite invite code / task token might be processed
    const inviteIdx = data.indexOf('agent-invite');
    if (inviteIdx > -1) {
      // Print a big chunk around the invite-related code
      const start = Math.max(0, inviteIdx - 500);
      const end = Math.min(data.length, inviteIdx + 500);
      console.log(data.substring(start, end));
    }
    
    console.log('\n\n=== Looking for where hash/token is extracted ===');
    const hashPatterns = ['hash', 'token', 'access_token', 'location'];
    for (const p of hashPatterns) {
      let idx = 0;
      while ((idx = data.indexOf(`.${p}`, idx)) !== -1) {
        const snippet = data.substring(Math.max(0, idx - 30), Math.min(data.length, idx + 50));
        console.log(`  [.${p}] ...${snippet}...`);
        idx += 1;
      }
    }
  });
}).on('error', e => console.error('Error:', e.message));
