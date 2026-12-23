# -*- coding: utf-8 -*-
"""把 AI协作过程记录.md 转成可提交的 docx"""
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
src = ROOT / 'AI协作过程记录.md'
out = ROOT / 'AI协作过程记录.docx'
lines = src.read_text(encoding='utf-8').splitlines()

doc = Document()
normal = doc.styles['Normal']
normal.font.name = '宋体'; normal.font.size = Pt(10.5)
normal._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
normal.paragraph_format.line_spacing = 1.5
for sec in doc.sections:
    sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(2.2)
    sec.left_margin = Cm(2.6); sec.right_margin = Cm(2.6)

def cn(run, font='宋体'):
    run.font.name = font
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font)

def add_inline(p, text, size=10.5, color=None):
    """解析 **加粗** 与 `行内代码`，避免 Markdown 符号残留到 Word"""
    for part in re.split(r'(\*\*[^*]+\*\*|`[^`]+`)', text):
        if not part:
            continue
        bold = part.startswith('**') and part.endswith('**')
        code = part.startswith('`') and part.endswith('`')
        if bold or code:
            part = part[2:-2] if bold else part[1:-1]
        r = p.add_run(part)
        r.bold = bold
        r.font.size = Pt(9 if code else size)
        if code:
            r.font.name = 'Consolas'
        if color is not None:
            r.font.color.rgb = RGBColor(color, color, color)
        cn(r, 'Consolas' if code else '宋体')


def add_table(rows):
    cells = [[c.strip() for c in r.strip().strip('|').split('|')] for r in rows]
    if len(cells) < 2: return
    t = doc.add_table(rows=1, cols=len(cells[0])); t.style = 'Light Grid Accent 1'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, v in enumerate(cells[0]):
        r = t.rows[0].cells[i].paragraphs[0].add_run(v); r.bold = True; r.font.size = Pt(9); cn(r, '黑体')
    for row in cells[2:]:
        cs = t.add_row().cells
        for i, v in enumerate(row[:len(cs)]):
            r = cs[i].paragraphs[0].add_run(v); r.font.size = Pt(9); cn(r)

i = 0
in_code = False
while i < len(lines):
    line = lines[i].rstrip()
    if line.startswith('```'):
        in_code = not in_code; i += 1; continue
    if in_code:
        p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.6)
        r = p.add_run(line); r.font.name = 'Consolas'; r.font.size = Pt(9)
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        i += 1; continue
    if not line.strip() or line.strip() == '---':
        i += 1; continue
    if line.startswith('|'):
        block = []
        while i < len(lines) and lines[i].strip().startswith('|'):
            block.append(lines[i]); i += 1
        add_table(block); continue
    if line.startswith('### '):
        p = doc.add_heading(line[4:], 3)
    elif line.startswith('## '):
        p = doc.add_heading(line[3:], 2)
    elif line.startswith('# '):
        p = doc.add_heading(line[2:], 1)
    elif line.startswith('> '):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.8)
        add_inline(p, line[2:], size=9.5, color=0x44)
    elif line.startswith('- '):
        p = doc.add_paragraph(style='List Bullet')
        add_inline(p, line[2:])
    else:
        p = doc.add_paragraph()
        add_inline(p, line)
    if line.startswith('#'):
        for r in p.runs: cn(r, '黑体')
    i += 1

doc.save(out)
print('saved', out, out.stat().st_size, 'bytes')
