#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
xz_final.py —— 徐州市摩托车禁行区真实边界构建。

依据：徐州市公安局交通警察支队《关于市区部分路段限制摩托车通行的通告》
（2022-11-17 发布，2022-11-22 施行）第一条：
「三环路以内主城区道路全天禁止外地号牌（含铜山区、贾汪区）二轮摩托车
（含二轮轻便摩托车）通行。」第二条另禁新城区（迎宾大道、汉源大道和
古黄河范围内），同属外地号牌二轮摩托；第三条为 40 条本地全天禁行路段。
另据 2025 年《徐州市主城区高架快速路禁限行提示》，摩托车全天全路段
禁止在主城区高架快速路通行（线状，不作为面状边界）。

本图绘制「三环路以内主城区」这一面状范围：东、西、南、北三环高架快速路
构成的闭合环。三环在互通立交处上下行分离，按对向车道链切片接续，
角点沿真实路网，未做形状拟合。

输出：_xz_result.json  {ring, segments, meta}
"""
import json, os, sys

BASE = 'D:/d/workspace/lk/agent/workbuddy/buffer/city_pages'
sys.path.insert(0, os.path.join(BASE, 'src'))
sys.path.insert(0, os.path.join(BASE, 'src/geo'))
import boot  # noqa: F401
import realgeo as R

WAYS = json.load(open(os.path.join(BASE, '_xz_ways.json'), encoding='utf-8'))


def chains_of(name):
    ws = [w for w in WAYS if w['name'] == name]
    return sorted(R.merge_continuations(R.stitch(ws)),
                  key=lambda c: -R.plen(c['pts']))


def line(a, b, n=3):
    return [[a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]
            for i in range(n + 1)]


def cut(ch, p1, p2):
    seg, length, snap = R.slice_chain({'pts': ch['pts']}, p1, p2)
    return seg


def main():
    north = chains_of('北三环快速路')
    east = chains_of('东三环快速路')
    south = chains_of('南三环快速路')
    west = chains_of('西三环快速路')

    # 关键钉点（WGS84），四角均在真实道路上，snap 3~19 m
    A = (34.3111, 117.1173)    # 西北：北三环×西三环
    Mn = (34.3275, 117.2248)   # 北三环东端中途（换道点）
    Bn = (34.3280, 117.2322)   # 东北：北三环对向链终点
    Be = (34.3282, 117.2320)   # 东北：东三环北端
    Me = (34.2333, 117.2190)   # 东三环南端中途（换道点）
    Ce = (34.2155, 117.2120)   # 东南：东三环对向链终点
    Cs = (34.2155, 117.2113)   # 东南：南三环东端
    Ds = (34.2459, 117.1208)   # 西南：南三环西端
    Dw = (34.2455, 117.1206)   # 西南：西三环南端

    ring = []
    pieces = []  # (name, [WGS84 pts])

    def add(name, pts):
        nonlocal ring
        if not ring:
            ring = [[p[0], p[1]] for p in pts]
        else:
            ring.extend([[p[0], p[1]] for p in pts[1:]])
        pieces.append((name, [list(p) for p in pts]))

    # 顺时针：西北 → 北 → 东北 → 东 → 东南 → 南 → 西南 → 西 → 西北
    add('北界·北三环快速路(西)', cut(north[0], A, Mn))
    add('北界·北三环快速路(东)', cut(north[2], Mn, Bn))
    add('东北·立交换道', line(Bn, Be, 2))
    add('东界·东三环快速路(北)', cut(east[0], Be, Me))
    add('东界·东三环快速路(南)', cut(east[1], Me, Ce))
    add('东南·立交换道', line(Ce, Cs, 2))
    add('南界·南三环快速路', cut(south[0], Cs, Ds))
    add('西南·立交换道', line(Ds, Dw, 2))
    add('西界·西三环快速路', cut(west[0], Dw, A))

    if R.dist(ring[0], ring[-1]) > 1:
        ring.append(list(ring[0]))

    area = R.ring_area_km2(ring)
    perim = R.plen(ring) / 1000

    def conv(path):
        out = []
        for p in path:
            lng, lat = R.wgs2gcj(p[1], p[0])
            q = [round(lat, 6), round(lng, 6)]
            if not out or R.dist(out[-1], q) > 0.5:
                out.append(q)
        return out

    ring_g = conv(R.rdp(ring, 0.00005))
    segs_g = []
    for name, pts in pieces:
        p = conv(R.rdp(pts, 0.00005)) if len(pts) > 3 else conv(pts)
        if len(p) >= 2:
            segs_g.append({'name': name, 'path': p})

    meta = {
        'mode': 'road',
        'method': 'ring-road-chain+half-lane-cut',
        'source': 'OpenStreetMap (ODbL)',
        'points': len(ring_g),
        'area_km2': round(area, 1),
        'perimeter_km': round(perim, 1),
    }
    out = os.path.join(BASE, '_xz_result.json')
    json.dump({'ring': ring_g, 'segments': segs_g, 'meta': meta},
              open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    print('ring %d pts area %.1f km2 perimeter %.1f km -> _xz_result.json'
          % (len(ring_g), area, perim), flush=True)
    for s in segs_g:
        print('  %-22s pts=%d' % (s['name'], len(s['path'])), flush=True)


if __name__ == '__main__':
    main()
