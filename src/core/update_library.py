# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""按 node_block_id 覆盖更新资料库中已导入的页面（不新建节点）。"""
import os, sys, json, subprocess

SKILL = r"D:/Program Files/WorkBuddy/versions/5.12.3/resources/app.asar.unpacked/resources/plugins/workbuddy-builtin/skills/library"
SPACE = "u4HMyJl80XTbk4XkBEuOiP"
HERE = _boot.ROOT
SITE = os.path.join(HERE, 'site')
RESULT = os.path.join(HERE, 'library_nodes.json')


def do_import(path, name, node_block_id):
    cmd = [sys.executable, os.path.join(SKILL, 'page', 'import_html.py'), path,
           '--file-name', name, '--space-id', SPACE, '--node-block-id', node_block_id]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = (p.stdout or '') + (p.stderr or '')
    for line in out.splitlines():
        if line.startswith('KS_IMPORT_OK '):
            return json.loads(line[len('KS_IMPORT_OK '):].strip()), None
    return None, out.strip()[:400]


def main():
    res = json.load(open(RESULT, encoding='utf-8'))
    targets = sys.argv[1:]
    ok = 0
    for slug in targets:
        node = res.get(slug)
        if not node or not node.get('node_block_id'):
            print('SKIP(no node)', slug)
            continue
        path = os.path.join(SITE, 'cities', node['file'])
        if not os.path.exists(path):
            path = os.path.join(SITE, node['file'])
        data, err = do_import(path, node['name'], node['node_block_id'])
        if data and data.get('node_block_id') == node['node_block_id']:
            ok += 1
            node['url'] = data.get('url', node.get('url', ''))
            print('OK  ', node['file'], data['node_block_id'], flush=True)
        else:
            print('FAIL', slug, err or data, flush=True)
    json.dump(res, open(RESULT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('updated', ok, '/', len(targets))


if __name__ == '__main__':
    main()
