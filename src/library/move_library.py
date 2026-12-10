# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""把城市页面移动到指定资料库文件夹：python move_library.py <target_folder_id>"""
import json, os, subprocess, sys, time

SKILL = r"D:/Program Files/WorkBuddy/resources/app.asar.unpacked/resources/plugins/workbuddy-builtin/skills/library"
HERE = _boot.ROOT
FOLDER = sys.argv[1]

nodes = json.load(open(os.path.join(HERE, 'library_nodes.json'), encoding='utf-8'))
ids = [{'name': v['file'], 'id': v['node_block_id']} for v in nodes.values()]


def move(node_id):
    cmd = [sys.executable, os.path.join(SKILL, 'space_api.py'), 'space.workspace.move-node',
           '--node-id', node_id, '--target-parent-id', FOLDER]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = (p.stdout or '') + (p.stderr or '')
    try:
        data = json.loads(out.strip().splitlines()[-1])
    except Exception:
        return 'ERR', out.strip()[:160]
    return (data.get('data') or {}).get('status', 'unknown'), data.get('error', '')


ok = fail = 0
for i, n in enumerate(ids, 1):
    st, err = move(n['id'])
    if st not in ('success', 'pending'):
        time.sleep(1.2)
        st, err = move(n['id'])
    if st in ('success', 'pending'):
        ok += 1
    else:
        fail += 1
        print('FAIL', n['name'], st, err, flush=True)
    if i % 15 == 0:
        print('...', i, flush=True)

print('moved', ok, 'failed', fail, 'total', len(ids))
