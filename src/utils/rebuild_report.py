# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""从已生成的页面反推 quality_report.json（build_all --only 会覆盖整份报告）。"""
import json, os, re, sys
sys.path.insert(0, _boot.SRC)
import build_all as B

OUT = B.OUT_DIR
report = []
for c in B.load_cities():
    city = c['city']
    f = B.slug(city) + '.html'
    p = os.path.join(OUT, f)
    if not os.path.exists(p):
        continue
    s = open(p, encoding='utf-8').read()
    m = re.search(r'"meta":\{[^}]*"mode":"(\w+)"', s) or re.search(r'"mode":"(\w+)"', s)
    mode = m.group(1) if m else ''
    pts = re.search(r'"ring":\[(.*?)\],"meta"', s, re.S)
    points = pts.group(1).count('[') if pts and pts.group(1).strip() else 0
    st = re.search(r'const STATUS_TEXT = "([^"]*)"', s)
    status = st.group(1).replace(' · 供参考，非权威边界', '') if st else ''
    if city == '长沙':
        mode, status = 'road', '人工逐路核对版'
    report.append({'city': city, 'result': 'ok', 'file': f,
                   'detail': {'bytes': len(s.encode('utf-8')), 'status': status,
                              'points': points, 'mode': mode, 'matched': 0, 'total': 0, 'missing': []}})

json.dump(report, open(os.path.join(OUT, 'quality_report.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
from collections import Counter
print(len(report), Counter(r['detail']['mode'] for r in report))
