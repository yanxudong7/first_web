import urllib.request
import urllib.parse
import base64
import json
import os

workspace = r'C:\Users\suandetian\.openclaw\workspace'

files_to_ocr = [f'temp_codex_{i}.png' for i in range(6)]
files_to_ocr += [f'temp_claude_{i}.png' for i in range(11)]

for fname in files_to_ocr:
    path = os.path.join(workspace, fname)
    if not os.path.exists(path):
        print(f'--- {fname} --- NOT FOUND ---')
        continue
    
    with open(path, 'rb') as f:
        img_b64 = base64.b64encode(f.read()).decode('ascii')
    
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
            result = json.loads(resp.read())
            print(f'--- {fname} ---')
            if result.get('ParsedResults'):
                for pr in result['ParsedResults']:
                    text = pr.get('ParsedText', '').strip()
                    if text:
                        print(text)
                    else:
                        print('  (no text detected)')
            else:
                print(f'  API Error: {result.get("ErrorMessage", "unknown")}')
    except Exception as e:
        print(f'  HTTP/Network Error: {e}')
    print()
