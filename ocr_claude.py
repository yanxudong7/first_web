import urllib.request
import urllib.parse
import base64
import json
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

workspace = r'C:\Users\suandetian\.openclaw\workspace'

# Claude images that had encoding errors: 0-5, 7-9
for i in [0, 1, 2, 3, 4, 5, 7, 8, 9]:
    fname = f'temp_claude_{i}.png'
    path = os.path.join(workspace, fname)
    if not os.path.exists(path):
        print(f'--- {fname} --- NOT FOUND ---')
        continue
    
    print(f'--- {fname} (size={os.path.getsize(path)}) ---', flush=True)
    
    with open(path, 'rb') as f:
        img_b64 = base64.b64encode(f.read()).decode('ascii')
    
    # Try with English+Chinese language
    data = urllib.parse.urlencode({
        'apikey': 'helloworld',
        'base64Image': f'data:image/png;base64,{img_b64}',
        'language': 'chs',
        'isTable': 'true',
        'OCREngine': '2',
    }).encode('ascii')
    
    req = urllib.request.Request('https://api.ocr.space/parse/image', data=data)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read()
            # Handle as bytes, try to get raw text
            result = json.loads(raw.decode('utf-8'))
            if result.get('ParsedResults'):
                for pr in result['ParsedResults']:
                    text = pr.get('ParsedText', '').strip()
                    if text:
                        print(text)
                    else:
                        print('  (no text detected)')
            elif result.get('IsErroredOnProcessing'):
                print(f'  API Error: {result.get("ErrorMessage", "unknown")}')
            else:
                print(f'  Response: {json.dumps(result, ensure_ascii=False)[:500]}')
    except Exception as e:
        print(f'  Error: {e}')
    print(flush=True)
