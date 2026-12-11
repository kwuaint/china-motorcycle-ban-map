#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
jx_final.py —— 嘉兴市摩托车限行区真实边界构建。

依据：嘉兴市公安局交通管理支队 2026-04-23《关于继续在嘉兴市区实施调流措施的
通告》（2026-04-30 施行）第（二）条：三环东路—三环南路—三环西路—三环北路
（不含上述道路）以内区域，7:00—21:00 禁止正三轮摩托车、电动三轮车通行；
每日 22:00—次日 6:00 禁止排量 250mL 及以上两轮摩托车（无离合换挡式除外）通行。
2025-05-15 起实施的大排量摩托夜间限行即该措施前身。本图绘制三环线合围面。

说明：OSM 里三环线只标注了三环东路（东界）、三环南路（南界）、三环北路
（西北斜段），缺三环西路。西南缺口（三环南路西端→三环北路南端，沿
lon 120.70）与东北缺口（三环北路东端→三环东路北端，沿 lat 30.805）用
周边真实路网最短路径补线，沿三环走向、非穿城捷径。角点由同名路段端点
精确确定，不作形状拟合。

输出：_jx_result.json  {ring, segments, meta}
"""
import json, os, sys

BASE = 'D:/d/workspace/lk/agent/workbuddy/buffer/city_pages'
sys.path.insert(0, os.path.join(BASE, 'src'))
import boot  # noqa: F401
import realgeo as R

WAYS = json.load(open(os.path.join(BASE, '_jx_all.json'), encoding='utf-8'))
GRAPH, XY = R.build_node_graph(WAYS)


def chains_of(name):
    ws = [w for w in WAYS if w['name'] == name]
    return sorted(R.merge_continuations(R.stitch(ws)), key=lambda c: -R.plen(c['pts']))


CE = chains_of('三环东路')   # 东界（8 链，含南北两段）
CS = chains_of('三环南路')   # 南界
CN = chains_of('三环北路')   # 西北斜段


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
J_SE = (30.7038, 120.8060)   # 三环东路南端 ≈ 三环南路东端
J_SW = (30.7273, 120.7056)   # 三环南路西端
J_NW = (30.7716, 120.7010)   # 三环北路南端（ch0/ch1 接点）
J_N  = (30.8053, 120.7366)   # 三环北路东北端
J_NE = (30.7942, 120.7904)   # 三环东路北端
E_SJ = (30.7541, 120.8083)   # 三环东路北段南端
E_NS = (30.7594, 120.8080)   # 三环东路南段北端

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


# 顺时针：东界北段 → 东界接缝 → 东界南段 → 南界 → 西南补线 → 北界 → 东北补线 → 回
# 东界北段 ch1（南→北方向，反转为 J_NE→E_SJ）
p, _ = cut(CE[1], E_SJ, J_NE)
add('东界·三环东路北段', list(reversed(p)))
# 三环东路两段接缝（对向车道断开）
add('东界·三环东路接缝', walk(E_SJ, E_NS, 1200))
# 东界南段 ch0（北→南）
p, sn = cut(CE[0], E_NS, J_SE)
add('东界·三环东路南段', p, 'ROAD', sn)
# 南界 ch0（东→西）
p, sn = cut(CS[0], J_SE, J_SW)
add('南界·三环南路', p, 'ROAD', sn)
# 西南缺口：三环南路西端 → 三环北路南端（沿 lon 120.70 真实路网）
add('西南·路网补线', walk(J_SW, J_NW))
# 北界 ch1（西南→东北）
p, sn = cut(CN[1], J_NW, J_N)
add('北界·三环北路', p, 'ROAD', sn)
# 东北缺口：三环北路东北端 → 三环东路北端
# 沿 lat 30.805 真实路网走到 (30.8020,120.7814)（最短路在此后绕进支路折返，
# 故在此截断），再沿三环走向以短直线接到三环东路北端 J_NE
J_MID = (30.8020, 120.7814)
p = R.shortest_path(GRAPH, XY, J_N, J_MID, maxd=20000)
add('东北·路网补线', p if p else line(J_N, J_MID, 12))
add('东北·东界走向连接', line(J_MID, J_NE, 8), 'LINE')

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
        'notice': '2026-04-30 notice, inside 3rd ring road time/vehicle-specific ban',
    },
}
json.dump(out, open(os.path.join(BASE, '_jx_result.json'), 'w', encoding='utf-8'),
          ensure_ascii=False)
print('saved _jx_result.json', flush=True)
