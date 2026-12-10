# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""把真实路段链按“最近端点”接成闭环（用于环路型城市，如天津外环）。"""
import math

from realgeo import dist, plen, rdp, wgs2gcj


def _chain_pts(ch):
    return ch['pts'] if isinstance(ch, dict) else ch


def greedy_ring(chains, max_gap=900.0, min_len=1500.0, tail_limit=40, start=None):
    """从最长链出发，每次接最近的未用链；每走一步都记录“能否闭合”，最后取围合面积最大的闭环。

    单向贪心容易被双向车道骗（出去再沿平行车道回来，围成细长条），所以：
    1) 记录所有中间闭环候选，不只第一个；
    2) 支持多起点，由 best_ring() 遍历起点取最大面积。
    返回 dict(ring=[pts], links=[{gap}], length_m, closed, area_km2, unused)
    """
    cs = []
    for c in chains:
        pts = _chain_pts(c)
        if len(pts) >= 2 and plen(pts) >= min_len:
            cs.append(list(pts))
    if len(cs) < 3:
        return None
    cs.sort(key=lambda p: -plen(p))

    s = 0 if start is None else start
    ring = list(cs[s])
    used = {s}
    links = []
    cands = []

    def close_cand():
        g = dist(ring[-1], ring[0])
        if g > max_gap:
            return
        rr = ring + [list(ring[0])]
        cands.append({'ring': rr, 'links': links + [{'gap': g, 'kind': 'CLOSE'}],
                      'length_m': plen(rr), 'area_km2': ring_area_km2(rr), 'used': len(used)})

    while len(used) < len(cs) and len(used) < tail_limit:
        close_cand()
        tail = ring[-1]
        best = None
        for i, pts in enumerate(cs):
            if i in used:
                continue
            for rev in (False, True):
                p = list(reversed(pts)) if rev else pts
                d = dist(tail, p[0])
                if d > max_gap:
                    continue
                # 回到尾部附近的平行车道属于“原路折返”，降权
                back = dist(tail, p[-1])
                if back < 300 and d < 300:
                    continue
                score = d + (0 if back > d else 200)
                if best is None or score < best[0]:
                    best = (score, i, p, d)
        if not best:
            break
        score, i, p, d = best
        used.add(i)
        links.append({'gap': d, 'kind': 'JOIN'})
        for q in p:
            if ring and dist(ring[-1], q) < 1.0:
                continue
            ring.append(q)
    close_cand()

    if not cands:
        return {'ring': ring, 'links': links, 'length_m': plen(ring), 'closed': False,
                'area_km2': ring_area_km2(ring), 'unused': len(cs) - len(used)}
    best_c = max(cands, key=lambda c: c['area_km2'])
    best_c['closed'] = True
    best_c['unused'] = len(cs) - best_c['used']
    best_c['max_gap'] = max((l['gap'] for l in best_c['links']), default=0)
    return best_c


def best_ring(chains, max_gap=900.0, min_len=1500.0, tries=10):
    """多起点试接环，取面积最大的闭环"""
    best = None
    for st in range(tries):
        r = greedy_ring(chains, max_gap=max_gap, min_len=min_len, start=st)
        if not r:
            break
        if r.get('closed') and (best is None or r['area_km2'] > best['area_km2']):
            r['start'] = st
            best = r
    return best


# ---------------------------------------------------------------- 图枚举法

def _cluster(points, tol):
    """端点聚类（并查集），返回每个点的簇号"""
    n = len(points)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    # 网格加速
    cell = max(tol, 1e-6) * 2
    buckets = {}
    for i, p in enumerate(points):
        buckets.setdefault((int(p[0] / cell), int(p[1] / cell)), []).append(i)
    for (gy, gx), idxs in buckets.items():
        near = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                near.extend(buckets.get((gy + dy, gx + dx), ()))
        for i in idxs:
            for j in near:
                if i < j and dist(points[i], points[j]) <= tol:
                    ri, rj = find(i), find(j)
                    if ri != rj:
                        parent[ri] = rj
    return [find(i) for i in range(n)]


