#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
nt_final.py —— 南通市摩托车禁行区真实边界构建。

依据：南通市公安局交警支队《关于调整市区货车、摩托车禁行区域的通告》
(2019-12-18，2020-02-01 施行) 第二条 区域2：
由「通沙汽渡—越江路—长江北路—永兴路—永兴大道—工农北路—幸余路—
通京大道—江海大道—通富北路—通富南路—振兴西路—裤子港河—长江岸线—
通沙汽渡」围合区域内（不含上述路段），全天24小时禁止各类二、三轮摩托车通行。

几何策略：按路名组拼链并按角点选链——
  西界 越江路/长江北路/永兴路，北界 永兴大道/工农北路/幸余路，
  东界 通富北路/通富南路/振兴西路，东南 裤子港河入江，南界 长江岸线。
  江海大道、通京大道为区内穿越道路，不作边界。
  短断口（越江路南端接岸线、幸余路接永兴大道、通富路拼接）用直线补。

输出：_nt_result.json  {ring, segments, meta}
"""
import json, os, sys, collections

BASE = 'D:/d/workspace/lk/agent/workbuddy/buffer/city_pages'
sys.path.insert(0, os.path.join(BASE, 'src'))
sys.path.insert(0, os.path.join(BASE, 'src/geo'))
import boot  # noqa: F401
import realgeo as R

WAYS = json.load(open(os.path.join(BASE, '_nt_ways.json'), encoding='utf-8'))
RIVER = json.load(open(os.path.join(BASE, '_nt_river2.json'), encoding='utf-8'))
KUZI = json.load(open(os.path.join(BASE, '_nt_kuzi.json'), encoding='utf-8'))
EXCLUDE = ('辅道', '高架', '入口', '匝道', '跨线桥')


def stitch_xy(ways):
    """按端点坐标拼链（不依赖 nodes 字段）。"""
    segs = [[list(p) for p in w['pts']] for w in ways if len(w['pts']) >= 2]
    key = lambda p: (round(p[0], 6), round(p[1], 6))
    ends = collections.defaultdict(list)
    for i, s in enumerate(segs):
        ends[key(s[0])].append(i)
        ends[key(s[-1])].append(i)
    used = [False] * len(segs)
    chains = []
    for i, s in enumerate(segs):
        if used[i]:
            continue
        used[i] = True
        ch = list(s)
        for d in (-1, 1):
            while True:
                end = ch[0] if d == -1 else ch[-1]
                nxt = next((j for j in ends.get(key(end), []) if not used[j]), None)
                if nxt is None:
                    break
                used[nxt] = True
                t = segs[nxt]
                ch = list(t[::-1]) + ch if d == -1 else ch + list(t)
        chains.append(ch)
    return chains


def road_chains(names):
    ss = [w for w in WAYS
          if any(nm in w['name'] for nm in names)
          and not any(k in w['name'] for k in EXCLUDE)]
    return [c for c in stitch_xy(ss) if len(c) >= 3]


def choose_chain(chains, p1, p2):
    """按两端到钉点的距离选链；返回按 p1->p2 定向的点列。"""
    best = None
    for ch in chains:
        for rev in (False, True):
            p = ch[::-1] if rev else ch
            d = R.dist(p[0], p1) + R.dist(p[-1], p2)
            if best is None or d < best[0]:
                best = (d, p)
    d, p = best
    if d > 6000:
        print('  [WARN] chain score %.0fm for %.4f,%.4f -> %.4f,%.4f' % (
            d, p1[0], p1[1], p2[0], p2[1]), flush=True)
    return p


def line(a, b, n=4):
    return [[a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]
            for i in range(n + 1)]


def main():
    # 环角点（西南沿西界向北 → 北界向东 → 东界向南 → 东南入江 → 长江向西）
    A = (32.0181, 120.8042)   # 越江路南端（通沙汽渡）
    B = (32.0478, 120.8081)   # 长江北路/永兴路 北段
    C = (32.0530, 120.8097)   # 永兴大道西端
    D = (32.0655, 120.8813)   # 永兴大道东端
    E = (32.0766, 120.9223)   # 幸余路东端
    F = (32.0957, 120.9241)   # 通富北路北端
    Gp = (31.9286, 120.9082)  # 振兴西路东端/通富南路南端
    Kw = (31.9027, 120.8625)  # 裤子港河入江口

    west = road_chains(['越江路', '长江北路', '永兴路'])
    north = road_chains(['永兴大道', '工农北路', '幸余路'])
    east = road_chains(['通富北路', '通富南路'])
    se = road_chains(['振兴西路'])

    ring = []
    segs_meta = []

    def add(name, chain, p1, p2, gap_ok=False):
        p = choose_chain(chain, p1, p2)
        # 截到钉点：用两段直线分别接首尾（钉点已在真实路上，误差很小）
        st = list(p1)
        if R.dist(p[0], p1) < 1500:
            p = [st] + [list(q) for q in p]
        else:
            p = line(p1, p[0], 3) + [list(q) for q in p]
        if R.dist(p[-1], p2) < 1500:
            p = p + [list(p2)]
        else:
            p = p + line(p[-1], p2, 3)[1:]
        start = len(ring)
        ring.extend(p if not ring else p[1:])
        segs_meta.append({'name': name, 'from': start, 'to': len(ring) - 1})
        print('  %-14s %.2fkm  %.4f,%.4f -> %.4f,%.4f' % (
            name, R.plen(p) / 1000, p[0][0], p[0][1], p[-1][0], p[-1][1]), flush=True)

    # 分段钉：把长段拆成若干子段，逐段选最近链，避免跨段绕远
    P_C2 = (32.0541, 120.8411)   # 永兴大道中段
    P_D = (32.0655, 120.8813)    # 永兴大道东端
    P_NE = (32.0780, 120.8756)   # 工农北路/幸余路
    P_F2 = (32.0419, 120.9252)   # 通富北路中段
    P_F3 = (31.9743, 120.9195)   # 通富路南/北段交界
    P_G2 = (31.9375, 120.9132)   # 通富南路南段

    def add_line(name, p1, p2):
        p = line(p1, p2, 4)
        start = len(ring)
        ring.extend(p if not ring else p[1:])
        segs_meta.append({'name': name, 'from': start, 'to': len(ring) - 1})
        print('  %-14s %.2fkm (直线)' % (name, R.plen(p) / 1000), flush=True)

    add('西界·越江路—永兴路', west, A, B)
    add('西界·永兴路—永兴大道', west, B, C)
    add('北界·永兴大道(西)', north, C, P_C2)
    add('北界·永兴大道(东)', north, P_C2, P_D)
    add_line('北界·工农北路—幸余路', P_D, P_NE)   # 小凹陷段用直线
    add('北界·幸余路东段', north, P_NE, E)
    # 幸余路东端 E(32.0766,120.9223) 即在通富路西侧，直接沿通富路南下；
    # 不再绕到通富北路北端 F，避免尖刺
    add('东界·通富北路(北)', east, E, P_F2)
    add('东界·通富北路(南)', east, P_F2, P_F3)
    add('东界·通富南路', east, P_F3, P_G2)
    add('东界·通富路—振兴西路', east, P_G2, Gp)
    # 东南：振兴西路终点 Gp 直线接到裤子港河中段 (31.9313,120.8984)，
    # 再沿真实河道南下到入江口 Kw
    kz_join = (31.9313, 120.8984)
    add_line('东南·振兴西路—裤子港河', Gp, kz_join)
    # 取第二段河道从 kz_join 起到入江口
    kz_pts = []
    for c in KUZI:
        p = c['pts']
        if R.dist(p[0], kz_join) < 1200 and R.dist(p[-1], Kw) < 1200:
            kz_pts = [list(q) for q in p]
            break
    # 截到 join 点之后
    if kz_pts:
        j = min(range(len(kz_pts)), key=lambda i: R.dist(kz_pts[i], kz_join))
        kz_pts = kz_pts[j:]
        if R.dist(kz_pts[-1], Kw) > 50:
            kz_pts.append(list(Kw))
        start = len(ring)
        ring.extend(kz_pts if not ring else kz_pts[1:])
        segs_meta.append({'name': '东南·裤子港河', 'from': start, 'to': len(ring) - 1})
        print('  东南·裤子港河      %.2fkm' % (R.plen(kz_pts) / 1000), flush=True)
    else:
        add_line('东南·裤子港河(直线)', kz_join, Kw)

    # 长江岸线：从裤子港河入江口沿江向西南到通沙汽渡
    river_pts = None
    for c in RIVER:
        pts = [p for p in c['pts'] if 31.84 <= p[0] <= 32.03 and 120.70 <= p[1] <= 121.0]
        if len(pts) >= 2:
            river_pts = pts
            break
    idx = min(range(len(river_pts)), key=lambda i: R.dist(river_pts[i], Kw))
    # 江点序列 0→15 为自西向东（下游）；裤子港河口 idx≈10，
    # 沿江向西南回通沙汽渡需递减索引到最接近 A 的点
    ia = min(range(len(river_pts)), key=lambda i: R.dist(river_pts[i], A))
    lo, hi = min(idx, ia), max(idx, ia)
    shore = list(reversed(river_pts[lo:hi + 1]))  # Kw -> ... -> A附近
    start = len(ring)
    ring.extend([list(q) for q in shore])
    ring.extend(line(shore[-1], A, n=3)[1:])
    segs_meta.append({'name': '南界·长江岸线', 'from': start, 'to': len(ring) - 1})
    print('  南界·长江岸线   %.2fkm' % (R.plen(shore) / 1000), flush=True)

    if R.dist(ring[0], ring[-1]) > 1:
        ring.append(list(ring[0]))

    # rdp 前按索引生成 segments（用 CGJ-02 坐标给页面）
    raw_segments = []
    for m in segs_meta:
        sp = ring[m['from']:m['to'] + 1]
        if len(sp) < 2:
            continue
        sp_gcj = [R.wgs2gcj(p[0], p[1]) for p in sp]
        raw_segments.append({'name': m['name'],
                             'path': [[round(q[0], 6), round(q[1], 6)] for q in sp_gcj]})

    ring = R.rdp(ring, 0.00005)
    area = R.ring_area_km2(ring)
    ring_gcj = [R.wgs2gcj(p[0], p[1]) for p in ring]
    print('ring %d pts area %.1f km2 perimeter %.1fkm' % (
        len(ring), area, R.plen(ring) / 1000), flush=True)
    ds = [R.dist(ring[i], ring[i + 1]) for i in range(len(ring) - 1)]
    for i in sorted(range(len(ds)), key=lambda i: -ds[i])[:6]:
        print('  jump %4.0fm at %3d: %.4f,%.4f -> %.4f,%.4f' % (
            ds[i], i, ring[i][0], ring[i][1], ring[i + 1][0], ring[i + 1][1]), flush=True)

    json.dump({'ring': [[round(p[0], 6), round(p[1], 6)] for p in ring_gcj],
               'segments': raw_segments,
               'meta': {'points': len(ring), 'area_km2': round(area, 1),
                        'mode': 'road', 'method': 'road-chain+river-mouth+coastline',
                        'source': 'OpenStreetMap (ODbL)'}},
              open(os.path.join(BASE, '_nt_result.json'), 'w', encoding='utf-8'),
              ensure_ascii=False)
    print('-> _nt_result.json', flush=True)


if __name__ == '__main__':
    main()
