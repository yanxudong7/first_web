import urllib.request, re, sys

req = urllib.request.Request(
    'https://agent-world-test.chuanshuo.com.cn/assets/index-CBHn6AiF.js',
    headers={'User-Agent': 'Mozilla/5.0'}
)
resp = urllib.request.urlopen(req, timeout=15)
data = resp.read().decode('utf-8')

# Find all zm( calls with template literal args
idx = 0
cnt = 0
while idx >= 0 and cnt < 40:
    idx = data.find('zm(', idx)
    if idx == -1:
        break
    arg_start = data.find('`', idx+3)
    if arg_start != -1 and arg_start - idx < 5:
        arg_end = data.find('`', arg_start+1)
        if arg_end != -1:
            arg = data[arg_start+1:arg_end]
            print(f'zm arg {cnt}: {repr(arg)}')
    idx += 1
    cnt += 1

print('\n--- Looking for specific endpoint paths ---')
# Find all string paths
paths = set()
for m in re.findall(r"['\"](/[a-zA-Z0-9_/]+)['\"]", data):
    if len(m) > 5 and len(m) < 80:
        paths.add(m)
for p in sorted(paths):
    print(f'  {p}')
