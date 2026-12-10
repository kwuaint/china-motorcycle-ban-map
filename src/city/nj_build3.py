# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""南京：stitch 链级拼接绕城南半环 + 长江主干，闭合真实边界（纯 Python）。"""
import json, os, sys, math, heapq
BASE = _boot.ROOT
sys.path.insert(0, BASE)
import realgeo as R
import ringgeo as G

d2 = json.load(open(os.path.join(BASE, '_nj_fetch2.json'), encoding='utf-8'))
d5 = json.load(open(os.path.join(BASE, '_nj_fetch5.json'), encoding='utf-8'))


def W(e, nm=None):
    g = e.get('geometry') or []
    if len(g) < 2:
        return None
    return {'id': e['id'], 'name': nm or e.get('tags', {}).get('name', ''),
            'nodes': e.get('nodes') or [], 'pts': [[p['lat'], p['lon']] for p in g]}


def pts_of(e):
    g = e.get('geometry') or []
    return [[p['lat'], p['lon']] for p in g]


def seg_dist(p, a, b):
    y, x = p; y1, x1 = a; y2, x2 = b
    if x1 == x2 and y1 == y2:
        return R.dist(p, a)
    t = ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / ((x2 - x1) ** 2 + (y2 - y1) ** 2)
    t = max(0.0, min(1.0, t))
    return R.dist(p, (y1 + t * (y2 - y1), x1 + t * (x2 - x1)))


def nearest_on_poly(pt, poly):
    best, idx = float('inf'), 0
    for i in range(len(poly) - 1):
        d = seg_dist(pt, poly[i], poly[i + 1])
        if d < best:
            best, idx = d, i
    return best, idx


def gcj(pts):
    out = []
    for p in pts:
        lng, lat = R.wgs2gcj(p[1], p[0])
        out.append([lat, lng])
    return out


# ---------- 长江主干 ----------
river_ways = []
for e in d5['river']:
    g = e.get('geometry') or []
    if len(g) < 2:
        continue
    nm = e.get('tags', {}).get('name', '')
    if nm == '长江':
        river_ways.append({'id': e['id'], 'name': nm, 'pts': [[p['lat'], p['lon']] for p in g]})
river_ways.sort(key=lambda w: (w['pts'][0][1], w['pts'][0][0]))
river_pts = []
for w in river_ways:
    pts = w['pts']
    if river_pts and R.dist(pts[0], river_pts[-1]) > R.dist(pts[-1], river_pts[-1]):
        pts = pts[::-1]
    river_pts.extend(pts if not river_pts else pts[1:])
print('river %d ways -> %d pts %.1fkm  %.4f,%.4f -> %.4f,%.4f' %
      (len(river_ways), len(river_pts), R.plen(river_pts) / 1000,
       river_pts[0][0], river_pts[0][1], river_pts[-1][0], river_pts[-1][1]))

# ---------- 绕城 stitch 链 ----------
ring_ways = []
for e in d2['ring2']:
    g = e.get('geometry') or []
    if len(g) < 2 or '绕城' not in e.get('tags', {}).get('name', ''):
        continue
    ring_ways.append({'id': e['id'], 'name': e['tags']['name'],
                      'nodes': e.get('nodes') or [], 'pts': [[p['lat'], p['lon']] for p in g]})
chains = [c for c in R.stitch(ring_ways) if len(c['pts']) >= 3]
print('ring chains', len(chains))

SW = (31.9412, 118.6200)
NE = (32.1459, 118.9451)   # 绕城东侧跨江桥南端

# 剔除明显江北的链（主体纬度 > 32.16）
keep = []
for c in chains:
    ys = [p[0] for p in c['pts']]
    if sum(1 for y in ys if y > 32.16) / len(ys) > 0.8:
        continue
    keep.append(c)
chains = keep
print('chains after north filter', len(chains))

def end_dist(c, pt):
    return min(R.dist(c['pts'][0], pt), R.dist(c['pts'][-1], pt))

si = min(range(len(chains)), key=lambda i: end_dist(chains[i], SW))
ti = min(range(len(chains)), key=lambda i: end_dist(chains[i], NE))
print('start chain %d endpoint gap %.0fm' % (si, end_dist(chains[si], SW)))
print('target chain %d endpoint gap %.0fm' % (ti, end_dist(chains[ti], NE)))

# 节点 (ci, end: 0=pts[0], 1=pts[-1])
MAXGAP = 3000.0
adj = {}
def add(u, v, w, data):
    adj.setdefault(u, []).append((v, w, data))
    adj.setdefault(v, []).append((u, w, data))

for i, c in enumerate(chains):
    add((i, 0), (i, 1), max(1.0, R.plen(c['pts'])), ('chain', i))

for i in range(len(chains)):
    for j in range(i + 1, len(chains)):
        for e1 in (0, 1):
            for e2 in (0, 1):
                a = chains[i]['pts'][0] if e1 == 0 else chains[i]['pts'][-1]
                b = chains[j]['pts'][0] if e2 == 0 else chains[j]['pts'][-1]
                d = R.dist(a, b)
                if d <= MAXGAP:
                    add((i, e1), (j, e2), d + 200, ('link', d))

