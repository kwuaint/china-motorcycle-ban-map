# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""逐城导入资料库，记录 node_block_id / url；最后生成指向节点的汇总页。"""
import os, sys, json, subprocess, io
sys.path.insert(0, _boot.SRC)
from build_all import PINYIN

SKILL = r"D:/Program Files/WorkBuddy/resources/app.asar.unpacked/resources/plugins/workbuddy-builtin/skills/library"
SPACE = "u4HMyJl80XTbk4XkBEuOiP"
HERE = _boot.ROOT
SITE = os.path.join(HERE, 'site')
RESULT = os.path.join(HERE, 'library_nodes.json')

slug2city = {v: k for k, v in PINYIN.items()}

def do_import(path, name):
    cmd = [sys.executable, os.path.join(SKILL, 'page', 'import_html.py'), path,
           '--file-name', name, '--space-id', SPACE]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = (p.stdout or '') + (p.stderr or '')
    for line in out.splitlines():
        if line.startswith('KS_IMPORT_OK '):
            return json.loads(line[len('KS_IMPORT_OK '):].strip()), None
    return None, out.strip()[:300]

def main():
    res = json.load(open(RESULT, encoding='utf-8')) if os.path.exists(RESULT) else {}
    files = sorted(f for f in os.listdir(SITE) if f.endswith('.html'))
    for f in files:
        if f == 'index.html':
            continue
        slug = f[:-5]
        if slug in res and res[slug].get('node_block_id'):
            print('skip', f, flush=True); continue
        city = slug2city.get(slug)
        name = (city + '禁摩区域.html') if city else f
        data, err = do_import(os.path.join(SITE, f), name)
        if data:
            res[slug] = {'city': city, 'file': f, 'node_block_id': data['node_block_id'],
                         'url': data.get('url', ''), 'name': name}
            print('OK  ', f, data['node_block_id'], flush=True)
        else:
            res[slug] = {'city': city, 'file': f, 'error': err}
            print('FAIL', f, err, flush=True)
        json.dump(res, open(RESULT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('done', len(res), flush=True)

if __name__ == '__main__':
    main()
