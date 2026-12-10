# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""按行政区面（或多个区并集）生成真实边界。

做法：
1) 用行政区环做“掩膜”，栅格化出属于这些区的格子；
2) 掩膜内若还有道路作为墙（如广州北面的一串道路线），一并挡开；
3) 从种子点做洪水填充，得到实际归属区域；
4) 追踪轮廓，再把每个轮廓点吸附到「最近的行政区界或道路」上，成环。

输出的每一米都落在真实行政界/道路几何上，不做形状拟合。
"""
import math

import admingeo as A
import floodgeo as F
from realgeo import dist, rdp, wgs2gcj


def _fill_polygon(g, poly):
    """扫描线填充多边形，返回 bytearray（1=在多边形内）"""
    W, H = g['W'], g['H']
    out = bytearray(W * H)
    n = len(poly)
    # 预先把多边形点转成格坐标
    gp = [F._to_cell(g, p) for p in poly]
    for y in range(H):
        xs = []
        for i in range(n):
            y1, x1 = gp[i]
            y2, x2 = gp[(i + 1) % n]
            if y1 == y2:
                continue
            if min(y1, y2) <= y < max(y1, y2):
                x = x1 + (x2 - x1) * (y - y1) / (y2 - y1)
                xs.append(x)
        if len(xs) < 2:
            continue
        xs.sort()
        row = y * W
        for k in range(0, len(xs) - 1, 2):
            a = int(math.ceil(xs[k]))
            b = int(math.floor(xs[k + 1]))
            for x in range(max(0, a), min(W - 1, b) + 1):
                out[row + x] = 1
    return out


def _bbox_of(polys, ways=None):
    ys, xs = [], []
    for r in polys:
        for p in r:
            ys.append(p[0])
            xs.append(p[1])
    for w in (ways or []):
        for p in w['pts']:
            ys.append(p[0])
            xs.append(p[1])
    return min(ys), min(xs), max(ys), max(xs)


def build_area(city, polys, road_ways=None, seed=None, cell_m=60.0,
               admin_name='行政区界', wall_r=1, clip_poly=None):
    """polys: 多个环（WGS-84）；road_ways: 作为墙的道路（可空）；clip_poly: 额外裁剪多边形"""
    polys = [r for r in polys if len(r) >= 4]
    if not polys:
        return None, '没有可用行政区边界'
    road_ways = road_ways or []

    # 假 way 只为让 _grid 覆盖到多边形范围
    fake = [{'pts': r, 'nodes': [(round(p[0], 7), round(p[1], 7)) for p in r],
             'name': admin_name} for r in polys]
    g = F._grid(fake + road_ways, cell_m=cell_m, pad_m=1500.0)
    if g['W'] * g['H'] > 9_000_000:
        return None, '范围过大（%dx%d）' % (g['W'], g['H'])

    # 掩膜：格子中心落在任一区内
    W, H = g['W'], g['H']
    mask = bytearray(W * H)
    boxes = []
    for r in polys:
        ys = [p[0] for p in r]
        xs = [p[1] for p in r]
        boxes.append((min(ys), min(xs), max(ys), max(xs), r))
    for y in range(H):
        lat = g['lat0'] + (y * g['cell'] - g['pad']) / g['mlat']
        row = y * W
        for bi, (y0, x0, y1, x1, r) in enumerate(boxes):
            if lat < y0 or lat > y1:
                continue
            xs_row = []
            for x in range(W):
                lng = g['lng0'] + (x * g['cell'] - g['pad']) / g['mlng']
                if x0 <= lng <= x1:
                    xs_row.append(x)
            for x in xs_row:
                lng = g['lng0'] + (x * g['cell'] - g['pad']) / g['mlng']
                if mask[row + x]:
                    continue
                if A.point_in_ring([lat, lng], r):
                    mask[row + x] = 1
    if not any(mask):
        return None, '掩膜为空'

    # 裁剪多边形（如“道路链以南”）：扫描线填充后取交集
    if clip_poly and len(clip_poly) >= 3:
        fill = _fill_polygon(g, clip_poly)
        for i in range(W * H):
            if mask[i] and not fill[i]:
                mask[i] = 0
        if not any(mask):
            return None, '裁剪后区域为空'

    # 路墙（只挡路，不挡行政界）
    if road_ways:
        wall, _ = F._draw_walls(g, road_ways, r=wall_r)
    else:
        wall = bytearray(W * H)
    # 吸附索引：行政界 + 道路，都要能吸
    _, cellseg = F._draw_walls(g, fake + road_ways, r=1)

    # 种子
    if seed is None:
        # 掩膜所有格子的质心，再找最近的掩膜格
        sy = sx = n = 0
        for y in range(H):
            row = y * W
            for x in range(W):
                if mask[row + x]:
                    sy += y
                    sx += x
                    n += 1
        if not n:
            return None, '掩膜为空'
        seed = F._cell_center(g, sy // n, sx // n)
    cy, cx = F._to_cell(g, seed)
    if not (0 <= cy < H and 0 <= cx < W) or not mask[cy * W + cx]:
        # 找最近的掩膜格
        found = None
        for rr in range(1, max(W, H)):
            for dy in range(-rr, rr + 1):
                for dx in range(-rr, rr + 1):
                    yy, xx = cy + dy, cx + dx
                    if 0 <= yy < H and 0 <= xx < W and mask[yy * W + xx]:
                        found = (yy, xx)
                        break
                if found:
                    break
            if found:
                break
        if not found:
            return None, '种子点不在掩膜内'
        cy, cx = found

    # 掩膜内、避墙洪水填充
    inside = bytearray(W * H)
    from collections import deque
    q = deque([(cy, cx)])
    inside[cy * W + cx] = 1
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if yy < 0 or yy >= H or xx < 0 or xx >= W:
                continue
            i = yy * W + xx
            if inside[i] or not mask[i] or wall[i]:
                continue
            inside[i] = 1
            q.append((yy, xx))
    cnt = sum(inside)
    if cnt < 400:
        return None, '填充区域过小'

    contour = F.trace_contour(inside, g)
    if len(contour) < 30:
        return None, '轮廓点过少（%d）' % len(contour)
    snapways = fake + road_ways
    snapped = F.snap_contour(contour, cellseg, snapways, g, radius=3)
    if len(snapped) < 30:
        return None, '轮廓吸附失败（%d）' % len(snapped)

    ring = []
    names = []
    for p, nm in snapped:
        if ring and dist(ring[-1], p) < 2.0:
            continue
        ring.append(p)
        names.append(nm)
    if len(ring) < 12:
        return None, '边界点过少'
    if dist(ring[0], ring[-1]) > 1.0:
        ring.append(list(ring[0]))
        names.append(names[0])

    def conv(p):
        lng, lat = wgs2gcj(p[1], p[0])
        return [round(lat, 6), round(lng, 6)]

    ring_g = [conv(p) for p in rdp(ring, 0.000014)]

    # 分段（按来源名）
    segments = []
    cur = None
    for i, p in enumerate(ring):
        nm = names[i]
        if cur and cur['name'] == nm:
            cur['path'].append(p)
        else:
            cur = {'name': nm, 'mode': 'ADMIN', 'path': [p]}
            segments.append(cur)
    out_segs = []
    for s in segments:
        if len(s['path']) < 2:
            continue
        pth = rdp(s['path'], 0.000014) if len(s['path']) > 2 else s['path']
        out_segs.append({'name': s['name'], 'mode': s['mode'],
                         'path': [conv(p) for p in pth]})

    area = abs(F._area(ring_g))
    used = {}
    for nm in names:
        used[nm] = used.get(nm, 0) + 1
    meta = {
        'mode': 'admin',
        'source': 'OpenStreetMap (ODbL)',
        'method': 'mask-flood',
        'area_km2': round(area, 1),
        'points': len(ring_g),
        'segments': len(out_segs),
        'admin_units': len(polys),
        'wall_roads': len({w['name'] for w in road_ways}) if road_ways else 0,
        'cell_m': cell_m,
    }
    return {'ring': ring_g, 'segments': out_segs, 'meta': meta}, None


def district_polys(names, city_bbox):
    """批量取区界环"""
    polys, errs = A.multipoly_rings(names, city_bbox)
    return [polys[n] for n in names if n in polys], polys, errs


def admin_ways(names, city_bbox):
    """把区界 way 转成 snapping/墙体用的 ways"""
    rels = A.fetch_relations(names, city_bbox)
    out = []
    for r in rels:
        for w in A.relation_ways(r['id']):
            rings = w['pts']
            if len(rings) < 2:
                continue
            out.append({'pts': rings, 'name': '行政区界',
                        'nodes': [(round(p[0], 7), round(p[1], 7)) for p in rings]})
    return out