# 起点：si 链上离 SW 近的端
s_end = 0 if R.dist(chains[si]['pts'][0], SW) <= R.dist(chains[si]['pts'][-1], SW) else 1
t_end = 0 if R.dist(chains[ti]['pts'][0], NE) <= R.dist(chains[ti]['pts'][-1], NE) else 1
start, target = (si, s_end), (ti, t_end)
print('start', start, 'target', target)

dist = {start: 0.0}
prev = {}
pq = [(0.0, start)]
seen = set()
while pq:
    d, u = heapq.heappop(pq)
    if u in seen:
        continue
    seen.add(u)
    if u == target:
        break
    for v, w, data in adj.get(u, []):
        nd = d + w
        if nd < dist.get(v, float('inf')):
            dist[v] = nd
            prev[v] = (u, data)
            heapq.heappush(pq, (nd, v))
if target not in dist:
    print('NO PATH'); sys.exit(1)
print('path cost %.1f km' % (dist[target] / 1000))

# 回溯展开点列
seq = []
u = target
while u != start:
    pu, data = prev[u]
    seq.append((pu, u, data))
    u = pu
seq.reverse()

# 展开
out = []
for u, v, data in seq:
    if data[0] == 'link':
        vpt = chains[v[0]]['pts'][0] if v[1] == 0 else chains[v[0]]['pts'][-1]
        if out and R.dist(out[-1], vpt) > 1:
            out.append(list(vpt))
    else:
        ci = data[1]
        pts = chains[ci]['pts']
        # 方向：从 u 端对应的点到 v 端
        if u[0] == ci:
            ustart = pts[0] if u[1] == 0 else pts[-1]
            vend = pts[0] if v[1] == 0 else pts[-1]
        else:
            ustart = pts[0] if v[1] == 0 else pts[-1]
            vend = pts[0] if u[1] == 0 else pts[-1]
        seg = pts[::-1] if R.dist(pts[0], ustart) > R.dist(pts[-1], ustart) else pts
        if out and R.dist(out[-1], seg[0]) > R.dist(out[-1], seg[-1]):
            seg = seg[::-1]
        out.extend(seg if not out else seg[1:])
south = out
print('south pts %d %.1fkm  %.4f,%.4f -> %.4f,%.4f' %
      (len(south), R.plen(south) / 1000,
       south[0][0], south[0][1], south[-1][0], south[-1][1]))
json.dump(south, open(os.path.join(BASE, '_nj_south.json'), 'w', encoding='utf-8'), ensure_ascii=False)

# 长江裁到 [south[-1](NE), south[0](SW)]
d_e, i_e = nearest_on_poly(south[-1], river_pts)
d_w, i_w = nearest_on_poly(south[0], river_pts)
print('river attach E %.0fm W %.0fm' % (d_e, d_w))
lo, hi = min(i_e, i_w), max(i_e, i_w)
seg = river_pts[lo:hi + 1]
if R.dist(seg[0], south[-1]) > R.dist(seg[-1], south[-1]):
    seg = seg[::-1]
print('river seg %.1fkm %.4f,%.4f -> %.4f,%.4f' %
      (R.plen(seg) / 1000, seg[0][0], seg[0][1], seg[-1][0], seg[-1][1]))
print('gaps E %.0fm W %.0fm' % (R.dist(south[-1], seg[0]), R.dist(seg[-1], south[0])))

# 闭合
ring = south + seg[1:]
if R.dist(ring[0], ring[-1]) > 1:
    ring.append(list(ring[0]))
ring_s = [list(p) for p in R.rdp(gcj(ring), 25)]
if R.dist(ring_s[0], ring_s[-1]) > 1:
    ring_s.append(list(ring_s[0]))
area = G.ring_area_km2(ring_s)
print('ring %d pts  %.1f km2' % (len(ring_s), area))
for nm, p in [('新街口', (32.061, 118.782)), ('夫子庙', (32.021, 118.788)),
              ('河西', (32.012, 118.730)), ('仙林', (32.106, 118.919)),
              ('东山', (31.951, 118.840)), ('江北', (32.085, 118.628))]:
    gl, gg = R.wgs2gcj(p[1], p[0])
    print('  %-6s in=%s' % (nm, R.point_in_ring(ring_s, [gg, gl])))

json.dump({'ring': ring_s,
           'segments': [{'name': '南京绕城高速（南侧）', 'path': gcj(R.rdp(south, 40))},
                        {'name': '长江主干水道', 'path': gcj(R.rdp(seg, 40))}],
           'meta': {'points': len(ring_s), 'area_km2': round(area, 1),
                    'mode': 'road', 'method': 'ring+river'}},
          open(os.path.join(BASE, '_nj_result.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('saved _nj_result.json')
