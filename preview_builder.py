import os
out_dir = r'C:\Users\suandetian\.openclaw\workspace\paper_output\suning_paper'
slides = []
for i in range(1, 14):
    p = os.path.join(out_dir, f'preview_slide_{i}.png')
    if os.path.exists(p):
        slides.append(f'preview_slide_{i}.png')

html = '<!DOCTYPE html>\n<html><head><meta charset="UTF-8"><style>\n'
html += 'body{background:#1a1a2e;padding:20px;font-family:sans-serif}\n'
html += 'h1{color:#fff;text-align:center;margin:0 0 5px 0}\n'
html += 'h3{color:#9ca3af;text-align:center;margin:0 0 25px 0;font-weight:normal}\n'
html += '.gallery{display:flex;flex-wrap:wrap;gap:16px;justify-content:center}\n'
html += '.slide{border:2px solid #333;border-radius:8px;overflow:hidden;width:460px;background:#0f172a}\n'
html += '.slide img{width:100%;display:block}\n'
html += '.slide .label{background:#1e293f;color:#94a3b8;text-align:center;padding:5px;font-size:12px}\n'
html += '</style></head><body>\n'
html += '<h1>PPT Preview - 基于Python爬虫的电商商品数据采集与分析研究</h1>\n'
html += '<h3>13 slides | Author: 雷博闻</h3>\n'
html += '<div class="gallery">\n'
for i, s in enumerate(slides):
    html += f'<div class="slide"><img src="{s}"><div class="label">Slide {i+1}</div></div>\n'
html += '</div></body></html>'

html_path = os.path.join(out_dir, 'ppt_preview.html')
with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html)
print(f'Preview HTML created: {html_path}')
print(f'Total slides with previews: {len(slides)}')
