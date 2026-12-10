# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""广州：六区并集 ∩ 北界道路链以南 -> 真实禁摩面。

北界由 gz_chain2.py 逐段核对生成（_gz_chain.json）；
其余三面（东=黄埔/增城，南=海珠黄埔/番禺，西=荔湾白云/佛山）直接用行政区界。
"""
import json

import areageo as AG
import realgeo as R

SIX = ['越秀区', '荔湾区', '海珠区', '天河区', '白云区', '黄埔区']
SEED = [23.1285, 113.2644]


def clip_polygon(chain, lat_south=22.80, lon_pad=0.22):
    """链 + 东延 + 南闭合 + 西延 -> 只保留链以南的大多边形"""
    if len(chain) < 4:
        return None
    east = [chain[-1][0], chain[-1][1] + lon_pad]
    west = [chain[0][0], chain[0][1] - lon_pad]
    poly = list(chain) + [east, [lat_south, east[1]], [lat_south, west[1]], west]
    return poly


def chain_ways(chain, roads, split_at):
    """把链按每个路段的起止下标切成若干 way，名字用通告路名，供吸附用"""
    ways = []
    idx = [0]
    for r in roads:
        idx.append(idx[-1] + max(1, int(r['len_m'] / 30)))
    # 更稳妥：按链点比例切
    total = sum(r['len_m'] for r in roads) or 1
    idx = [0]
    acc = 0
    for r in roads:
        acc += r['len_m']
        idx.append(min(len(chain) - 1, int(round(acc / total * (len(chain) - 1)))))
    idx[-1] = len(chain) - 1
    for k, r in enumerate(roads):
        a, b = idx[k], idx[k + 1]
        pts = chain[a:b + 1]
        if len(pts) < 2:
            continue
        ways.append({
            'pts': pts,
            'nodes': [(round(p[0], 7), round(p[1], 7)) for p in pts],
            'name': r['road'],
        })
    return ways


def main():
    d = json.load(open('_gz_chain.json', encoding='utf-8'))
    chain, roads = d['chain'], d['roads']
    polys = json.load(open('_polys_广州.json', encoding='utf-8'))
    plist = [polys[n] for n in SIX if n in polys]
    print('区界 %d 个: %s' % (len(plist), [n for n in SIX if n in polys]))

    clip = clip_polygon(chain)
    cw = chain_ways(chain, roads, None)
    print('链 %.1fkm，切% d 段 way' % (R.plen(chain) / 1000.0, len(cw)))

    res, err = AG.build_area('广州', plist, road_ways=cw, seed=SEED,
                             cell_m=60, clip_poly=clip, wall_r=1)
    if err:
        print('FAIL', err)
        return
    print('meta', json.dumps(res['meta'], ensure_ascii=False))
    json.dump(res, open('_gz_area.json', 'w', encoding='utf-8'), ensure_ascii=False)
    ys = [p[0] for p in res['ring']]
    xs = [p[1] for p in res['ring']]
    print('bbox lat %.4f~%.4f lon %.4f~%.4f' % (min(ys), max(ys), min(xs), max(xs)))


if __name__ == '__main__':
    main()
