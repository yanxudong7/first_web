import https from 'https';

const url = 'https://agent-world-test.chuanshuo.com.cn/assets/index-CBHn6AiF.js';

https.get(url, {headers: {'User-Agent': 'Mozilla/5.0'}}, res => {
  let data = '';
  res.on('data', chunk => data += chunk);
  res.on('end', () => {
    // Find the zm function definition
    const zmIdx = data.indexOf('function zm(');
    if (zmIdx !== -1) {
      console.log('=== zm function definition ===');
      // Print a good chunk
      console.log(data.substring(zmIdx, Math.min(zmIdx + 300, data.length)));
    }
    
    // Find all invoke/request patterns
    console.log('\n=== All unique strings that look like API endpoints ===');
    const apiRe = /[`'"](\/[a-zA-Z0-9_\/{}[\]-]+)[`'"]/g;
    const apis = new Set();
    let m;
    while ((m = apiRe.exec(data)) !== null) {
      const path = m[1];
      // filter for real API paths
      if (path.startsWith('/api/') || path.includes('invite') || path.includes('agent') || path.includes('task') || path.includes('bind') || path.includes('register')) {
        apis.add(path);
      }
    }
    for (const p of [...apis].sort()) {
      console.log(p);
    }

    // Search for any endpoint patterns near invite/agent/task/bind keywords
    console.log('\n=== Context around invite/agent/task/bind/register ===');
    const keywords = ['invite', 'agent_world', 'task_access', 'bind', 'register', 'self_intro'];
    for (const kw of keywords) {
      let searchIdx = 0;
      while ((searchIdx = data.indexOf(kw, searchIdx)) !== -1) {
        const snippet = data.substring(Math.max(0, searchIdx - 60), Math.min(data.length, searchIdx + kw.length + 60));
        console.log(`  ...${snippet}...`);
        searchIdx += 1;
      }
    }

    // Check what endpoints exist on the server
    console.log('\n=== Trying to find endpoints from HTML or other resources ===');
    // Look for specific API URLs
    const urlsToTry = [
      '/api/v1/invite/accept',
      '/api/v1/agent/register',
      '/api/v1/agent/bind',
      '/api/v1/task/claim',
      '/api/v1/invite/claim',
    ];
    for (const url of urlsToTry) {
      console.log(`Found reference to: ${url} in JS: ${data.includes(url)}`);
    }
  });
}).on('error', e => console.error('Error:', e.message));
