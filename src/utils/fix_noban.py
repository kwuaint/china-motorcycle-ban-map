# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""仅重建“已解禁 / 无禁摩”城市页面：不画任何范围，改为政策说明页。"""
import json, os, sys
sys.path.insert(0, _boot.SRC)
import build_all as B

cities = B.load_cities()
noban = [c for c in cities if not c.get('has_ban') or c.get('boundary_type') == 'none']
print('noban cities:', len(noban), [c['city'] for c in noban])

report_path = os.path.join(B.OUT_DIR, 'quality_report.json')
report = json.load(open(report_path, encoding='utf-8'))
idx = {r['city']: r for r in report}

for c in noban:
    r = B.build_city(c, force=True)
    idx[c['city']] = {'city': c['city'], 'result': r[0], 'file': r[1], 'detail': r[2]}
    print('%-6s %s' % (c['city'], r[1]), r[2].get('mode'), r[2].get('points'))

json.dump(list(idx.values()), open(report_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('report updated:', len(idx))
