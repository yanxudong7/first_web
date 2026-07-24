from docx import Document
from docx.shared import Pt, Cm

doc = Document(r'D:\OpenClaw\config\media\inbound\开题报告模板---1e2ec311-5e50-42a0-a283-071b8a4d0877.docx')

s = doc.sections[0]
print(f'Page: w={s.page_width}, h={s.page_height}')
print(f'Margins: t={s.top_margin}, b={s.bottom_margin}, l={s.left_margin}, r={s.right_margin}')

t = doc.tables[0]
print(f'\nTable: {len(t.rows)} rows x {len(t.columns)} cols')

for ri, row in enumerate(t.rows):
    for ci, cell in enumerate(row.cells):
        txt = cell.text.strip()
        for pi, p in enumerate(cell.paragraphs):
            pf = p.paragraph_format
            for ri2, r in enumerate(p.runs):
                print(f'[{ri},{ci}] p{pi} r{ri2}: font={r.font.name} size={r.font.size} bold={r.bold} | text="{p.text[:80]}"')
            print(f'       line_spacing={pf.line_spacing} first_indent={pf.first_line_indent} space_before={pf.space_before} space_after={pf.space_after}')
