#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
wz_final.py —— 温州市主城区摩托车禁行区真实边界构建。

依据：温州市公安局交通管理局《关于调整部分道路的禁令标志及辅助标志的公告》
（2025-04-11 发布）第四条：「在香源路-会展路-蒲中路-上江路-三垟大道-
瓯海大道-娄东大街-翠微大道-双南线-泰力路-瓯江的合围区域的边界道路以及
交叉口……增设、更换为区域禁止摩托车驶入标志」（主城区全天禁摩）。
本图绘制该主城区全天禁摩合围面。

说明：公告"双南线"在 OSM 中对应的"新双南线"位于南部
(lat 27.94-27.96)，与该合围区西北角（翠微大道/泰力路，lat 28.02）并不
衔接，实际西北角由翠微大道直接接泰力路。北界用瓯江中心线（waterway=river，
way 覆盖 lng 120.597-120.712）。角点由相邻道路求交（gap 0-35m）确定，
断口用周边路网 shortest_path 补线，江滨隔堤处用短直线沿走向衔接。不作形状拟合。

输出：_wz_result.json  {ring, segments, meta}
"""
import json, os, sys

BASE = 'D:/d/workspace/lk/agent/workbuddy/buffer/city_pages'
sys.path.insert(0, os.path.join(BASE, 'src'))
import boot  # noqa: F401
import realgeo as R

WAYS = json.load(open(os.path.join(BASE, '_wz_ways.json'), encoding='utf-8'))

def chains_of(names):
    ws = [w for w in WAYS if w['name'] in names]
    return sorted(R.merge_continuations(R.stitch(ws)), key=lambda c: -R.plen(c['pts']))

CH = {
    '香源路':   chains_of(['香源路']),
    '会展路':   chains_of(['会展路']),
    '蒲中路':   chains_of(['蒲中路']),
    '上江路':   chains_of(['上江路']),
    '三垟大道': chains_of(['三垟大道']),
    '瓯海大道': chains_of(['瓯海大道']),
    '娄东大街': chains_of(['娄东大街']),
    '翠微大道': chains_of(['翠微大道']),
    '泰力路':   chains_of(['泰力路']),
}
# 瓯江中心线（北界）——按端点取覆盖主城区的那条
OJ = None
for w in WAYS:
    if w['name'] == '瓯江' and len(w['pts']) >= 15:
        p = w['pts']
        if abs(p[0][1] - 120.5973) < 0.003 and abs(p[-1][1] - 120.7125) < 0.003:
            OJ = p
            break
if OJ is None:
    raise SystemExit('Oujiang centerline not found')

GRAPH, XY = R.build_node_graph(WAYS)

# 精确角点（WGS84）
N1 = (28.0302, 120.6106)   # 瓯江上靠近泰力路北端的点（北界西端）
N2 = (28.0284, 120.7125)   # 瓯江东端（香源路北端方向）
J_xy = (28.0160, 120.7164) # 香源路 × 会展路
J_ph = (28.0026, 120.7264) # 会展路 × 蒲中路
J_ps = (27.9947, 120.7208) # 蒲中路 × 上江路
J_sj = (27.9880, 120.7168) # 上江路 × 三垟大道
S1 = (27.9723, 120.7092)   # 三垟大道南端
S2 = (27.9640, 120.6128)   # 瓯海大道西端（接娄东）
J_oh = (27.9674, 120.6089) # 瓯海大道 × 娄东大街
J_lc = (27.9837, 120.6100) # 娄东大街 × 翠微大道
T_s = (28.0202, 120.6046)  # 泰力路南端
T_n = (28.0272, 120.6078)  # 泰力路北端
C_n = (28.0182, 120.6204)  # 翠微大道北端


def line(a, b, n=3):
    return [[a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]
            for i in range(n + 1)]


def cut(name, a, b):
    best = None
    for ci, ch in enumerate(CH[name]):
        if R.plen(ch['pts']) < 150:
            continue
        seg, ln, sn = R.slice_chain({'pts': ch['pts']}, a, b)
        sc = ln + sn * 3
        if best is None or sc < best[0]:
            best = (sc, seg, sn, ci)
    if best is None:
        return None, None
    return best[1], best[2]


def cut_idx(name, idx, a, b):
    seg, ln, sn = R.slice_chain({'pts': CH[name][idx]['pts']}, a, b)
    return seg, sn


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
    print('  %-26s %-5s n=%3d len=%6.0fm maxseg=%4.0fm%s' % (
        name, mode, len(pts), R.plen(pts), max(ds) if ds else 0,
        (' snap=%.0f' % note) if note is not None else ''), flush=True)
    segs.append({'name': name, 'mode': mode, 'path': [[p[0], p[1]] for p in pts]})


# 逆时针：瓯江(西→东) → 东北接 → 东界南下 → 东南接 → 南界西行 → 西南接 → 西界北上 → 西北接 → 回
# 北界：瓯江中心线从 N1 切片到 N2
oj_seg, oj_sn, _ = R.slice_chain({'pts': OJ}, N1, N2)
add('北界·瓯江中心线', oj_seg, 'RIVER')

# 东北：瓯江东端 → 香源路×会展路交点（江滨隔堤，短直线）
add('东北·瓯江接会展路', line(N2, J_xy, 4), 'LINE')

# 东界：会展路 → 蒲中路 → 上江路 → 三垟大道
# 香源路在此仅作合围命名节点（交点即起点），其北向突出段不属合围边界，跳过
p, sn = cut_idx('会展路', 1, J_xy, J_ph)
add('东界·会展路', p, 'ROAD', sn)

p1, s1 = cut_idx('蒲中路', 1, J_ph, (27.9971, 120.7222))
p0, s0 = cut_idx('蒲中路', 0, (27.9971, 120.7221), J_ps)
puz = p1 + [[x[0], x[1]] for x in p0[1:]]
add('东界·蒲中路', puz, 'ROAD')

p, sn = cut_idx('上江路', 0, J_ps, J_sj)
add('东界·上江路', p, 'ROAD', sn)

p, sn = cut_idx('三垟大道', 0, J_sj, S1)
add('东界·三垟大道', p, 'ROAD', sn)

# 东南：三垟大道南端 → 瓯海大道东段（短直线，接到 chain[4] 东端）
oj_e = (27.9731, 120.7016)  # 瓯海大道 chain[4] 东端
add('东南·三垟接瓯海大道', line(S1, oj_e, 3), 'LINE')

# 南界：瓯海大道分三段拼接 chain[4](东) → chain[1](中) → chain[2](西)
seg4, sn4 = cut_idx('瓯海大道', 4, (27.9731, 120.7016), (27.9705, 120.6811))
seg1, sn1 = cut_idx('瓯海大道', 1, (27.9708, 120.6809), (27.9648, 120.6463))
seg2, sn2 = cut_idx('瓯海大道', 2, (27.9674, 120.6400), S2)
oh = seg4 + [[x[0], x[1]] for x in seg1[1:]] + [[x[0], x[1]] for x in seg2[1:]]
add('南界·瓯海大道', oh, 'ROAD')

# 西南：瓯海大道 → 娄东大街（真实路网补线）
p = walk(S2, J_oh, 1000)
add('西南·瓯海接娄东大街', p if p else line(S2, J_oh, 3), 'ROAD' if p else 'LINE')

# 西界：娄东大街 → 翠微大道
p, sn = cut('娄东大街', J_oh, J_lc)
add('西界·娄东大街', p, 'ROAD', sn)

# 翠微大道分两段拼接（chain0 北端到 28.0027 + 短接 + chain2 到 C_n）
c0, c0sn = cut_idx('翠微大道', 0, (27.9839, 120.6100), (28.0027, 120.6145))
c2, c2sn = cut_idx('翠微大道', 2, (28.0039, 120.6156), C_n)
cui = c0 + [[x[0], x[1]] for x in line((28.0027, 120.6145), (28.0039, 120.6156), 2)[1:]] \
         + [[x[0], x[1]] for x in c2[1:]]
add('西界·翠微大道', cui, 'ROAD')

# 西北：翠微大道 → 泰力路（真实路网补线）
p = walk(C_n, T_s, 3000)
add('西北·翠微接泰力路', p if p else line(C_n, T_s, 5), 'ROAD' if p else 'LINE')

# 泰力路南 → 北
p, sn = cut('泰力路', T_s, T_n)
add('西界·泰力路', p, 'ROAD', sn)

# 西北：泰力路北端 → 瓯江西端（江滨隔堤，短直线）
add('西北·泰力路接瓯江', line(T_n, N1, 4), 'LINE')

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
        'method': 'notice enclosure, per-segment chain slice + Oujiang centerline + real-net gap fill',
        'area_km2': round(area, 1), 'points': len(ring), 'segments': len(segs),
        'notice': '2025-04-11 notice, main urban area all-day motorcycle ban',
    },
}
json.dump(out, open(os.path.join(BASE, '_wz_result.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('saved _wz_result.json', flush=True)
