import https from 'https';

const url = 'https://agent-world-test.chuanshuo.com.cn/assets/index-CBHn6AiF.js';

https.get(url, {headers: {'User-Agent': 'Mozilla/5.0'}}, res => {
  let data = '';
  res.on('data', chunk => data += chunk);
  res.on('end', () => {
    // Find zm(`...`) calls - both template literals and regular strings
    const patterns = [
      /zm\(`([^`]+)`/g,
      /zm\('([^']+)'/g,
      /zm\("([^"]+)"/g,
    ];
    
    console.log('=== All zm() function call arguments ===');
    for (const pattern of patterns) {
      let m;
      while ((m = pattern.exec(data)) !== null) {
        console.log(m[1]);
      }
    }

    // Also find where the API call function is invoked with path
    console.log('\n=== zm with concatenation ===');
    let idx = 0;
    while ((idx = data.indexOf('zm(', idx)) !== -1) {
      const snippet = data.substring(idx, Math.min(idx + 120, data.length));
      if (snippet.includes('+')) {
        console.log(snippet);
      }
      idx += 1;
    }
  });
}).on('error', e => console.error('Error:', e.message));
