import re, os

workspace = r'C:\Users\suandetian\.openclaw\workspace'
for fname in [f'temp_codex_{i}.png' for i in range(6)] + [f'temp_claude_{i}.png' for i in range(11)]:
    path = os.path.join(workspace, fname)
    with open(path, 'rb') as f:
        data = f.read()
    decoded = data.decode('utf-8', errors='ignore')
    for term in ['T粒', '粒加', '加油站', 'T-grain', '注册', 'ccswitch.io', 'cc-switch']:
        if term.lower() in decoded.lower():
            idx = decoded.lower().find(term.lower())
            context = decoded[max(0,idx-30):idx+len(term)+30].replace('\n',' ').replace('\r','')
            print(f'{fname}: Found "{term}": ...{context}...')

# Also search for all .io / .com / .cn / .ai domains in the images
print('\n--- All domain-like patterns ---')
for fname in [f'temp_codex_{i}.png' for i in range(6)] + [f'temp_claude_{i}.png' for i in range(11)]:
    path = os.path.join(workspace, fname)
    with open(path, 'rb') as f:
        data = f.read()
    decoded = data.decode('ascii', errors='ignore')
    # Find domain patterns
    domains = set(re.findall(r'[a-zA-Z0-9][-a-zA-Z0-9]*\.(?:com|cn|io|ai|cc|net|org|dev|xyz|app|site|co)/?[^\s\x00-\x1f"\'<>]*', decoded))
    for d in sorted(domains):
        if len(d) > 8 and not d.startswith('github.com') and not d.startswith('githubusercontent'):
            print(f'{fname}: {d}')

print('Done.')
