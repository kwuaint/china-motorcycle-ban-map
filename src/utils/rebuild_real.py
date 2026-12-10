# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""把 real_results.json 里判定合格的城市，用真实边界重建页面。
不合格的城市保留原示意版不动。
"""
import json, os, sys

import build_all as B

BASE = _boot.ROOT
RES = os.path.join(BASE, 'real_results.json')


def main():
    only = sys.argv[1:] or None
    results = json.load(open(RES, encoding='utf-8'))
    cities = {c['city']: c for c in B.load_cities()}
    done, skipped = [], []
    for city, rec in results.items():
        if only and city not in only:
            continue
        if not rec.get('ok'):
            skipped.append(city)
            continue
        c = cities.get(city)
        if not c:
            skipped.append(city)
            continue
        meta = dict(rec.get('meta') or {})
        meta.setdefault('mode', 'road')
        ring_data = {'segments': rec.get('segments') or [], 'ring': rec['ring'], 'meta': meta}
        area = meta.get('area_km2', 0)
        method = meta.get('method')
        status = ('按通告道路在 OpenStreetMap 路网上逐段提取 · %.0f km²' % area
                  if method == 'flood' else
                  '按通告道路逐条求交、沿路走线 · %.0f km²' % area)
        out = os.path.join(B.OUT_DIR, B.slug(city) + '.html')
        detail = B.render_city(c, ring_data, status, out)
        done.append({'city': city, 'file': os.path.basename(out), 'area': area,
                     'method': method, 'detail': detail})
        print('%-4s %-6s %7.1f km²  %s' % (city, method, area, os.path.basename(out)), flush=True)
    print('rebuilt %d, skipped %d' % (len(done), len(skipped)))
    json.dump({'rebuilt': done, 'skipped': skipped},
              open(os.path.join(BASE, 'real_rebuild_report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
