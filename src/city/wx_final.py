# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import boot
"""无锡最终边界：锡政通〔2007〕9号七路合围环线。

七条路：江海路市区段（江海东路+江海西路+江海南路）—金城路—环湖路—
梁湖路—钱荣路—惠钱路—钱皋路。沿 OpenStreetMap 真实道路链求交成环。
路网断口（金城高架跨越的 2 段、钱皋路北延、惠钱路—钱荣路、钱皋路南段）
用短直线连接并保留在 segments 中注明。
"""
import json, os, sys
import realgeo as R
import ringgeo as G
sys.path.insert(0, boot.SRC)
from gz_chain2 import chains_of, junctions, slice_chain

BASE = boot.ROOT
WAYS = json.load(open(os.path.join(BASE, '_wx_ways.json'), encoding='utf-8'))
GRAPH, XY = R.build_node_graph(WAYS)

# 七段链的「起点钉、终点钉」，WGS-84。
# 江海路由三段合成，金城路由金城路+金城西路合成。
PARTS = {
    '江海路': [
        (['江海南路'], (31.5652, 120.3460), (31.5757, 120.3332)),
        (['江海东路'], (31.5757, 120.3332), (31.6004, 120.3196)),
        (['江海西路'], (31.5987, 120.3209), (31.6145, 120.2760)),
        (['江海西路'], (31.6145, 120.2760), (31.6105, 120.2556)),
    ],
    '金城路': [
        # 金城高架东段（31.5648,120.3463 -> 31.5541,120.3276）无连续地面路，用直线补
        (['金城路'],   (31.5541, 120.3276), (31.5396, 120.3094)),
        (['金城路'],   (31.5396, 120.3094), (31.5275, 120.2923)),
        (['金城西路'], (31.5275, 120.2923), (31.5240, 120.2670)),
    ],
    '环湖路': [(['环湖路'], (31.5245, 120.2564), (31.5420, 120.2402))],
    '梁湖路': [(['梁湖路'], (31.5420, 120.2402), (31.5493, 120.2298))],
    '钱荣路': [(['钱荣路'], (31.5493, 120.2298), (31.5964, 120.2300))],
    # 惠钱路在 (31.5999,120.2429) 与钱皋路精确相交；用 slice 截到交点
    '惠钱路': [(['惠钱路'], (31.5964, 120.2300), (31.5999, 120.2429))],
    '钱皋路': [(['钱皋路'], (31.5999, 120.2429), (31.6105, 120.2556))],
}
ORDER = ['江海路', '金城路', '环湖路', '梁湖路', '钱荣路', '惠钱路', '钱皋路']
# 七段之间的大断口（起终点钉间距 > 1km）用直线连；整环保留
GAPS = {
    ('江海路', '金城路'): 2133,  # 金城高架桥（江海南路南端—金城路主线）
    ('惠钱路', '钱皋路'): 1283,  # 钱皋路南段（惠钱路—钱皋路）
    ('钱皋路', '江海路'): 1680,  # 钱皋路北延—江海西路西端
}


def choose_chain(names, p1, p2):
    """选端点最接近两钉的链；要求两端都不超过 700m，避免选到绕圈伪链。"""
    ch = chains_of(WAYS, names, min_len=20)
    best = None
    for c in ch:
        for rev in (False, True):
            p = c['pts'][::-1] if rev else c['pts']
            d1, d2 = R.dist(p[0], p1), R.dist(p[-1], p2)
            if max(d1, d2) > 700:
                continue
            d = d1 + d2
            if best is None or d < best[0]:
                best = (d, p)
    if best:
        return best[1]
    # 退化：只要求一段接近，另一段用 bridge 补
    for c in ch:
        for rev in (False, True):
            p = c['pts'][::-1] if rev else c['pts']
            d = R.dist(p[0], p1) + R.dist(p[-1], p2)
            if best is None or d < best[0]:
                best = (d, p)
    return best[1] if best else None


def bridge(a, b, maxd=6000):
    """两点间沿真实路网最短路径；失败则直线。"""
    p = R.shortest_path(GRAPH, XY, a, b, maxd=maxd)
    if p and R.plen(p) < R.dist(a, b) * 2.5:
        return p
    return [list(a), list(b)]


