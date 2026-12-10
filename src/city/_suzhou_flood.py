# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""苏州：用通告合围道路（含现名对应）作墙，洪水填充围出中心城区。"""
import json, os, sys
sys.path.insert(0, _boot.SRC)
import floodgeo as F
from _suzhou_diag import ROADS

BASE = _boot.ROOT
WAYS = json.load(open(os.path.join(BASE, '_suzhou_all.json'), encoding='utf-8'))

EXTRA = ['苏虞张公路连接线', '苏虞张公路', '227省道', '春申湖西路', '春申湖中路',
         '春申湖东路', '太东路', '中环北线', '中环西线', '中环西线北延']

names = set(EXTRA)
for _, ns in ROADS:
    names.update(ns)

walls = [w for w in WAYS if w['name'] in names]
print('wall ways', len(walls), 'distinct names', len(set(w['name'] for w in walls)))

for seed in [(31.2989, 120.5853), (31.3100, 120.6200), (31.3000, 120.6500)]:
    res, err = F.flood_boundary('苏州', walls, cell_m=60.0, seed=list(seed))
    print('seed', seed, '->', err if err else res['meta'])
    if res:
        json.dump(res, open(os.path.join(BASE, '_suzhou_flood.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        break
