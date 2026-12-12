#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fz_final.py —— 福州市摩托车限行区真实边界构建。

依据：福州市公安局 2013-03-19《关于在市区二环路（含主辅路）以内道路限制
摩托车...通行的通告》（榕公综[2013]93号），自 2013-04-10 起二环路
（含主辅路）以内所有道路限制摩托车通行。二环以外多条放射线另有禁行，
本图绘制二环路合围面。

OSM 中福州二环路四段分散命名：南二环路、北二环、西二环（路/中路/北路）、
东段为连江路（北/中/南），且高架分段断开。策略：四段各取同名连续链，
用真实路网最短路补角点缺口（不穿城），得到闭合环。

输出：_fz_result.json  {ring, segments, meta}
"""
import json, os, sys

BASE = 'D:/d/workspace/lk/agent/workbuddy/buffer/city_pages'
sys.path.insert(0, os.path.join(BASE, 'src'))
import boot  # noqa: F401
import realgeo as R

WAYS = json.load(open(os.path.join(BASE, '_fz_all.json'), encoding='utf-8'))
GRAPH, XY = R.build_node_graph(WAYS)


def chains_of(name, like=False):
    ws = [w for w in WAYS if (name in w['name']) if like] if like else [w for w in WAYS if w['name'] == name]
    return sorted(R.merge_continuations(R.stitch(ws)), key=lambda c: -R.plen(c['pts']))


def pick(name, a, b, like=False):
    """取一条链，按 a->b 方向（端点就近匹配）。"""
    for ch in chains_of(name, like):
        p = list(ch['pts'])
        if R.dist(p[0], a) < 1500 and R.dist(p[-1], b) < 1500:
            return p
        if R.dist(p[-1], a) < 1500 and R.dist(p[0], b) < 1500:
            return list(reversed(p))
    # 放宽：最近链按方向
    best = None
    bd = 1e18
    for ch in chains_of(name, like):
        p = list(ch['pts'])
        d = min(R.dist(p[0], a) + R.dist(p[-1], b), R.dist(p[-1], a) + R.dist(p[0], b))
        if d < bd:
            bd = d
            if R.dist(p[0], a) <= R.dist(p[-1], b):
                best = p
            else:
                best = list(reversed(p))
    return best


def line(a, b, n=4):
    return [[a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]
            for i in range(n + 1)]


def walk(a, b, maxd=12000):
    p = R.shortest_path(GRAPH, XY, a, b, maxd=maxd)
    return p if p else line(a, b, 4)


# 角点（WGS84），由同名路段端点确定（顺时针：北界→东北缝→东界→东南缝→南界→西界回）
# 北界：北二环主链 S(26.0984,119.2770) -> E(26.1082,119.3192)
J_NW = (26.0984, 119.2770)
J_NEB = (26.1082, 119.3192)      # 北二环东端
# 东界：连江路北端 (26.1051,119.3238)，南端 (26.0273,119.3319)
J_NEL = (26.1051, 119.3238)
J_SEL = (26.0273, 119.3319)
# 南界：南二环路主链 E(26.0260,119.3375) -> S(26.0324,119.2855)
J_SE = (26.0260, 119.3375)
J_SW = (26.0324, 119.2855)

ring = []
segs = []


def add(name, pts, mode='ROAD'):
    global ring
    if not pts or len(pts) < 2:
        print('  !! empty', name, flush=True)
        return
    if not ring:
        ring = [[p[0], p[1]] for p in pts]
    else:
        ring.extend([[p[0], p[1]] for p in pts[1:]])
    ds = [R.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    print('  %-24s %-5s n=%3d len=%6.0fm maxseg=%4.0fm' % (
        name, mode, len(pts), R.plen(pts), max(ds) if ds else 0), flush=True)
    segs.append({'name': name, 'mode': mode, 'path': [[p[0], p[1]] for p in pts]})


# 北界（西->东）：北二环主链
add('北界·北二环', pick('北二环', J_NW, J_NEB))
# 东界（北->南）：沿连江路（东二环）用关键点分段最短路，保证段间连续。
east_keys = [J_NEB, J_NEL, (26.0823, 119.3300), (26.0669, 119.3308),
             (26.0546, 119.3311), (26.0502, 119.3300), J_SEL, J_SE]
for i, (a, b) in enumerate(zip(east_keys, east_keys[1:])):
    add('东界·连江路%d' % (i + 1), walk(a, b, 8000), 'LINK' if i in (0, len(east_keys) - 2) else 'ROAD')
# 南界（东->西）：南二环路主链反向
add('南界·南二环路', pick('南二环路', J_SE, J_SW))
# 西界（南->北）：沿西二环各段关键点分段最短路。
west_keys = [J_SW, (26.0407, 119.2802), (26.0581, 119.2850), (26.0705, 119.2830),
             (26.0765, 119.2798), (26.0832, 119.2781), (26.0945, 119.2777), J_NW]
for i, (a, b) in enumerate(zip(west_keys, west_keys[1:])):
    add('西界·西二环%d' % (i + 1), walk(a, b, 8000), 'ROAD')

if R.dist(ring[0], ring[-1]) > 1:
    ring.append(list(ring[0]))

area = R.ring_area_km2(ring)
print('\nRING n=%d area=%.1fkm2 perim=%.1fkm' % (len(ring), area, R.plen(ring) / 1000))
ds = [R.dist(ring[i], ring[i + 1]) for i in range(len(ring) - 1)]
for i in sorted(range(len(ds)), key=lambda i: -ds[i])[:8]:
    print('  jump %.0fm @%d (%.4f,%.4f)->(%.4f,%.4f)' % (
        ds[i], i, ring[i][0], ring[i][1], ring[i + 1][0], ring[i + 1][1]))

# 地标校验：三坊七巷 (26.0770,119.2920)/五一广场(26.0760,119.3010) 应在环内；
# 福州南站 (26.0150,119.3320)/鼓山 (26.0750,119.3800) 应在环外。
for nm, pt in [('三坊七巷', (26.0770, 119.2920)), ('五一广场', (26.0760, 119.3010)),
               ('福州南站', (26.0150, 119.3320)), ('鼓山', (26.0750, 119.3800))]:
    print('  landmark', nm, 'inside', R.point_in_ring(ring, pt))

out = {
    'ring': ring,
    'segments': segs,
    'meta': {
        'mode': 'road', 'source': 'OpenStreetMap (ODbL)',
        'method': 'notice enclosure, road-chain slice + real-network gap fill',
        'area_km2': round(area, 1), 'points': len(ring), 'segments': len(segs),
        'notice': '2013-04-10 notice, ban inside 2nd Ring Road (incl. main/service roads)',
    },
}
json.dump(out, open(os.path.join(BASE, '_fz_result.json'), 'w', encoding='utf-8'),
          ensure_ascii=False)
print('saved _fz_result.json', flush=True)
