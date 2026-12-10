# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""把 GitHub 版总览页的站内相对链接替换为资料库页面绝对链接，生成上架资料库用的版本。"""
import json, os, re

HERE = _boot.ROOT
OUT = os.path.join(HERE, 'out')

idx_html = open(os.path.join(OUT, 'index.html'), encoding='utf-8').read()
nodes = json.load(open(os.path.join(HERE, 'library_nodes.json'), encoding='utf-8'))
url_by_file = {v['file']: v['url'] for v in nodes.values()}

missing = []


def repl(m):
    f = m.group(1)
    u = url_by_file.get(f)
    if not u:
        missing.append(f)
        return m.group(0)
    return 'href="%s"' % u


out = re.sub(r'href="cities/([a-z_]+\.html)"', repl, idx_html)
left = re.findall(r'href="(?:cities/)?([a-z_]+\.html)"', out)
print('replaced', len(url_by_file), 'missing', missing, 'left', left)
open(os.path.join(OUT, 'index_library.html'), 'w', encoding='utf-8').write(out)
print('written index_library.html', len(out.encode('utf-8')), 'bytes')
