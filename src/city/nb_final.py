#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
nb_final.py —— 宁波市摩托车禁行区真实边界构建。

依据：宁波市人民政府《关于在宁波市中心区范围实施交通新四禁方案的通告》
（2012-03-01 发布，2012-03-27 施行）：
「0:00-24:00 禁止摩托车（除执法部门公务车辆等以外）在中心区道路上通行；
中心区：逆时针由北环东路—北环西路—机场北路—机场路—鄞州大道—
鄞县大道—东环南路—东环北路等道路构成的封闭圈」。2026 年甬政复〔2026〕
121 号行政复议决定再次确认该封闭圈与禁摩规定仍然有效。

本图绘制上述 8 条道路围成的合围面。OSM 里道路存在地面层/高架层两套
命名、对向车道与立交断段：按逆时针顺序逐段沿最优真实链切片，链间断口
用周边路网 shortest_path 补线，个别未连通立交用短直线沿走向衔接。
不作形状拟合。

输出：_nb_result.json  {ring, segments, meta}
"""
import json, os, sys

BASE = 'D:/d/workspace/lk/agent/workbuddy/buffer/city_pages'
sys.path.insert(0, os.path.join(BASE, 'src'))
import boot  # noqa: F401
import realgeo as R

WAYS = json.load(open(os.path.join(BASE, '_nb_ways.json'), encoding='utf-8'))

def chains_of(names):
    ws = [w for w in WAYS if w['name'] in names]
    return sorted(R.merge_continuations(R.stitch(ws)), key=lambda c: -R.plen(c['pts']))

CH = {
    '北界连续': chains_of(['北环西路', '北环西路高架', '北环东路', '北环东路高架']),
    '北环东路': chains_of(['北环东路', '北环东路高架']),
    '北环西路': chains_of(['北环西路', '北环西路高架']),
    '机场北路': chains_of(['机场北路', '机场北路高架']),
    '机场路':   chains_of(['机场路', '机场路高架', '机场南路', '机场南路高架']),
    '鄞州大道': chains_of(['鄞州大道', '鄞州大道高架']),
    '鄞县大道': chains_of(['鄞县大道']),
    '东环南路': chains_of(['东环南路', '东环南路高架']),
    '东环北路': chains_of(['东环北路', '东环北路辅路']),
}
GRAPH, XY = R.build_node_graph(WAYS)

# 精确角点（WGS84）
C0 = (29.9339, 121.5586)   # 北环东路 × 北环西路（北界中）
C1 = (29.9257, 121.5086)   # 北环西路 × 机场北路（西北角）
C2 = (29.9154, 121.5086)   # 机场北路南端（接机场路）
C2b = (29.9042, 121.5087)  # 机场路北端
C3 = (29.8193, 121.4864)   # 机场路 × 鄞州大道（西南角）
C4 = (29.8074, 121.6068)   # 鄞州大道 × 鄞县大道（南界中）
C5 = (29.8096, 121.6418)   # 鄞县大道东段（接东环南）
C5b = (29.8229, 121.6390)  # 东环南路高架南端
C6 = (29.8653, 121.6554)   # 东环南路 × 东环北路（东界中）
C7 = (29.9363, 121.6385)   # 东环北路（接北环东）
C7b = (29.9394, 121.6384)  # 北环东路


def line(a, b, n=3):
    return [[a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]
            for i in range(n + 1)]


def cut_chain(name, a, b):
    """在该路所有链中选代价最小的切片"""
    best = None
    for ci, ch in enumerate(CH[name]):
        if R.plen(ch['pts']) < 300:
            continue
        seg, ln, sn = R.slice_chain({'pts': ch['pts']}, a, b)
        sc = ln + sn * 3
        if best is None or sc < best[0]:
            best = (sc, seg, sn, ci, ln)
    if best is None:
        return None, None
    return best[1], best[2]


def walk(a, b, maxd):
    try:
        return R.shortest_path(GRAPH, XY, a, b, maxd=maxd)
    except Exception:
        return None


ring = []
segs = []

def add(name, pts, mode='ROAD', note=None):
    global ring
    if not pts or len(pts) < 2:
        print('  !! empty seg', name, flush=True)
        return
    if not ring:
        ring = [[p[0], p[1]] for p in pts]
    else:
        ring.extend([[p[0], p[1]] for p in pts[1:]])
    ds = [R.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    print('  %-24s %-5s n=%3d len=%6.0fm maxseg=%4.0fm%s' % (
        name, mode, len(pts), R.plen(pts), max(ds) if ds else 0,
        (' snap=%.0f' % note) if note is not None else ''), flush=True)
    segs.append({'name': name, 'mode': mode, 'path': [[p[0], p[1]] for p in pts]})


# 逆时针：西北 → 西界 → 西南 → 南界 → 东南 → 东界 → 东北 → 北界 → 回西北
# 北界用一条连续高架链（C7b 东北角 → C1 西北角），避免地面/高架两层
# 平行线在北界中附近形成楔形回折。

# 1. 西界北段：机场北路 C1→C2
p, sn = cut_chain('机场北路', C1, C2)
add('西界·机场北路', p, 'ROAD', sn)

# 3. 西界断口：C2→C2b 真实路网补线
p = walk(C2, C2b, 2500)
add('西界·机场北路接机场路', p if p else line(C2, C2b, 5), 'ROAD' if p else 'LINE')

# 4. 西界南段：机场路 C2b→C3
p, sn = cut_chain('机场路', C2b, C3)
add('西界·机场路', p, 'ROAD', sn)

# 5. 南界西段：鄞州大道 C3→C4
p, sn = cut_chain('鄞州大道', C3, C4)
add('南界·鄞州大道', p, 'ROAD', sn)

# 6. 南界中：鄞县大道 C4→C5
p, sn = cut_chain('鄞县大道', C4, C5)
add('南界·鄞县大道', p, 'ROAD', sn)

# 7. 东南断口：C5→C5b 真实路网补线
p = walk(C5, C5b, 3500)
add('东南·鄞县大道接东环南', p if p else line(C5, C5b, 6), 'ROAD' if p else 'LINE')

# 8. 东界南段：东环南路 C5b→C6
p, sn = cut_chain('东环南路', C5b, C6)
add('东界·东环南路', p, 'ROAD', sn)

# 9. 东界北段：东环北路 C6→C7
p, sn = cut_chain('东环北路', C6, C7)
add('东界·东环北路', p, 'ROAD', sn)

# 10. 东北断口：C7→C7b 短直线（立交上下层未连通）
add('东北·东环北接北环东', line(C7, C7b, 3), 'LINE')

# 11. 北界整条：北环东/西路高架 C7b（东北）→ C1（西北），一次切片闭合
p, sn = cut_chain('北界连续', C7b, C1)
add('北界·北环东/西高架', p, 'ROAD', sn)

if R.dist(ring[0], ring[-1]) > 1:
    ring.append(list(ring[0]))

area = R.ring_area_km2(ring)
print('\nRING n=%d area=%.1fkm2 perim=%.1fkm' % (len(ring), area, R.plen(ring) / 1000))
out = {
    'ring': ring,
    'segments': segs,
    'meta': {
        'mode': 'road', 'source': 'OpenStreetMap (ODbL)',
        'method': '8-road enclosure, per-segment chain slice + real-net gap fill',
        'area_km2': round(area, 1), 'points': len(ring), 'segments': len(segs),
        'notice': '2012 New Four Bans notice, 8-road closed ring',
    },
}
json.dump(out, open(os.path.join(BASE, '_nb_result.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('saved _nb_result.json', flush=True)
