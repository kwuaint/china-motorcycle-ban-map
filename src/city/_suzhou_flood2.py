# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""苏州：精简墙（仅通告道路的 OSM 现名对应）后洪水填充。"""
import json, os, sys
sys.path.insert(0, _boot.SRC)
import floodgeo as F
from _suzhou_diag import ROADS

BASE = _boot.ROOT
WAYS = json.load(open(os.path.join(BASE, '_suzhou_all.json'), encoding='utf-8'))

# 仅通告道路的现名对应；剔除 2010 年后新建的中环/春申湖路等内部路
CORE = set()
for _, ns in ROADS:
    CORE.update(ns)
CORE.update(['苏虞张公路连接线', '苏虞张公路'])
DROP = {'中环北线', '中环西线', '中环西线北延', '中环东线', '中环南线',
        '春申湖西路', '春申湖中路', '春申湖东路', '春申路', '太东路',
        '阳澄湖西路', '阳澄湖东路', '阳澄湖中路'}
names = CORE - DROP

VARIANTS = {
    'core': names,
    'core+阳澄支': names | {'阳澄湖西路', '阳澄湖东路', '阳澄湖中路'},
    'core+中环': names | {'中环北线', '中环西线'},
}


def describe(res):
    ring = res['ring']
    return 'area %.1f km2 pts %d segs %d bbox(%.4f,%.4f)-(%.4f,%.4f)' % (
        res['meta']['area_km2'], len(ring), len(res['segments']),
        min(p[0] for p in ring), min(p[1] for p in ring),
        max(p[0] for p in ring), max(p[1] for p in ring))


def main():
    best = None
    for tag, ns in VARIANTS.items():
        walls = [w for w in WAYS if w['name'] in ns]
        print('%s wall ways %d' % (tag, len(walls)), flush=True)
        for seed in [(31.2989, 120.5853), (31.3100, 120.6200), (31.3000, 120.6500)]:
            res, err = F.flood_boundary('苏州', walls, cell_m=60.0, seed=list(seed))
            print('  seed %s -> %s' % (seed, describe(res) if res else err), flush=True)
            if res and (best is None or res['meta']['area_km2'] > best[0]):
                best = (res['meta']['area_km2'], tag, res)
    if best:
        print('BEST', best[1], describe(best[2]))
        json.dump(best[2], open(os.path.join(BASE, '_suzhou_flood2.json'), 'w', encoding='utf-8'),
                  ensure_ascii=False)


if __name__ == '__main__':
    main()
