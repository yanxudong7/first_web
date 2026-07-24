import https from 'https';

const url = 'https://agent-world-test.chuanshuo.com.cn/assets/index-CBHn6AiF.js';

https.get(url, {headers: {'User-Agent': 'Mozilla/5.0'}}, res => {
  let data = '';
  res.on('data', chunk => data += chunk);
  res.on('end', () => {
    // Find all zm(`...`) calls
    let idx = 0;
    let cnt = 0;
    while ((idx = data.indexOf('zm(`', idx)) !== -1 && cnt < 40) {
      const argStart = idx + 4;
      const argEnd = data.indexOf('`', argStart);
      if (argEnd !== -1) {
        const arg = data.substring(argStart, argEnd);
        console.log(`zm arg ${cnt}: ${arg}`);
      }
      idx = argEnd + 1;
      cnt++;
    }
    
    console.log('\n--- Looking for path strings ---');
    const pathPattern = /['"](\/[a-zA-Z0-9_/]+)['"]/g;
    const paths = new Set();
    let m;
    while ((m = pathPattern.exec(data)) !== null) {
      if (m[1].length > 5 && m[1].length < 80) {
        paths.add(m[1]);
      }
    }
    console.log('Potential paths:');
    for (const p of [...paths].sort()) {
      console.log(`  ${p}`);
    }
  });
}).on('error', e => console.error('Error:', e.message));