def cycle_ring(chains, node_tol=450.0, min_len=1200.0, min_area=5.0, max_edges=26):
    """把链当图上的边（端点聚成节点），枚举简单环，取围合面积最大的那个。

    双向车道的两条平行链会形成面积≈0 的细长环，被 min_area 直接过滤。
    """
    cs = []
    for c in chains:
        pts = _chain_pts(c)
        if len(pts) >= 2 and plen(pts) >= min_len:
            cs.append(list(pts))
    if len(cs) < 3:
        return None

    ends = []
    for pts in cs:
        ends.append(pts[0])
        ends.append(pts[-1])
    cid = _cluster(ends, node_tol)

    edges = []
    for k, pts in enumerate(cs):
        a, b = cid[2 * k], cid[2 * k + 1]
        if a == b:
            continue
        edges.append({'a': a, 'b': b, 'pts': pts, 'len': plen(pts)})
    if len(edges) < 3:
        return None

    adj = {}
    for i, e in enumerate(edges):
        adj.setdefault(e['a'], []).append(i)
        adj.setdefault(e['b'], []).append(i)

    # 取每个节点处最长的几条边（剪枝，避免互通立交的碎链爆炸）
    best = []
    seen = set()

    def walk(node, start_node, used, seq, cur_pts):
        if len(seq) >= max_edges:
            return
        for ei in adj.get(node, ()):
            if ei in used:
                continue
            e = edges[ei]
            nxt = e['b'] if e['a'] == node else e['a']
            pts = e['pts'] if e['a'] == node else list(reversed(e['pts']))
            newpts = cur_pts + pts[1:]
            if nxt == start_node and len(seq) >= 2:
                ring = newpts + [newpts[0]]
                key = (len(ring), round(sum(p[0] for p in ring), 4), round(sum(p[1] for p in ring), 4))
                if key not in seen:
                    seen.add(key)
                    a = ring_area_km2(ring)
                    if a >= min_area:
                        best.append({'ring': ring, 'area_km2': a,
                                     'length_m': plen(ring), 'edges': len(seq) + 1,
                                     'links': [], 'closed': True, 'max_gap': 0})
                continue
            walk(nxt, start_node, used | {ei}, seq + [ei], newpts)

    roots = sorted(adj, key=lambda n: -sum(edges[i]['len'] for i in adj[n]))
    for r in roots[:12]:
        for ei in adj[r][:4]:
            e = edges[ei]
            pts = e['pts'] if e['a'] == r else list(reversed(e['pts']))
            nxt = e['b'] if e['a'] == r else e['a']
            walk(nxt, r, {ei}, [ei], list(pts))

    if not best:
        return None
    best.sort(key=lambda x: -x['area_km2'])
    return best[0]


def ring_area_km2(ring):
    if len(ring) < 3:
        return 0.0
    lat0 = math.radians(sum(p[0] for p in ring) / len(ring))
    kx = 111320.0 * math.cos(lat0)
    ky = 110540.0
    s = 0.0
    for i in range(len(ring) - 1):
        y1, x1 = ring[i]
        y2, x2 = ring[i + 1]
        s += (x1 * kx) * (y2 * ky) - (x2 * kx) * (y1 * ky)
    return abs(s) / 2 / 1e6


def to_html(ring, links, name='环路'):
    """转成页面用的 ring/segments（GCJ-02）"""
    def conv(p):
        lng, lat = wgs2gcj(p[1], p[0])
        return [round(lat, 6), round(lng, 6)]

    ring_g = [conv(p) for p in rdp(ring, 0.000012)]
    segs = [{'name': name, 'mode': 'ROAD', 'path': ring_g}]
    return ring_g, segs


# ---------------------------------------------------------------- 立交断口桥接

def local_walk(a, b, pad=0.006, max_len=2600.0, hint=None):
    """在两个断口之间，用局部真实路网（含未命名匝道）寻路，返回点列或 None。

    仅取 a、b 周边小范围的所有 highway，建节点图后跑 Dijkstra，
    路径长度上限 max_len，避免绕到别的路上去。
    """
    import heapq
    import realgeo as R

    s = min(a[0], b[0]) - pad
    n = max(a[0], b[0]) + pad
    w = min(a[1], b[1]) - pad
    e = max(a[1], b[1]) + pad
    # 镜像对带类型正则的 bbox 查询结果不稳定（同一查询两次结果不同），
    # 这里取全部 highway 再在本地过滤，并对空结果重试。
    q = ('[out:json][timeout:60];'
         'way["highway"](%s,%s,%s,%s);out geom;' % (s, w, n, e))
    els = []
    for _ in range(4):
        try:
            d = R.overpass(q, timeout=90)
            els = d.get('elements') or []
        except Exception:
            els = []
        if els:
            break
    SKIP = {'footway', 'path', 'steps', 'cycleway', 'pedestrian', 'track',
            'service', 'bridleway', 'corridor', 'elevator', 'platform'}
    els = [el for el in els if (el.get('tags') or {}).get('highway') not in SKIP]
    if not els:
        return None

    # 建图
    xy = {}
    g = {}
    for el in els:
        geo = el.get('geometry') or []
        if len(geo) < 2:
            continue
        ids = []
        for i, p in enumerate(geo):
            nid = (el['id'], i)
            xy[nid] = [p['lat'], p['lon']]
            ids.append(nid)
        for i in range(len(ids) - 1):
            u, v = ids[i], ids[i + 1]
            dd = dist(xy[u], xy[v])
            g.setdefault(u, []).append((v, dd))
            g.setdefault(v, []).append((u, dd))
    if not g:
        return None

    def nearest(p):
        best = None
        for nid, q2 in xy.items():
            dd = dist(p, q2)
            if best is None or dd < best[0]:
                best = (dd, nid)
        return best

    na, nb = nearest(a), nearest(b)
    if not na or not nb or na[0] > 400 or nb[0] > 400:
        return None

    # Dijkstra
    start, goal = na[1], nb[1]
    big = 1e18
    dv = {start: 0.0}
    prev = {}
    pq = [(0.0, start)]
    while pq:
        du, u = heapq.heappop(pq)
        if du > dv.get(u, big):
            continue
        if u == goal:
            break
        if du > max_len:
            continue
        for v, w2 in g.get(u, ()):
            nd = du + w2
            if nd < dv.get(v, big) and nd <= max_len:
                dv[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    if goal not in dv:
        return None
    path = [goal]
    while path[-1] != start:
        path.append(prev[path[-1]])
    path.reverse()
    return [xy[n2] for n2 in path]
