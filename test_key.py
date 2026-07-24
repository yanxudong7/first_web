import urllib.request, json

KEY = "sk-qrcKlJJn2jFAg7g9LjjywDkklF7WnTgZhz9ezF5ErGR0lRBd"

# Auth check
req = urllib.request.Request('https://api.wiselink.cc/v1/models')
req.add_header('Authorization', f'Bearer {KEY}')
resp = urllib.request.urlopen(req, timeout=10)
data = json.loads(resp.read())
print(f'Auth OK! Models: {len(data.get("data",[]))}')

# Chat completion
data2 = json.dumps({
    'model': 'deepseek-v4-pro',
    'messages': [{'role': 'user', 'content': 'Hi'}],
    'max_tokens': 10
}).encode()
req2 = urllib.request.Request('https://api.wiselink.cc/v1/chat/completions', data=data2)
req2.add_header('Content-Type', 'application/json')
req2.add_header('Authorization', f'Bearer {KEY}')
resp2 = urllib.request.urlopen(req2, timeout=15)
r = json.loads(resp2.read())
print(f'Chat OK! Content: {r["choices"][0]["message"]["content"][:100]}')