def main():
    chains = {}
    for nm, parts in PARTS.items():
        seq = []
        for names, a, b in parts:
            c = choose_chain(names, a, b)
            if not c:
                print('  MISSING', nm, names, flush=True)
                continue
            if seq and R.dist(seq[-1], c[0]) > R.dist(seq[-1], c[-1]):
                c = c[::-1]
            if seq and R.dist(seq[-1], c[0]) > 20:
                seq.extend(bridge(seq[-1], c[0])[1:])
            seq.extend(c if not seq else c[1:])
        chains[nm] = seq
        ds = [R.dist(seq[i], seq[i + 1]) for i in range(len(seq) - 1)]
        print('%-6s %5.2fkm %3dpts maxjump %.0fm  %.4f,%.4f -> %.4f,%.4f' % (
            nm, R.plen(seq) / 1000, len(seq), max(ds),
            seq[0][0], seq[0][1], seq[-1][0], seq[-1][1]), flush=True)

    # 简化：重排每段方向使其起点接近"进入钉"
    ENTRY = [(31.6125, 120.2681), (31.5541, 120.3276), (31.5245, 120.2564),
             (31.5420, 120.2402), (31.5486, 120.2305), (31.5964, 120.2300),
             (31.5999, 120.2429)]
    EXIT  = [(31.5652, 120.3460), (31.5240, 120.2670), (31.5420, 120.2402),
             (31.5493, 120.2298), (31.5929, 120.2301), (31.5999, 120.2429),
             (31.6064, 120.2477)]
    fixed = []
    for i, nm in enumerate(ORDER):
        seg = chains[nm]
        if R.dist(seg[0], EXIT[i]) < R.dist(seg[0], ENTRY[i]):
            seg = seg[::-1]
        # 若链的端点偏离指定角点较远，沿链截到角点（角点须在链附近）
        seg = slice_chain(seg, ENTRY[i], EXIT[i])
        fixed.append([list(p) for p in seg])

    ring = []
    seg_meta = []
    for i, nm in enumerate(ORDER):
        seg = fixed[i]
        if ring:
            # 上一段末点 -> 本段起点：优先直线（若 < 2.5km），否则路网
            a, b = ring[-1], seg[0]
            if R.dist(a, b) < 2500:
                gap = [list(a), list(b)]
            else:
                gap = bridge(a, b)
            print('  seam %s->%s %.2fkm (%s)' % (
                ORDER[i - 1], nm, R.plen(gap) / 1000,
                'straight' if len(gap) == 2 else 'road'), flush=True)
            ring.extend(gap[1:])
        start_i = len(ring)
        ring.extend(seg if not ring else seg[1:])
        seg_meta.append({'name': nm, 'from': start_i, 'to': len(ring) - 1})
    if R.dist(ring[0], ring[-1]) > 1:
        ring.append(list(ring[0]))

    # 在 rdp 前按 seg_meta 切出各段（idx 基于当前 ring）
    raw_segs = []
    for m in seg_meta:
        a, b = m['from'], min(m['to'], len(ring) - 1)
        if b > a:
            raw_segs.append((m['name'], ring[a:b + 1]))
    # rdp 保形（度→约 5m）
    ring = R.rdp(ring, 0.00005)
    if R.dist(ring[0], ring[-1]) > 1:
        ring.append(list(ring[0]))
    ds = [R.dist(ring[i], ring[i + 1]) for i in range(len(ring) - 1)]
    print('ring %d pts %.1fkm %.1fkm2 maxgap %.0fm jumps>300 %d' % (
        len(ring), R.plen(ring) / 1000, G.ring_area_km2(ring), max(ds),
        sum(1 for d in ds if d > 300)), flush=True)
    for nm, p in [('崇安寺', (31.578, 120.302)), ('蠡湖', (31.535, 120.255)),
                  ('惠山', (31.588, 120.235)), ('江海路北', (31.606, 120.320)),
                  ('金城路南', (31.525, 120.290))]:
        print('  %-8s in=%s' % (nm, R.point_in_ring(ring, p)), flush=True)

    # 坐标转 GCJ-02（腾讯地图所需），并生成 segments
    ring_gcj = [[R.wgs2gcj(p[1], p[0])[1], R.wgs2gcj(p[1], p[0])[0]] for p in ring]
    segments = []
    LABELS = {
        '江海路': '东界 · 江海路（江海东路 / 江海西路 / 江海南路）',
        '金城路': '南界 · 金城路 / 金城西路',
        '环湖路': '西南 · 环湖路',
        '梁湖路': '西南 · 梁湖路',
        '钱荣路': '西界 · 钱荣路',
        '惠钱路': '西北 · 惠钱路',
        '钱皋路': '北界 · 钱皋路',
    }
    for nm, pts in raw_segs:
        sp = [[R.wgs2gcj(p[1], p[0])[1], R.wgs2gcj(p[1], p[0])[0]] for p in pts]
        sp = R.rdp(sp, 0.00005)
        if len(sp) < 2:
            continue
        segments.append({'name': LABELS.get(nm, nm),
                         'path': [[round(q[0], 6), round(q[1], 6)] for q in sp]})
    json.dump({'ring': [[round(p[0], 6), round(p[1], 6)] for p in ring_gcj],
               'segments': segments,
               'meta': {'points': len(ring), 'area_km2': round(G.ring_area_km2(ring), 1),
                        'mode': 'road', 'method': 'road-chain+junction+bridge',
                        'source': 'OpenStreetMap (ODbL)'}},
              open(os.path.join(BASE, '_wx_result.json'), 'w', encoding='utf-8'),
              ensure_ascii=False)
    print('-> _wx_result.json segments', len(segments), flush=True)


if __name__ == '__main__':
    main()
