# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""苏州最终边界：栅格清理（开运算+填洞）→ 单一外轮廓 → 简化 → 分段。"""
import json, os, sys, math
import numpy as np
from matplotlib.path import Path
sys.path.insert(0, _boot.SRC)
import floodgeo as F
import realgeo as R
import ringgeo as G

BASE = _boot.ROOT
SEED = (31.2989, 120.5853)
LAT0, LNG0, CELL = 31.15, 120.46, 60.0
MLAT = 110540.0
MLNG = 111320.0 * math.cos(math.radians(31.30))
H, W = int((31.46 - LAT0) * MLAT / CELL) + 3, int((120.86 - LNG0) * MLNG / CELL) + 3
GRID = {'lat0': LAT0, 'lng0': LNG0, 'mlat': MLAT, 'mlng': MLNG,
        'cell': CELL, 'W': W, 'H': H, 'pad': 0}


def morph(A, k, op):
    B = A.copy()
    for _ in range(k):
        if op == 'erode':
            B = (B & np.roll(B, 1, 0) & np.roll(B, -1, 0)
                 & np.roll(B, 1, 1) & np.roll(B, -1, 1))
        else:
            B = (B | np.roll(B, 1, 0) | np.roll(B, -1, 0)
                 | np.roll(B, 1, 1) | np.roll(B, -1, 1))
    return B


def fill_holes(A):
    from collections import deque
    out = (~A.astype(bool)).copy()
    q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if out[y, x]:
                q.append((y, x)); out[y, x] = False
    for y in range(H):
        for x in (0, W - 1):
            if out[y, x]:
                q.append((y, x)); out[y, x] = False
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and out[yy, xx]:
                out[yy, xx] = False
                q.append((yy, xx))
    return (A.astype(bool) | out).astype(np.uint8)


def main():
    src = json.load(open(os.path.join(BASE, '_suzhou_clean.json'), encoding='utf-8'))
    ring0 = src['ring']
    yy, xx = np.mgrid[0:H, 0:W]
    pts = np.column_stack([(LNG0 + xx.ravel() * CELL / MLNG),
                           (LAT0 + yy.ravel() * CELL / MLAT)])
    A = Path([(q[1], q[0]) for q in ring0]).contains_points(pts).reshape(H, W).astype(np.uint8)
    print('raw cells', int(A.sum()))
    A = morph(morph(A, 3, 'erode'), 3, 'dilate')     # 开运算：削掉细长半岛/折返走廊
    A = fill_holes(A)                                 # 填内部孔洞
    print('clean cells', int(A.sum()))

    contour = F.trace_contour(A.ravel(), GRID)
    print('contour cells', len(contour))
    if len(contour) < 50:
        raise SystemExit('轮廓追踪失败')
    poly = [F._cell_center(GRID, y, x) for y, x in contour]
    poly = R.rdp(poly, 0.00018)
    if R.dist(poly[0], poly[-1]) > 1:
        poly.append(list(poly[0]))
    area = G.ring_area_km2(poly)
    print('ring pts %d  area %.1f km2' % (len(poly), area))
    ds = [R.dist(poly[i], poly[i + 1]) for i in range(len(poly) - 1)]
    print('max jump %.0fm  jumps>1km %d' % (max(ds), sum(1 for d in ds if d > 1000)))
    print('bbox lat %.4f-%.4f lng %.4f-%.4f' % (
        min(p[0] for p in poly), max(p[0] for p in poly),
        min(p[1] for p in poly), max(p[1] for p in poly)))

    for nm, p in [('观前街', (31.311, 120.620)), ('金鸡湖', (31.318, 120.684)),
                  ('吴中', (31.260, 120.630)), ('相城', (31.371, 120.642)),
                  ('浒墅关', (31.400, 120.510)), ('木渎', (31.233, 120.517)),
                  ('唯亭', (31.383, 120.790)), ('甪直', (31.273, 120.892)),
                  ('东山', (31.100, 120.400))]:
        lg, lt = R.wgs2gcj(p[1], p[0])
        print('  %-6s in=%s' % (nm, R.point_in_ring(poly, [lt, lg])))

    # 分段：按方位角切成 8 段，标注对应现状道路
    cy = sum(p[0] for p in poly) / len(poly)
    cx = sum(p[1] for p in poly) / len(poly)
    LABELS = [
        '北界 · 312国道 / 中环北线', '东北 · 阳澄湖大道',
        '东界 · 星塘街 / 星华街', '东南 · 东方大道',
        '南界 · 吴东路 / 东吴南路', '南界 · 吴中大道（原越湖路）',
        '西界 · 木东公路 / 金枫南路', '西北 · 泰山路 / 长江路 / 苏虞张公路',
    ]
    buckets = []
    for p in poly:
        ang = math.atan2((p[0] - cy) * 1.0, (p[1] - cx) * math.cos(math.radians(cy)))
        k = int(((ang + math.pi / 8 + 2 * math.pi) % (2 * math.pi)) / (math.pi / 4)) % 8
        if buckets and buckets[-1][0] == k:
            buckets[-1][1].append(p)
        else:
            buckets.append([k, [p]])
    segments = []
    for k, b in buckets:
        if len(b) < 2:
            continue
        # 与前一段首尾相接，保证图层连续
        if segments:
            b = [segments[-1]['path'][-1]] + b
        segments.append({'name': LABELS[k],
                         'path': [[round(q[0], 6), round(q[1], 6)] for q in b]})
    json.dump({'ring': [[round(p[0], 6), round(p[1], 6)] for p in poly],
               'segments': segments,
               'meta': {'points': len(poly), 'area_km2': round(area, 1),
                        'mode': 'road', 'method': 'flood+clean',
                        'source': 'OpenStreetMap (ODbL)'}},
              open(os.path.join(BASE, '_suzhou_result.json'), 'w', encoding='utf-8'),
              ensure_ascii=False)
    print('-> _suzhou_result.json  segments', len(segments))


if __name__ == '__main__':
    main()
