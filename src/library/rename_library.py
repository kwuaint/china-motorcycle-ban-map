# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""把资料库节点标题改为与 GitHub 一致的英文文件名。"""
import json, os, subprocess, sys, time

SKILL = r"D:/Program Files/WorkBuddy/resources/app.asar.unpacked/resources/plugins/workbuddy-builtin/skills/library"
HERE = _boot.ROOT
RESULT = os.path.join(HERE, 'library_nodes.json')

nodes = json.load(open(RESULT, encoding='utf-8'))


def rename(node_id, title):
    cmd = [sys.executable, os.path.join(SKILL, 'space_api.py'), 'space.workspace.rename-node',
           '--node-id', node_id, '--title', title]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = (p.stdout or '') + (p.stderr or '')
    try:
        d = json.loads(out.strip().splitlines()[-1])
    except Exception:
        return False, out.strip()[:160]
    if d.get('error'):
        return False, d['error']
    return (d.get('data') or {}).get('title') == title, ''


ok = fail = 0
for key, n in nodes.items():
    title = n['file']
    good, err = rename(n['node_block_id'], title)
    if not good:
        time.sleep(1.2)
        good, err = rename(n['node_block_id'], title)
    if good:
        n['name'] = title
        ok += 1
    else:
        fail += 1
        print('FAIL', key, err, flush=True)

json.dump(nodes, open(RESULT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('renamed', ok, 'failed', fail)
