# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""苏州中心城区禁摩合围：诊断各段道路链与相邻交点。"""
import json, os, sys, collections
sys.path.insert(0, _boot.SRC)
import realgeo as R
import gz_chain2 as G

BASE = _boot.ROOT
WAYS = json.load(open(os.path.join(BASE, '_suzhou_all.json'), encoding='utf-8'))

# 通告顺序 -> OSM 现名清单（老地名已按现名对应）
ROADS = [
    ('312国道(北)', ['312国道']),
    ('阳澄路', ['阳澄湖大道', '阳澄环路', '阳澄湖东路', '阳澄湖西路', '阳澄湖中路']),
    ('星华街', ['星华街']),
    ('新机场路', ['苏虹东路', '苏虹中路', '苏虹西路']),
    ('星塘街', ['星塘街']),
    ('东方大道', ['东方大道']),
    ('吴东路', ['吴东路', '吴东快速路']),
    ('东吴南路', ['东吴南路']),
    ('越湖路', ['越湖路', '吴中大道', '吴中大道快速路']),
    ('木东公路', ['木东公路', '木东线']),
    ('金枫路', ['金枫路', '金枫南路', '金枫北路']),
    ('泰山路', ['泰山路']),
    ('长江路', ['长江路', '长江东路']),
    ('312国道(西)', ['312国道']),
    ('苏虞张一级公路', ['苏虞张公路连接线', '苏虞张公路']),
    ('太阳路', ['太阳路']),
]


def main():
    print('ways', len(WAYS))
    cands = []
    for nm, names in ROADS:
        cs = G.chains_of(WAYS, names, min_len=200.0)
        cs.sort(key=lambda c: R.plen(c['pts']), reverse=True)
        cands.append((nm, names, cs))
        print('\n%-16s chains=%d' % (nm, len(cs)))
        for c in cs[:6]:
            p = c['pts']
            print('   n=%3d %5.1fkm  (%.4f,%.4f) -> (%.4f,%.4f)' % (
                len(p), R.plen(p) / 1000, p[0][0], p[0][1], p[-1][0], p[-1][1]))
    json.dump([[{'pts': c['pts'], 'name': c.get('name', '')} for c in cs] for _, _, cs in cands],
              open(os.path.join(BASE, '_suzhou_chains.json'), 'w', encoding='utf-8'), ensure_ascii=False)


if __name__ == '__main__':
    main()
