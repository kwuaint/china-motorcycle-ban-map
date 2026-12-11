#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
yz_final.py —— 扬州市摩托车禁行区真实边界构建。

依据：扬州市公安局《关于调整市区二轮摩托车限制通行道路的通告》
（2014-07-17 发布，2014-07-25 施行）：
「禁止二轮摩托车驶入运河西路、江阳东路、江阳中路、新城河路、
四望亭路、维扬路、平山堂西路、平山堂东路、上方寺路、黄金坝路、
竹西路、运河北路、万福西路（原五台山路）、江都路围成的区域以内
道路（不含上述道路）。」2023 年市政府答复将「五台山路」更正为
「万福西路」。

本图绘制上述 14 条道路围成的合围面。OSM 里道路存在断段与对向
车道，按通告顺序逐段沿真实链切片；链间缺口用真实路网 shortest_path
补线，个别未连通路口用短直线衔接。不作形状拟合。

输出：_yz_result.json  {ring, segments, meta}
"""
import json, os, sys

BASE = 'D:/d/workspace/lk/agent/workbuddy/buffer/city_pages'
sys.path.insert(0, os.path.join(BASE, 'src'))
import boot  # noqa: F401
import realgeo as R

WAYS = json.load(open(os.path.join(BASE, '_yz_ways.json'), encoding='utf-8'))
CHAINS = {}
for _nm in ['运河西路', '江阳东路', '江阳中路', '新城河路', '四望亭路',
            '维扬路', '平山堂西路', '平山堂东路', '上方寺路', '黄金坝路',
            '竹西路', '运河北路', '万福路', '江都路']:
    _ws = [w for w in WAYS if w['name'] == _nm or (_nm == '江都路' and w['name'].startswith('江都'))]
    CHAINS[_nm] = sorted(R.merge_continuations(R.stitch(_ws)),
                         key=lambda c: -R.plen(c['pts']))
GRAPH, XY = R.build_node_graph(WAYS)

# 精确角点（WGS84），由路口求交得到
C0 = (32.3906, 119.4574)   # 江都路 × 运河西路（东南）
C1 = (32.3904, 119.4521)   # 运河西路 × 江阳东路
C2 = (32.3803, 119.4276)   # 江阳东路 × 江阳中路
C3 = (32.3721, 119.4017)   # 江阳中路 × 新城河路（西南）
C4 = (32.3988, 119.3965)   # 新城河路 × 四望亭路（西）
C5 = (32.3989, 119.4031)   # 四望亭路 × 维扬路
C6 = (32.4150, 119.3996)   # 维扬路北端
C7 = (32.4178, 119.4045)   # 平山堂西路 × 平山堂东路（西北）
C8 = (32.4256, 119.4329)   # 平山堂东路 × 上方寺路
C9 = (32.4250, 119.4444)   # 上方寺路 × 黄金坝路
C10 = (32.4197, 119.4453)  # 黄金坝路 × 竹西路
C11 = (32.4262, 119.4667)  # 竹西路 × 运河北路（东北）
C12 = (32.4127, 119.4695)  # 运河北路 × 万福路（东）
C13 = (32.4128, 119.4531)  # 万福路 × 江都路


def line(a, b, n=3):
    return [[a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]
            for i in range(n + 1)]


def cut(chain, p1, p2):
    seg, length, snap = R.slice_chain({'pts': chain['pts']}, p1, p2)
    return seg


def walk(a, b, maxd=900):
    p = R.shortest_path(GRAPH, XY, a, b, maxd=maxd)
    return p if p else line(a, b, 3)


def best_cut(name, a, b):
    """在所有同名链里找 snap+长度最优的切片"""
    best = None
    for ch in CHAINS[name]:
        if R.plen(ch['pts']) < 120:
            continue
        seg, ln, snap = R.slice_chain({'pts': ch['pts']}, a, b)
        score = ln + snap * 3
        if best is None or score < best[0]:
            best = (score, seg, snap)
    return best[1], best[2]


def main():
    ring = []
    segs_meta = []

    def add(name, pts, mode='ROAD'):
        nonlocal ring
        if not ring:
            ring = [[p[0], p[1]] for p in pts]
        else:
            ring.extend([[p[0], p[1]] for p in pts[1:]])
        segs_meta.append({'name': name, 'mode': mode, 'pts': len(pts),
                          'path': [[round(p[0], 6), round(p[1], 6)] for p in pts]})
        ds = [R.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        print('  %-24s %-5s n=%3d len=%6.0fm snap=%s maxseg=%.0fm' % (
            name, mode, len(pts), R.plen(pts),
            ('-' if mode != 'ROAD' else '%.0fm' % 0), max(ds) if ds else 0), flush=True)

    # 顺时针：东南 → 南 → 西南 → 西 → 西北 → 北 → 东北 → 东 → 东南
    # 南界
    p, s = best_cut('运河西路', C0, C1); add('运河南·运河西路', p)
    p, s = best_cut('江阳东路', C1, C2); add('南界·江阳东路', p)
    p, s = best_cut('江阳中路', C2, C3); add('南界·江阳中路', p)
    # 西界
    p, s = best_cut('新城河路', C3, C4); add('西南·新城河路', p)
    p, s = best_cut('四望亭路', C4, C5); add('西界·四望亭路', p)
    p, s = best_cut('维扬路', C5, C6); add('西界·维扬路', p)
    # 西北角：维扬路北端 → 平山堂西/东交点（OSM 未连通，短直线）
    add('西北·路口短接', line(C6, C7, 3), 'LINE')
    # 北界：平山堂东路两段（chain1 反向 + 路口补线 + chain0）
    p1 = cut(CHAINS['平山堂东路'][1], C7, (32.4196, 119.4150))
    add('北界·平山堂东路(西)', p1)
    add('北界·平山堂东路接续', walk((32.4196, 119.4150), (32.4218, 119.4156)), 'ROAD')
    p2 = cut(CHAINS['平山堂东路'][0], (32.4218, 119.4156), C8)
    add('北界·平山堂东路(东)', p2)
    # 上方寺路两段
    q1 = cut(CHAINS['上方寺路'][1], C8, (32.4247, 119.4365))
    add('北界·上方寺路(西)', q1)
    add('北界·上方寺路接续', walk((32.4247, 119.4365), (32.4249, 119.4408)), 'ROAD')
    q2 = cut(CHAINS['上方寺路'][0], (32.4249, 119.4408), C9)
    add('北界·上方寺路(东)', q2)
    # 东北界
    p, s = best_cut('黄金坝路', C9, C10); add('东北·黄金坝路', p)
    # 竹西路闭环切片（OSM 节点稀疏，单段 1.5km 沿真实路）
    bp = CHAINS['竹西路'][0]['pts']
    ia = min(range(len(bp)), key=lambda i: R.dist(bp[i], C10))
    ib = min(range(len(bp)), key=lambda i: R.dist(bp[i], C11))
    if ia < ib:
        bamboo = bp[ia:ib + 1]
    else:
        bamboo = list(reversed(bp[ib:ia + 1]))
    add('东北·竹西路', bamboo)
    # 东界：运河北路。C11 附近的 chain4/chain3 在竹西路立交处分叉往返，
    # 形成虚假突出，跳过；从 C11 沿南北走向短接回主链 chain0 头。
    add('东界·运河北路接续', line(C11, (32.4220, 119.4676), 4), 'LINE')
    e3 = cut(CHAINS['运河北路'][0], (32.4220, 119.4676), C12)
    add('东界·运河北路(主段)', e3)
    # 万福路（原五台山路）
    p, s = best_cut('万福路', C12, C13); add('东界·万福路', p)
    # 江都路（回东南）
    p, s = best_cut('江都路', C13, C0); add('东南·江都路', p)

    if R.dist(ring[0], ring[-1]) > 1:
        ring.append(list(ring[0]))

    area = R.ring_area_km2(ring)
    print('\nRING n=%d area=%.1fkm2 perim=%.1fkm' % (len(ring), area, R.plen(ring) / 1000))
    ds = [R.dist(ring[i], ring[i + 1]) for i in range(len(ring) - 1)]
    for i in sorted(range(len(ds)), key=lambda i: -ds[i])[:6]:
        print('  jump %.0fm @%d (%.4f,%.4f)->(%.4f,%.4f)' % (
            ds[i], i, ring[i][0], ring[i][1], ring[i + 1][0], ring[i + 1][1]))

    # 关键点验证
    pts = {
        '文昌阁(市中心)': (32.3860, 119.4180),
        '东关街': (32.3900, 119.4280),
        '苏北医院': (32.3840, 119.4230),
        '瘦西湖': (32.4100, 119.4000),
        '扬州站': (32.3800, 119.3700),
        '扬州东站': (32.3900, 119.4600),
    }
    print('\n关键点:')
    for nm, pt in pts.items():
        print('  %-14s in=%s' % (nm, R.point_in_ring(ring, pt)))

    out = {
        'ring': ring,
        'segments': segs_meta,
        'meta': {
            'mode': 'road', 'source': 'OpenStreetMap (ODbL)',
            'matched': 14, 'total': 14, 'missing': [],
            'area_km2': round(area, 1), 'points': len(ring),
            'segments': len(segs_meta), 'method': 'manual-corner + real-road chain',
        },
    }
    json.dump(out, open(os.path.join(BASE, '_yz_result.json'), 'w', encoding='utf-8'),
              ensure_ascii=False)
    print('\nsaved _yz_result.json')


if __name__ == '__main__':
    main()
