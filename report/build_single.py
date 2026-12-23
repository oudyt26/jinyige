# -*- coding: utf-8 -*-
"""把 index.html + style.css + data.js + mini_data.js + app.js 内联为离线单文件版"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
html = (ROOT / 'index.html').read_text(encoding='utf-8')

pairs = [
    ('<link rel="stylesheet" href="style.css">', 'style.css', 'style'),
    ('<script src="data.js"></script>', 'data.js', 'script'),
    ('<script src="mini_data.js"></script>', 'mini_data.js', 'script'),
    ('<script src="app.js"></script>', 'app.js', 'script'),
]
for tag, fname, wrap in pairs:
    content = (ROOT / fname).read_text(encoding='utf-8').strip()
    block = '<%s>\n%s\n</%s>' % (wrap, content, wrap)
    assert tag in html, 'missing tag: ' + tag
    html = html.replace(tag, block, 1)

out = ROOT / '今日一格-单文件版.html'
out.write_text(html, encoding='utf-8')
print('saved', out, out.stat().st_size, 'bytes')
