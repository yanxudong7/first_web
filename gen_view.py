import base64, os

workspace = os.path.expanduser('~/.openclaw/workspace')
images = []
for f in ['temp_codex_0.png', 'temp_codex_1.png', 'temp_codex_2.png', 'temp_codex_3.png', 'temp_codex_4.png', 'temp_codex_5.png']:
    path = os.path.join(workspace, f)
    if os.path.exists(path):
        with open(path, 'rb') as img:
            b64 = base64.b64encode(img.read()).decode()
            images.append((f, b64))

html = '<html><body style="background:#1a1a2e;color:#fff;font-family:sans-serif">'
html += '<h1>Codex配置 PDF</h1>'
for name, b64 in images:
    html += f'<h2>{name}</h2><img src="data:image/png;base64,{b64}" style="max-width:100%;border:1px solid #333;margin:10px 0"><hr>'
html += '</body></html>'

out = os.path.join(workspace, 'codex_view.html')
with open(out, 'w', encoding='utf-8') as f:
    f.write(html)
print(f'Written: {out}')
