# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""广州北界 18 段道路：逐段求交点、串成连续折线，并输出核对表。

规则：
- 每段用「通告名 -> OSM 名清单」显式指定，不做模糊匹配；
- 角点 = 相邻两段道路的真实几何交点（无交点时取最近点对，gap 记入表）；
- 多个交点时，取离上一角点最近的那个（保证沿通告顺序单向推进）。
"""
import json

import realgeo as R

ROADS = [
    ('北环高速公路', ['广州环城高速']),
    ('增槎路', ['增槎路']),
    ('西槎路', ['西槎路']),
    ('石潭路', ['石潭西路', '石潭路', '潭村石潭西路']),
    ('大冈街', ['大冈街', '大冈西街', '大冈东街', '大冈中街', '大冈横街']),
    ('黄石西路', ['黄石西路']),
    ('黄石东路', ['黄石东路']),
    ('白云大道北', ['白云大道北']),
    ('同泰路', ['同泰路']),
    ('同和路', ['广州大道北']),
    ('同宝路', ['同宝路']),
    ('沙太路', ['沙太北路', '沙太中路', '沙太南路']),
    ('中成路', ['中成路']),
    ('中元路', ['元岗路']),
    ('天源路', ['天源路']),
    ('广汕路', ['广汕公路', '广汕一路', '广汕二路']),
    ('开创大道', ['开创大道']),
    ('广深高速公路', ['京港澳高速', '京港澳高速（京珠高速）']),
]

SIMP_TOL = 0.00006

# 逐段核对后人工确认的角点锚位（近似即可，实际取离锚位最近的真实交点）
# 目的：一条路与多条路相交时，锁定“按通告顺序该走的那个路口”
ANCHORS = [
    (23.1665, 113.2185),   # 1 北环×增槎
    (23.1852, 113.2215),   # 2 增槎×西槎
    (23.1852, 113.2275),   # 3 西槎×石潭
    (23.2100, 113.2340),   # 4 石潭×大冈街
    (23.2122, 113.2353),   # 5 大冈街×黄石西
    (23.2054, 113.2582),   # 6 黄石西×黄石东
    (23.2041, 113.2821),   # 7 黄石东×白云大道北
    (23.2250, 113.2935),   # 8 白云大道北×同泰
    (23.2023, 113.3206),   # 9 同泰×同和
    (23.2076, 113.3230),   # 10 同和×同宝
    (23.2079, 113.3371),   # 11 同宝×沙太
    (23.1900, 113.3317),   # 12 沙太×中成
    (23.1884, 113.3374),   # 13 中成东端（断头路，接元岗路）
    (23.1740, 113.3371),   # 14 中元×天源（元岗路东端接天源路）
    (23.1939, 113.3766),   # 15 天源×广汕
    (23.1914, 113.4392),   # 16 广汕×开创
    (23.1280, 113.5340),   # 17 开创×广深（南侧路口，非科学城北侧跨线）
]


def chains_of(ways, names, min_len=60.0):
    sel = [w for w in ways if w['name'] in names and not R.is_side_way(w['name'])]
    if not sel:
        return []
    return [c for c in R.stitch(sel) if R.plen(c['pts']) >= min_len]


def nearest_on(pts, pt):
    best = None
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        dy, dx = b[0] - a[0], b[1] - a[1]
        L2 = dy * dy + dx * dx
        t = 0.0 if L2 <= 0 else max(0.0, min(1.0, ((pt[0] - a[0]) * dy + (pt[1] - a[1]) * dx) / L2))
        p = [a[0] + dy * t, a[1] + dx * t]
        d = R.dist(p, pt)
        if best is None or d < best[3]:
            best = (p, i, t, d)
    return best


def junctions(A, B, hint):
    """两链候选交点：真交点优先，其次最近点对。返回 (dist, point, 交点数)"""
    a = R.rdp(A, SIMP_TOL)
    b = R.rdp(B, SIMP_TOL)
    hits = []
    for i in range(len(a) - 1):
        for j in range(len(b) - 1):
            h = R.seg_intersect(a[i], a[i + 1], b[j], b[j + 1])
            if h:
                hits.append(h[0])
    if hits:
        return 0.0, min(hits, key=lambda q: R.dist(q, hint)), len(hits)
    sa = max(1, len(a) // 150)
    sb = max(1, len(b) // 150)
    best = None
    for i in range(0, len(a), sa):
        for j in range(0, len(b), sb):
            d = R.dist(a[i], b[j])
            if best is None or d < best[0]:
                best = (d, a[i], b[j])
    _, pa, pb = best
    qa = nearest_on(b, pa)[0]
    qb = nearest_on(a, pb)[0]
    d1, d2 = R.dist(pa, qa), R.dist(pb, qb)
    if d1 < d2:
        d, p, q = d1, pa, qa
    else:
        d, p, q = d2, pb, qb
    return d, [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2], 0


def slice_chain(pts, p1, p2):
    if len(pts) < 2:
        return [list(p1), list(p2)]
    f1 = nearest_on(pts, p1)
    f2 = nearest_on(pts, p2)
    if f1[1] + f1[2] > f2[1] + f2[2]:
        return slice_chain(pts[::-1], p1, p2)
    out = [list(p1)] + pts[f1[1] + 1:f2[1] + 1] + [list(p2)]
    clean = [out[0]]
    for p in out[1:]:
        if R.dist(clean[-1], p) > 1.5:
            clean.append(p)
    return clean


def crossings(A, B):
    a = R.rdp(A, SIMP_TOL)
    b = R.rdp(B, SIMP_TOL)
    out = []
    for i in range(len(a) - 1):
        for j in range(len(b) - 1):
            h = R.seg_intersect(a[i], a[i + 1], b[j], b[j + 1])
            if h:
                out.append(h[0])
    return out


def main():
    ways = json.load(open('_gz_ways3.json', encoding='utf-8'))
    polys = json.load(open('_polys_广州.json', encoding='utf-8'))
    lw = next(p for k, p in polys.items() if k.startswith('荔湾'))
    by = next(p for k, p in polys.items() if k.startswith('白云'))
    hp = next(p for k, p in polys.items() if k.startswith('黄埔'))

    cands = [(nm, names, chains_of(ways, names)) for nm, names in ROADS]

    ring = max(cands[0][2], key=lambda c: R.plen(c['pts']))
    xs = [p for p in crossings(ring['pts'], lw) + crossings(ring['pts'], by)
          if 23.10 < p[0] < 23.24 and p[1] < 113.26]
    J = [min(xs, key=lambda p: p[1]) if xs else ring['pts'][0]]
    print('J0  北环 × 荔湾/白云界  %.5f,%.5f   候选%d' % (J[0][0], J[0][1], len(xs)))

    gaps = [None]
    for i in range(1, len(cands)):
        anc = ANCHORS[i - 1]
        best = None
        for ca in cands[i - 1][2]:
            for cb in cands[i][2]:
                d, p, nh = junctions(ca['pts'], cb['pts'], anc)
                # 打分：有真交点时按“离锚点多近”选，没交点时 gap 优先
                score = (0.0 if d == 0 else d * 4.0) + R.dist(p, anc)
                if best is None or score < best[0]:
                    best = (score, p, nh, d)
        J.append(best[1])
        gaps.append(best[3])
        print('J%-2d %s×%s  %.5f,%.5f  gap %5.0fm  交点%d' % (
            i, cands[i - 1][0], cands[i][0], best[1][0], best[1][1], best[3], best[2]))

    xs2 = [p for c in cands[-1][2] for p in crossings(c['pts'], hp) if p[1] > 113.50]
    J.append(max(xs2, key=lambda p: p[1]) if xs2 else cands[-1][2][0]['pts'][-1])
    print('Jend 京港澳 × 黄埔界  %.5f,%.5f   候选%d' % (J[-1][0], J[-1][1], len(xs2)))

    print('\n%-3s %-8s %-12s %7s %7s  %s' % ('#', '通告名', 'OSM名', '走线m', '接缝m', '起 -> 止'))
    chain = [list(J[0])]
    roads = []
    for i, (nm, names, chs) in enumerate(cands):
        p1, p2 = J[i], J[i + 1]
        best = None
        for c in chs:
            d = nearest_on(c['pts'], p1)[3] + nearest_on(c['pts'], p2)[3]
            if best is None or d < best[0]:
                best = (d, c)
        seg = slice_chain(best[1]['pts'], p1, p2)
        ln = R.plen(seg)
        print('%-3d %-8s %-12s %7d %7.0f  %.4f,%.4f -> %.4f,%.4f' % (
            i + 1, nm, best[1].get('name', ''), round(ln),
            gaps[i] if gaps[i] else 0.0, p1[0], p1[1], p2[0], p2[1]))
        if ln < 25:
            print('      !! 几乎为 0，两角点重合')
        chain += seg[1:]
        roads.append({'n': i + 1, 'road': nm, 'osm': best[1].get('name', ''),
                      'len_m': round(ln), 'gap_in_m': round(gaps[i] or 0)})

    print('\n总长 %.1f km，点数 %d' % (R.plen(chain) / 1000.0, len(chain)))
    json.dump({'chain': chain, 'junctions': J, 'roads': roads},
              open('_gz_chain.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('-> _gz_chain.json')


if __name__ == '__main__':
    main()
