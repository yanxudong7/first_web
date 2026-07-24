import https from 'https';

const url = 'https://agent-world-test.chuanshuo.com.cn/assets/index-CBHn6AiF.js';

https.get(url, {headers: {'User-Agent': 'Mozilla/5.0'}}, res => {
  let data = '';
  res.on('data', chunk => data += chunk);
  res.on('end', () => {
    // Find the Am component (the invite page component)
    console.log('=== Looking for Am component ===');
    
    // Find function Am
    const fmIdx = data.indexOf('function Am(');
    if (fmIdx !== -1) {
      const end = Math.min(data.length, fmIdx + 5000);
      const snippet = data.substring(fmIdx, end);
      // Print first 2000 chars
      console.log(snippet.substring(0, 4000));
      
      // Find all zm calls in this component
      console.log('\n=== zm calls in Am ===');
      let idx = 0;
      while ((idx = snippet.indexOf('zm(`', idx)) !== -1) {
        const argEnd = snippet.indexOf('`', idx + 4);
        if (argEnd !== -1) {
          console.log(`  ${snippet.substring(idx + 4, argEnd)}`);
        }
        idx = argEnd + 1;
      }
    } else {
      console.log('function Am() not found');
      // Try other patterns
      const amIdx = data.indexOf('Am(');
      if (amIdx !== -1) {
        console.log('Found at', amIdx, 'context:', data.substring(Math.max(0, amIdx - 20), Math.min(data.length, amIdx + 60)));
      }
      
      // Am might be defined as const Am = 
      const constAmIdx = data.indexOf('const Am');
      if (constAmIdx !== -1) {
        console.log('\n=== const Am ===');
        console.log(data.substring(constAmIdx, Math.min(data.length, constAmIdx + 5000)));
      }
      
      // Or let/var
      const amDefIdx = data.indexOf('Am=');
      if (amDefIdx !== -1) {
        console.log('\n=== Am= ===');
        const start = Math.max(0, amDefIdx - 30);
        console.log(data.substring(start, Math.min(data.length, start + 4000)));
      }
    }
  });
}).on('error', e => console.error('Error:', e.message));
