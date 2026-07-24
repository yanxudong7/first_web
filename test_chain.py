import urllib.request, urllib.error, json

data = json.dumps({'model':'deepseek-v4-pro','input':'say hello in one word','max_output_tokens':50}).encode()
req = urllib.request.Request('http://127.0.0.1:15721/v1/responses', data=data)
req.add_header('Content-Type', 'application/json')

try:
    resp = urllib.request.urlopen(req, timeout=30)
    r = json.loads(resp.read())
    print("SUCCESS!")
    print(f"Model: {r.get('model')}")
    for o in r.get('output', []):
        for c in o.get('content', []):
            txt = c.get('text', '')[:200]
            print(f"[{c['type']}]: {txt}")
    print(f"Usage: {r.get('usage')}")
except urllib.error.HTTPError as e:
    body = e.read().decode()
    print(f"HTTP {e.code}: {body[:500]}")
except Exception as e:
    print(f"Error: {e}")
