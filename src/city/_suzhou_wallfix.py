# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""苏州：识别并剔除「内墙」（完全位于围合区内部的道路），再重新洪水填充。"""
import json, os, sys
import numpy as np
from matplotlib.path import Path
sys.path.insert(0, _boot.SRC)
import floodgeo as F
import realgeo as R
import ringgeo as G
from _suzhou_diag import ROADS

BASE = _boot.ROOT
WAYS = json.load(open(os.path.join(BASE, '_suzhou_all.json'), encoding='utf-8'))
SEED = [31.2989, 120.5853]

LAT0, LNG0, CELL = 31.15, 120.46, 60.0
MLAT = 110540.0
MLNG = 111320.0 * np.cos(np.radians(31.30))
H, W = int((31.46 - LAT0) * MLAT / CELL) + 3, int((120.86 - LNG0) * MLNG / CELL) + 3


def cell(pt):
    y = (pt[0] - LAT0) * MLAT / CELL
    x = (pt[1] - LNG0) * MLNG / CELL
    return int(round(y)), int(round(x))


def center(y, x):
    return [LAT0 + y * CELL / MLAT, LNG0 + x * CELL / MLNG]


def raster(ring):
    yy, xx = np.mgrid[0:H, 0:W]
    pts = np.column_stack([(LNG0 + xx.ravel() * CELL / MLNG),
                           (LAT0 + yy.ravel() * CELL / MLAT)])
    p = Path([(q[1], q[0]) for q in ring])
    return p.contains_points(pts).reshape(H, W).astype(np.uint8)


def erode(A, k=1):
    B = A.copy()
    for _ in range(k):
        B = (B & np.roll(B, 1, 0) & np.roll(B, -1, 0)
             & np.roll(B, 1, 1) & np.roll(B, -1, 1))
    return B


def main():
    res0 = json.load(open(os.path.join(BASE, '_suzhou_flood2.json'), encoding='utf-8'))
    inside = raster(res0['ring'])
    deep = erode(inside, 2)
    print('inside cells', int(inside.sum()), 'deep cells', int(deep.sum()))

    names = set()
    for _, ns in ROADS:
        names.update(ns)
    names.update(['苏虞张公路连接线', '苏虞张公路', '中环北线', '中环西线'])
    walls = [w for w in WAYS if w['name'] in names]

    inner, outer = [], []
    for w in walls:
        ps = w['pts']
        step = max(1, len(ps) // 12)
        sample = ps[::step][:14]
        if not sample:
            continue
        hit = 0
        for p in sample:
            # flood 环为 GCJ-02，OSM 道路为 WGS-84：先统一到 GCJ-02
            gl, gg = R.wgs2gcj(p[1], p[0])
            y, x = cell([gg, gl])
            if 0 <= y < H and 0 <= x < W and deep[y, x]:
                hit += 1
        (inner if hit / len(sample) > 0.8 else outer).append(w)
    print('outer ways', len(outer), 'inner ways removed', len(inner))
    from collections import Counter
    print('removed names', Counter(w['name'] for w in inner).most_common(20))

    res, err = F.flood_boundary('苏州', outer, cell_m=60.0, seed=SEED)
    if not res:
        print('FAILED', err)
        return
    ring = res['ring']
    ds = [R.dist(ring[i], ring[i + 1]) for i in range(len(ring) - 1)]
    print('area %.1f km2 pts %d segs %d maxjump %.0fm jumps>1km %d' % (
        res['meta']['area_km2'], len(ring), len(res['segments']), max(ds),
        sum(1 for d in ds if d > 1000)))
    print('bbox lat %.4f-%.4f lng %.4f-%.4f' % (
        min(p[0] for p in ring), max(p[0] for p in ring),
        min(p[1] for p in ring), max(p[1] for p in ring)))
    print('segments', [s['name'] for s in res['segments']])
    for nm, p in [('观前街', (31.311, 120.620)), ('金鸡湖', (31.318, 120.684)),
                  ('吴中', (31.260, 120.630)), ('相城', (31.371, 120.642)),
                  ('浒墅关', (31.400, 120.510)), ('木渎', (31.233, 120.517)),
                  ('唯亭', (31.383, 120.790)), ('甪直', (31.273, 120.892))]:
        lg, lt = R.wgs2gcj(p[1], p[0])
        print('  %-6s in=%s' % (nm, R.point_in_ring(ring, [lt, lg])))
    json.dump(res, open(os.path.join(BASE, '_suzhou_clean.json'), 'w', encoding='utf-8'),
              ensure_ascii=False)


if __name__ == '__main__':
    main()
