#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sx_final.py —— 绍兴市摩托车禁驶区真实边界构建。

依据：绍兴市委办公室 2001 年印发《绍兴市区扩大摩托车禁驶区域实施方案》：
摩托车禁驶区域为环城河以内 8.3 平方公里老城区（包括环城路）。悬挂市区
（越城区、柯桥区）牌照的摩托车可在夜间驶入；外来及尾气超标摩托车 24 小时
禁止驶入；解放路（鲁迅路口—胜利路口）、胜利路（解放路—鲤鱼桥）夜间另行
限时通行。本图绘制环城路/环城河合围的老城区面。

OSM 中环城东路/北路/南路/西路四条同名路均有标注，构成完整环城合围。
东/北/西界各取一条完整连续链；南界由 ch0+ch1 两条对向车道端点拼接而成。
东北角环城北路东端与环城东路北端之间约 260m 缺口，用周边真实路网最短
路径补线（沿环城走向，非穿城捷径）。其余三角端点吻合（≤10m）。
解放路、胜利路为区域内部路段，不作边界。

输出：_sx_result.json  {ring, segments, meta}
"""
import json, os, sys

BASE = 'D:/d/workspace/lk/agent/workbuddy/buffer/city_pages'
sys.path.insert(0, os.path.join(BASE, 'src'))
import boot  # noqa: F401
import realgeo as R

WAYS = json.load(open(os.path.join(BASE, '_sx_all.json'), encoding='utf-8'))
GRAPH, XY = R.build_node_graph(WAYS)


def chains_of(name):
    ws = [w for w in WAYS if w['name'] == name]
    return sorted(R.merge_continuations(R.stitch(ws)), key=lambda c: -R.plen(c['pts']))


CE = chains_of('环城东路')   # 东界
CN = chains_of('环城北路')   # 北界
CS = chains_of('环城南路')   # 南界（ch0+ch1）
CW = chains_of('环城西路')   # 西界


def line(a, b, n=3):
    return [[a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]
            for i in range(n + 1)]


def walk(a, b, maxd=3000):
    p = R.shortest_path(GRAPH, XY, a, b, maxd=maxd)
    return p if p else line(a, b, 4)


# 角点（WGS84），由同名路段端点精确确定
J_SE = (29.9851, 120.5950)   # 环城东路南端 ≈ 环城南路东南端
J_NE = (30.0135, 120.5855)   # 环城东路北端
J_N  = (30.0146, 120.5831)   # 环城北路东端
J_NW = (30.0145, 120.5641)   # 环城北路西端 ≈ 环城西路北端
J_SW = (29.9898, 120.5720)   # 环城西路南端 ≈ 环城南路西南端

ring = []
segs = []


def add(name, pts, mode='ROAD', note=None):
    global ring
    # 去掉相邻重复点
    ded = [list(pts[0])]
    for p in pts[1:]:
        if R.dist(ded[-1], p) > 0.5:
            ded.append([p[0], p[1]])
    pts = ded
    if not pts or len(pts) < 2:
        print('  !! empty seg', name, flush=True)
        return
    if not ring:
        ring = [[p[0], p[1]] for p in pts]
    else:
        ring.extend([[p[0], p[1]] for p in pts[1:]])
    ds = [R.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    print('  %-26s %-5s n=%3d len=%6.0fm maxseg=%4.0fm%s' % (
        name, mode, len(pts), R.plen(pts), max(ds) if ds else 0,
        (' snap=%.0f' % note) if note is not None else ''), flush=True)
    segs.append({'name': name, 'mode': mode, 'path': [[p[0], p[1]] for p in pts]})


# 顺时针：东界（南→北）→ 东北补线 → 北界（东→西）→ 西界（北→南）→ 南界（西→东）
add('东界·环城东路', CE[0]['pts'])
ne = walk(J_NE, J_N)
add('东北·路网补线', ne)
add('北界·环城北路', CN[0]['pts'])
add('西界·环城西路', CW[0]['pts'])
add('南界·环城南路西段', list(reversed(CS[0]['pts'])))   # 西南角 → (29.9853,120.5878)
add('南界·环城南路东段', CS[1]['pts'])                  # (29.9852,120.5877) → 东南角

if R.dist(ring[0], ring[-1]) > 1:
    ring.append(list(ring[0]))

area = R.ring_area_km2(ring)
print('\nRING n=%d area=%.1fkm2 perim=%.1fkm' % (len(ring), area, R.plen(ring) / 1000))
ds = [R.dist(ring[i], ring[i + 1]) for i in range(len(ring) - 1)]
for i in sorted(range(len(ds)), key=lambda i: -ds[i])[:6]:
    print('  jump %.0fm @%d (%.4f,%.4f)->(%.4f,%.4f)' % (
        ds[i], i, ring[i][0], ring[i][1], ring[i + 1][0], ring[i + 1][1]))

out = {
    'ring': ring,
    'segments': segs,
    'meta': {
        'mode': 'road', 'source': 'OpenStreetMap (ODbL)',
        'method': 'notice enclosure, road-chain slice + real-network gap fill',
        'area_km2': round(area, 1), 'points': len(ring), 'segments': len(segs),
        'notice': '2001 scheme, inside ring-road old town (8.3 km2) ban',
    },
}
json.dump(out, open(os.path.join(BASE, '_sx_result.json'), 'w', encoding='utf-8'),
          ensure_ascii=False)
print('saved _sx_result.json', flush=True)
