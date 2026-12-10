# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""广州：逐段核对通告道路名 -> OSM 实际 way 的对应关系。

输出每段：OSM 命中的名字、way 数、链数、各链首末坐标与长度，
以及与上一段末端的最近距离（判断能否直接接上）。
"""
import json
import sys
from collections import Counter

import realgeo as R

CHAIN = ['北环高速公路', '增槎路', '西槎路', '石潭路', '大冈街', '黄石西路', '黄石东路',
         '白云大道北', '同泰路', '同和路', '同宝路', '沙太路', '中成路', '中元路',
         '天源路', '广汕路', '开创大道', '广深高速公路']


def fmt(p):
    return '%.5f,%.5f' % (p[0], p[1])


def main():
    ways = json.load(open('_gz_ways3.json', encoding='utf-8'))
    print('总 way 数', len(ways))
    names = Counter(w['name'] for w in ways)
    print('唯一名', len(names))
    print()

    prev_tail = None
    rows = []
    for i, road in enumerate(CHAIN, 1):
        core, suf = R.core_of(road)
        hit = [w for w in ways if R.ways_match(w['name'], core)]
        nm_cnt = Counter(w['name'] for w in hit)
        chains = R.road_chains(ways, road)
        alias = R.ALIAS_USED.get(road)
        print('=' * 78)
        print('[%02d] %s   core=%s' % (i, road, core), ('alias->%s' % alias) if alias else '')
        if not hit:
            print('    !! OSM 无任何命中')
            rows.append({'i': i, 'road': road, 'hit': 0, 'chain': 0})
            continue
        print('    命中 way %d 条，名字: %s' % (
            len(hit), ' | '.join('%s(%d)' % (k, v) for k, v in nm_cnt.most_common())))
        allpts = [p for w in hit for p in w['pts']]
        if allpts:
            print('    命中范围 lat %.4f~%.4f  lon %.4f~%.4f' % (
                min(p[0] for p in allpts), max(p[0] for p in allpts),
                min(p[1] for p in allpts), max(p[1] for p in allpts)))
        if not chains:
            print('    !! 无链')
            rows.append({'i': i, 'road': road, 'hit': len(hit), 'chain': 0})
            continue
        for j, c in enumerate(chains[:4]):
            ln = R.plen(c['pts'])
            print('    chain%d len=%.0fm  %s -> %s' % (
                j, ln, fmt(c['pts'][0]), fmt(c['pts'][-1])))
        if prev_tail is not None:
            best = min(min(R.dist(prev_tail, c['pts'][0]), R.dist(prev_tail, c['pts'][-1]))
                       for c in chains)
            print('    与上一段末端距离 %.0fm' % best)
        # 取最长链作为本段代表
        c0 = chains[0]
        prev_tail = c0['pts'][-1]
        rows.append({'i': i, 'road': road, 'hit': len(hit), 'chain': len(chains),
                     'len': round(R.plen(c0['pts'])),
                     'a': c0['pts'][0], 'b': c0['pts'][-1], 'names': dict(nm_cnt)})
    json.dump(rows, open('_gz_segcheck.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n写出 _gz_segcheck.json')


if __name__ == '__main__':
    main()
