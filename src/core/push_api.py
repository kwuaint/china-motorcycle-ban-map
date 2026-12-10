# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import boot
"""用 GitHub Git Data API 提交更新（基于远端最新 SHA，避免 non-fast-forward）。

GH_FILES: 逗号分隔的仓库内相对路径；GH_MESSAGE: 提交信息。
"""
import json, os, sys, urllib.request

TOKEN = os.environ.get('GH_TOKEN', '')
API = 'https://api.github.com/repos/kwuaint/china-motorcycle-ban-map'
SITE = boot.SITE_DIR


def call(path, method='GET', data=None):
    url = API + path
    body = json.dumps(data).encode('utf-8') if data is not None else None
    req = urllib.request.Request(url, data=body, method=method, headers={
        'Authorization': 'token ' + TOKEN,
        'Accept': 'application/vnd.github+json',
        'User-Agent': 'ChinaMotorcycleBanMap/1.0',
        'Content-Type': 'application/json',
    })
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


base = call('/git/ref/heads/main')['object']['sha']
print('base', base)
commit = call('/git/commits/' + base)
tree_sha = commit['tree']['sha']
print('tree', tree_sha)

FILES = [x.strip() for x in os.environ.get('GH_FILES', 'README.md,index.html').split(',') if x.strip()]
DELETES = [x.strip() for x in os.environ.get('GH_DELETE', '').split(',') if x.strip()]
MESSAGE = os.environ.get('GH_MESSAGE', 'Update city boundary')
files = {rel: rel for rel in FILES}
tree = call('/git/trees/' + tree_sha)['tree']
entries = []
# 删除远端文件：tree entry 的 sha 设为 null
for rel in DELETES:
    entries.append({'path': rel, 'mode': '100644', 'type': 'blob', 'sha': None})
    print('delete', rel)
for rel, local in files.items():
    content = open(os.path.join(SITE, local), encoding='utf-8').read()
    blob = call('/git/blobs', 'POST', {'content': content, 'encoding': 'utf-8'})['sha']
    entry = next((t for t in tree if t['path'] == rel), None)
    e = {'path': rel, 'mode': '100644', 'type': 'blob', 'sha': blob}
    if entry:
        e['mode'] = entry['mode']
    entries.append(e)
    print('blob', rel, blob)

new_tree = call('/git/trees', 'POST', {'base_tree': tree_sha, 'tree': entries})['sha']
print('new tree', new_tree)
new_commit = call('/git/commits', 'POST', {
    'message': MESSAGE,
    'tree': new_tree,
    'parents': [base],
    'author': {'name': 'kwuaint', 'email': 'kwuaint@users.noreply.github.com'},
    'committer': {'name': 'kwuaint', 'email': 'kwuaint@users.noreply.github.com'},
})['sha']
print('new commit', new_commit)
call('/git/refs/heads/main', 'PATCH', {'sha': new_commit, 'force': False})
print('updated main')

# 本地同步到远端（不保留分叉的本地 commit）
os.system('git -C "%s" fetch origin main' % SITE)
os.system('git -C "%s" reset --hard origin/main' % SITE)
print('local reset done')
