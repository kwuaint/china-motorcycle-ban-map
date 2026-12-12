#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
hf_final.py —— 合肥市摩托车限行区真实边界构建。

依据：合肥市公安局、环保局 2014-06 联合通告，自 2014-07-01 起，市区一环路
以内（不含一环路）区域 24 小时禁止摩托车通行。《合肥市道路交通安全条例》
(修订) 第三十一条第二款：市区以外摩托车不得进入二环路以内；第三十二条：
高架道路和上跨式立交桥禁止摩托车通行。本图绘制一环路合围面。

说明：合肥一环路（全长 17.2km）经高架化改造，OSM 只零星标注东/南/西/北
一环路几段，北一环路几乎无连续标注。策略：西界、南界用同名路段按 node-id
拼链 + 缺口沿真实路网补线；东界、北界因高架分段断开，用周边真实路网最短路
按一环走向补线（北界沿 lat 31.88 的濉溪路/北一环走向，东界沿 lon 117.30
的东一环路走向），非穿城捷径。角点由同名路段端点精确确定。

输出：_hf_result.json  {ring, segments, meta}
"""
import json, os, sys

BASE = 'D:/d/workspace/lk/agent/workbuddy/buffer/city_pages'
sys.path.insert(0, os.path.join(BASE, 'src'))
import boot  # noqa: F401
import realgeo as R

WAYS = json.load(open(os.path.join(BASE, '_hf_all.json'), encoding='utf-8'))
GRAPH, XY = R.build_node_graph(WAYS)


def chains_of(name):
    ws = [w for w in WAYS if w['name'] == name]
    return sorted(R.merge_continuations(R.stitch(ws)), key=lambda c: -R.plen(c['pts']))


CE = chains_of('东一环路')
CS = chains_of('南一环路')
CW = chains_of('西一环路')


def line(a, b, n=3):
    return [[a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]
            for i in range(n + 1)]


def cut(chain, a, b):
    seg, ln, sn = R.slice_chain({'pts': chain['pts']}, a, b)
    return seg, sn


def walk(a, b, maxd=20000):
    p = R.shortest_path(GRAPH, XY, a, b, maxd=maxd)
    return p if p else line(a, b, 4)


# 角点（WGS84），由同名路段端点精确确定
J_NW = (31.8724, 117.2449)   # 西一环路北端
J_NE = (31.8805, 117.3005)   # 东一环路北端
J_SE = (31.8526, 117.3025)   # 东一环路南端
J_SE_S = (31.8520, 117.3020) # 南一环路东端（东南接缝）
J_MID1 = (31.8499, 117.2844) # 南一环路中段西端（缺口东端）
J_MID2 = (31.8495, 117.2755) # 南一环路西段东端（缺口西端）
J_SW = (31.8545, 117.2479)   # 南一环路西端 ≈ 西一环路南端 (31.8544)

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
    print('  %-26s %-5s n=%3d len=%6.0fm maxseg=%4.0fm%s' % (
        name, mode, len(pts), R.plen(pts), max(ds) if ds else 0,
        (' snap=%.0f' % note) if note is not None else ''), flush=True)
    segs.append({'name': name, 'mode': mode, 'path': [[p[0], p[1]] for p in pts]})


# 顺时针：北界补线 → 东界补线 → 东南接缝 → 南界(3段) → 西界补线 → 回
# 北界：西一环北端 → 东一环北端（沿 lat 31.88 真实路网）
add('北界·北一环走向补线', walk(J_NW, J_NE))
# 东界：东一环北端 → 东一环南端（沿 lon 117.30 真实路网）
add('东界·东一环路走向补线', walk(J_NE, J_SE))
# 东南接缝：东一环路南端 → 南一环路东端（对向车道/高架断开，直线短接）
add('东南·接缝', line(J_SE, J_SE_S, 3), 'LINE')
# 南界中段：S2（东→西，31.8521→31.8499）
p, sn = cut(CS[2], J_SE_S, J_MID1)
add('南界·南一环路中段', p, 'ROAD', sn)
# 南界缺口：31.8499 → 31.8495（沿 lat 31.849 真实路网）
add('南界·缺口补线', walk(J_MID1, J_MID2, 4000))
# 南界西段：S0 反向（东→西，31.8495→31.8545）
p, sn = cut(CS[0], J_MID2, J_SW)
add('南界·南一环路西段', p, 'ROAD', sn)
# 西界：西一环路 ch0 是一股道折返闭合链（点0-16为 NW→SW 的一股道），
# 取其前段反转，得 SW→NW 沿 lon 117.245 的干净西界
wp = CW[0]['pts'][:17]
add('西界·西一环路', list(reversed(wp)), 'ROAD')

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
        'notice': '2014-07-01 notice, 24h ban inside 1st Ring Road (excluding ring)',
    },
}
json.dump(out, open(os.path.join(BASE, '_hf_result.json'), 'w', encoding='utf-8'),
          ensure_ascii=False)
print('saved _hf_result.json', flush=True)
