# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""洪水填充法求"被通告道路合围的区域"。

思路（比逐条求交点稳）：
1. 把通告涉及的所有道路 way 按 60m 栅格画成"墙"
2. 从市中心点做 4 邻域洪水填充，填不到地图边界 = 区域被合围
3. 逐段检查 way 的每个小段两侧（内/外），两侧不同的段就是真实边界段
4. 用 node id 把这些边界段首尾相接成环 —— 环上每一米都来自真实道路几何

不做任何图形拟合：环 = 贴在围合区边界上的真实路段。
"""
import math
from collections import deque

from realgeo import dist, wgs2gcj, rdp, plen, core_of, ways_match, pick_main_ways, stitch, merge_continuations


def _grid(ways, cell_m=60.0, pad_m=1200.0):
    ys = [p[0] for w in ways for p in w['pts']]
    xs = [p[1] for w in ways for p in w['pts']]
    lat0, lat1 = min(ys), max(ys)
    lng0, lng1 = min(xs), max(xs)
    latm = math.radians((lat0 + lat1) / 2)
    m_per_deg_lat = 110540.0
    m_per_deg_lng = 111320.0 * math.cos(latm)
    h_m = (lat1 - lat0) * m_per_deg_lat + 2 * pad_m
    w_m = (lng1 - lng0) * m_per_deg_lng + 2 * pad_m
    W = int(w_m / cell_m) + 2
    H = int(h_m / cell_m) + 2
    return {
        'lat0': lat0, 'lng0': lng0, 'latm': latm,
        'mlat': m_per_deg_lat, 'mlng': m_per_deg_lng,
        'cell': cell_m, 'W': W, 'H': H, 'pad': pad_m,
    }


def _to_cell(g, pt):
    """行号自南向北递增（南边 = 0 行）"""
    lat, lng = pt
    y = (lat - g['lat0']) * g['mlat'] / g['cell'] + g['pad'] / g['cell']
    x = (lng - g['lng0']) * g['mlng'] / g['cell'] + g['pad'] / g['cell']
    return int(round(y)), int(round(x))


def _draw_walls(g, ways, r=1, extra=None):
    W, H = g['W'], g['H']
    grid = bytearray(W * H)
    cellseg = {}
    lines = [(w['pts'], w['nodes'], i) for i, w in enumerate(ways)]
    if extra:
        for i, e in enumerate(extra):
            lines.append((e, ['x%d_a' % i, 'x%d_b' % i], -1))
    for pts, _nd, wi in lines:
        for si in range(len(pts) - 1):
            y0, x0 = _to_cell(g, pts[si])
            y1, x1 = _to_cell(g, pts[si + 1])
            n = max(abs(y1 - y0), abs(x1 - x0), 1)
            for k in range(n + 1):
                y = y0 + (y1 - y0) * k // n
                x = x0 + (x1 - x0) * k // n
                for dy in range(-r, r + 1):
                    yy = y + dy
                    if yy < 0 or yy >= H:
                        continue
                    row = yy * W
                    for dx in range(-r, r + 1):
                        xx = x + dx
                        if 0 <= xx < W:
                            grid[row + xx] = 1
                            if wi >= 0:
                                key = (yy, xx)
                                lst = cellseg.get(key)
                                if lst is None:
                                    cellseg[key] = [wi << 16 | si]
                                elif len(lst) < 6 and (wi << 16 | si) not in lst:
                                    lst.append(wi << 16 | si)
    return grid, cellseg


def close_gaps(ways, tol=300.0):
    """把相邻断头路端点用短直线封上（仅用于围合判定，不计入边界几何）"""
    deg = {}
    xy = {}
    for w in ways:
        nd, pts = w['nodes'], w['pts']
        for n, p in zip(nd, pts):
            xy[n] = p
        for n in (nd[0], nd[-1]):
            deg[n] = deg.get(n, 0) + 1
    dangling = [n for n, d in deg.items() if d == 1 and n in xy]
    used = set()
    extra = []
    for i, n in enumerate(dangling):
        if n in used:
            continue
        best = None
        for m in dangling:
            if m in used or m == n:
                continue
            d = dist(xy[n], xy[m])
            if d <= tol and (best is None or d < best[0]):
                best = (d, m)
        if best:
            used.add(n)
            used.add(best[1])
            extra.append([list(xy[n]), list(xy[best[1]])])
    return extra


def _components(grid, g, min_cells=200):
    """对整个自由空间做连通区分块，返回 [{'seed','area_km2','cx','cy','border'}]"""
    W, H = g['W'], g['H']
    seen = bytearray(W * H)
    comps = []
    for sy in range(H):
        base = sy * W
        for sx in range(W):
            if grid[base + sx] or seen[base + sx]:
                continue
            q = deque([(sy, sx)])
            seen[base + sx] = 1
            n = 0
            sy_sum = sx_sum = 0
            border = False
            while q:
                y, x = q.popleft()
                n += 1
                sy_sum += y
                sx_sum += x
                if y in (0, H - 1) or x in (0, W - 1):
                    border = True
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, xx = y + dy, x + dx
                    if yy < 0 or yy >= H or xx < 0 or xx >= W:
                        continue
                    i = yy * W + xx
                    if seen[i] or grid[i]:
                        continue
                    seen[i] = 1
                    q.append((yy, xx))
            if n >= min_cells:
                comps.append({'seed': (sy, sx), 'cells': n,
                              'area_km2': n * (g['cell'] ** 2) / 1e6,
                              'cy': sy_sum / n, 'cx': sx_sum / n, 'border': border})
    return comps


def _flood_from(g, grid, seed_cell):
    W, H = g['W'], g['H']
    inside = bytearray(W * H)
    q = deque([seed_cell])
    inside[seed_cell[0] * W + seed_cell[1]] = 1
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if yy < 0 or yy >= H or xx < 0 or xx >= W:
                continue
            i = yy * W + xx
            if inside[i] or grid[i]:
                continue
            inside[i] = 1
            q.append((yy, xx))
    return inside


def _flood(g, grid, seed_cell):
    """兼容旧接口：返回 (inside_mask, 'closed'|'leak')"""
    W, H = g['W'], g['H']
    if grid[seed_cell[0] * W + seed_cell[1]] == 1:
        return None, 'seed_on_wall'
    inside = _flood_from(g, grid, seed_cell)
    leak = any(inside[x] for x in range(W)) or any(inside[(H - 1) * W + x] for x in range(W)) \
        or any(inside[y * W] or inside[y * W + W - 1] for y in range(H))
    return inside, ('leak' if leak else 'closed')


def _side_inside(inside, g, y, x):
    if y < 0 or y >= g['H'] or x < 0 or x >= g['W']:
        return False
    return inside[y * g['W'] + x] == 1


def boundary_segments(g, ways, inside, r=1):
    """返回贴在区域边界上的小段 [(nodeA,nodeB,ptA,ptB,name)]，带方向"""
    out = []
    for w in ways:
        pts, nd = w['pts'], w['nodes']
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]
            cy, cx = _to_cell(g, mid)
            dy = b[0] - a[0]
            dx = b[1] - a[1]
            if abs(dy) < 1e-12 and abs(dx) < 1e-12:
                continue
            # 垂直方向（格坐标）
            py, px = (-dx, dy)
            n = math.hypot(py, px) or 1.0
            py, px = py / n, px / n
            off = r + 2
            s1 = _side_inside(inside, g, int(round(cy + py * off)), int(round(cx + px * off)))
            s2 = _side_inside(inside, g, int(round(cy - py * off)), int(round(cx - px * off)))
            if s1 != s2:
                out.append({'a': nd[i], 'b': nd[i + 1], 'pa': a, 'pb': b,
                            'name': w['name'], 'inward': '+p' if s1 else '-p'})
    return out


def _cell_center(g, y, x):
    lat = g['lat0'] + (y * g['cell'] - g['pad']) / g['mlat']
    lng = g['lng0'] + (x * g['cell'] - g['pad']) / g['mlng']
    return [lat, lng]


def trace_contour(inside, g):
    """Moore 邻域追踪区域外边界，返回有序格子列"""
    W, H = g['W'], g['H']

    def ins(y, x):
        return 0 <= y < H and 0 <= x < W and inside[y * W + x] == 1

    start = None
    for y in range(1, H - 1):
        row = y * W
        for x in range(1, W - 1):
            if inside[row + x] and (not ins(y, x - 1) or not ins(y + 1, x) or not ins(y - 1, x) or not ins(y, x + 1)):
                start = (y, x)
                break
        if start:
            break
    if not start:
        return []
    dirs = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]
    contour = [start]
    cur = start
    prev_dir = 0
    for _ in range(8 * (W + H)):
        found = None
        for k in range(8):
            d = (prev_dir + 6 + k) % 8
            ny, nx = cur[0] + dirs[d][0], cur[1] + dirs[d][1]
            if ins(ny, nx):
                found = (ny, nx)
                prev_dir = d
                break
        if not found:
            break
        if found == start and len(contour) > 4:
            break
        contour.append(found)
        cur = found
    return contour


def _closest_on_seg(a, b, p):
    ay, ax = a
    by, bx = b
    py, px = p
    dy, dx = by - ay, bx - ax
    den = dy * dy + dx * dx
    t = 0.0 if den == 0 else ((py - ay) * dy + (px - ax) * dx) / den
    t = max(0.0, min(1.0, t))
    return [ay + t * dy, ax + t * dx]


def snap_contour(contour, cellseg, ways, g, radius=2):
    """把轮廓格子吸附到最近的真实道路段，返回 [(pt, name)]"""
    out = []
    for (y, x) in contour:
        c = _cell_center(g, y, x)
        best = None
        for rr in range(0, radius + 1):
            for dy in range(-rr, rr + 1):
                for dx in range(-rr, rr + 1):
                    lst = cellseg.get((y + dy, x + dx))
                    if not lst:
                        continue
                    for code in lst:
                        wi, si = code >> 16, code & 0xFFFF
                        w = ways[wi]
                        if si + 1 >= len(w['pts']):
                            continue
                        p = _closest_on_seg(w['pts'][si], w['pts'][si + 1], c)
                        d = dist(p, c)
                        if best is None or d < best[0]:
                            best = (d, p, w['name'])
            if best:
                break
        if best:
            out.append((best[1], best[2]))
    return out
def assemble_ring(segs):
    """把边界小段按"区域在左手侧"定向后接成闭环，取面积最大的环"""
    directed = []
    for s in segs:
        dlat = s['pb'][0] - s['pa'][0]
        dlng = s['pb'][1] - s['pa'][1]
        n = math.hypot(dlat, dlng) or 1e-12
        left_y, left_x = -dlng / n, dlat / n          # 左手法线（行,列）
        # inward 记录的是 +p = (-dlng, dlat) 方向是否在内侧
        inside_on_left = (s['inward'] == '+p')
        if inside_on_left:
            directed.append({'a': s['a'], 'b': s['b'], 'pa': s['pa'], 'pb': s['pb'], 'name': s['name']})
        else:
            directed.append({'a': s['b'], 'b': s['a'], 'pa': s['pb'], 'pb': s['pa'], 'name': s['name']})

    out_map = {}
    for d in directed:
        out_map.setdefault(d['a'], []).append(d)

    loops = []
    used = set()
    for d0 in directed:
        if id(d0) in used:
            continue
        loop = []
        cur = d0
        start = d0['a']
        guard = 0
        while True:
            used.add(id(cur))
            loop.append(cur)
            guard += 1
            if cur['b'] == start or guard > len(directed) + 5:
                break
            cands = [c for c in out_map.get(cur['b'], []) if id(c) not in used]
            if not cands:
                loop = []
                break
            if len(cands) > 1:
                # 取转角最小的，保持沿边界直行
                vy = cur['pb'][0] - cur['pa'][0]
                vx = cur['pb'][1] - cur['pa'][1]
                nn = math.hypot(vy, vx) or 1e-12
                vy, vx = vy / nn, vx / nn

                def turn(c):
                    wy = c['pb'][0] - c['pa'][0]
                    wx = c['pb'][1] - c['pa'][1]
                    m = math.hypot(wy, wx) or 1e-12
                    return -(vy * wy / m + vx * wx / m)
                cands.sort(key=turn)
            cur = cands[0]
        if len(loop) >= 6:
            loops.append(loop)
    if not loops:
        return None, None

    def loop_area(lp):
        ring = [lp[0]['pa']] + [s['pb'] for s in lp]
        return abs(_area(ring))

    loops.sort(key=loop_area, reverse=True)
    best = loops[0]
    ring = [list(best[0]['pa'])] + [list(s['pb']) for s in best]
    return ring, best


def _area(ring):
    if len(ring) < 3:
        return 0.0
    lat0 = math.radians(sum(p[0] for p in ring) / len(ring))
    s = 0.0
    for i in range(len(ring) - 1):
        y1, x1 = ring[i]
        y2, x2 = ring[i + 1]
        s += (x1 * 111320 * math.cos(lat0)) * (y2 * 110540) - (x2 * 111320 * math.cos(lat0)) * (y1 * 110540)
    return s / 2 / 1e6


def center_of_ways(ways):
    """用道路几何的加权中心作为种子（按长度加权）"""
    sy = sx = sw = 0.0
    for w in ways:
        pts = w['pts']
        for i in range(len(pts) - 1):
            d = dist(pts[i], pts[i + 1])
            sy += (pts[i][0] + pts[i + 1][0]) / 2 * d
            sx += (pts[i][1] + pts[i + 1][1]) / 2 * d
            sw += d
    if not sw:
        return None
    return [sy / sw, sx / sw]


def flood_boundary(city, ways, cell_m=60.0, wall_r=None, seed=None):
    """主入口：返回 dict(ring, segments, meta) 或 (None, reason)
    依次尝试：原样围合 → 封 200m 断头 → 封 400m 断头 + 加厚墙体。"""
    if not ways:
        return None, '没有可用道路'
    if wall_r:
        attempts = [(wall_r, 0)]
    else:
        attempts = [(1, 0), (1, 200), (2, 300), (2, 450), (3, 600)]
    last_reason = None
    best = None
    for r, gap in attempts:
        res, err = _flood_attempt(ways, cell_m=cell_m, wall_r=r, gap_tol=gap, seed=seed)
        if res:
            res['meta']['wall_r'] = r
            res['meta']['gap_tol'] = gap
            area = res['meta'].get('area_km2') or 0
            # 取面积最大且不过分离谱的结果（同面积优先更细的墙）
            if 2 <= area <= 3200 and (best is None or area > best[0] + 1):
                best = (area, res)
        else:
            last_reason = err
    if best:
        return best[1], None
    return None, last_reason


def _flood_attempt(ways, cell_m=60.0, wall_r=1, gap_tol=0, seed=None):
    g = _grid(ways, cell_m=cell_m)
    if g['W'] * g['H'] > 8_000_000:
        return None, '范围过大'
    extra = close_gaps(ways, tol=gap_tol) if gap_tol else []
    grid, cellseg = _draw_walls(g, ways, r=wall_r, extra=extra)

    comps = _components(grid, g, min_cells=max(60, int(1.0 * (1000.0 / cell_m) ** 2)))
    if not comps:
        return None, '没有封闭区域'

    target = seed or center_of_ways(ways)
    if not target:
        return None, '无种子点'
    tc = _to_cell(g, target)

    best = None
    for c in comps:
        if c['border']:
            continue
        d = math.hypot(c['cy'] - tc[0], c['cx'] - tc[1]) * cell_m
        if d > 12000:
            continue
        # 面积为主，靠近市中心为辅
        score = c['area_km2'] - d / 1000.0 * 0.2
        if best is None or score > best[0]:
            best = (score, c)
    if not best:
        return None, '市中心附近没有闭合区域（墙宽 %d 格）' % wall_r

    inside = _flood_from(g, grid, best[1]['seed'])
    status = 'closed'

    contour = trace_contour(inside, g)
    if len(contour) < 20:
        return None, '轮廓点过少（%d）' % len(contour)
    snapped = snap_contour(contour, cellseg, ways, g, radius=2)
    if len(snapped) < 20:
        return None, '轮廓吸附失败（%d）' % len(snapped)

    # 去掉连续重复点
    ring = []
    names = []
    for p, nm in snapped:
        if ring and dist(ring[-1], p) < 2.0:
            continue
        ring.append(p)
        names.append(nm)
    if len(ring) < 10:
        return None, '边界点过少'
    # 闭合
    if dist(ring[0], ring[-1]) > 1.0:
        ring.append(ring[0])
        names.append(names[0])

    by_name = {}
    for nm in names:
        by_name[nm] = by_name.get(nm, 0) + 1

    def conv(p):
        lng, lat = wgs2gcj(p[1], p[0])
        return [round(lat, 6), round(lng, 6)]

    ring_pts = rdp(ring, 0.000014)
    ring_g = [conv(p) for p in ring_pts]
    segments = []
    ordered = []
    cur = None
    for i, p in enumerate(ring):
        nm = names[i]
        if cur and cur['name'] == nm:
            cur['path'].append(p)
        else:
            cur = {'name': nm, 'mode': 'ROAD', 'path': [p]}
            ordered.append(cur)
    for c in ordered:
        if len(c['path']) < 2:
            continue
        pth = rdp(c['path'], 0.000014) if len(c['path']) > 2 else c['path']
        segments.append({'name': c['name'], 'mode': 'ROAD', 'path': [conv(p) for p in pth]})

    area = abs(_area(ring_g))
    meta = {
        'mode': 'road',
        'source': 'OpenStreetMap (ODbL)',
        'method': 'flood',
        'area_km2': round(area, 1),
        'points': len(ring_g),
        'segments': len(segments),
        'roads_used': len(by_name),
        'cell_m': cell_m,
    }
    return {'ring': ring_g, 'segments': segments, 'meta': meta, 'roads_used': list(by_name)}, None
