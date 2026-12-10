# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""逐区抓行政区边界（带重试），结果写 _polys_<city>.json"""
import json
import sys
import time

import admingeo as A
from cities_geo import bbox

CITY = {
    '广州': ['越秀区', '荔湾区', '海珠区', '天河区', '白云区', '黄埔区'],
    '上海': ['黄浦区', '徐汇区', '长宁区', '静安区', '普陀区', '虹口区', '杨浦区'],
    '深圳': ['福田区', '罗湖区', '南山区', '盐田区', '宝安区', '龙岗区',
             '龙华区', '坪山区', '光明区', '大鹏新区'],
    '大连': ['中山区', '西岗区', '沙河口区', '甘井子区'],
}


def get(city, names):
    bb = bbox(city)
    rels = A.fetch_relations(names, bb)
    ids = {r['name']: r['id'] for r in rels}
    out = {}
    for nm in names:
        if nm not in ids:
            print('  %-6s MISSING relation' % nm, flush=True)
            continue
        rid = ids[nm]
        for t in range(8):
            try:
                ways = A.relation_ways(rid)
                ring = A.ring_from_ways(ways)
                if ring:
                    out[nm] = ring
                    print('  %-6s ok pts=%d (%d ways)' % (nm, len(ring), len(ways)), flush=True)
                else:
                    print('  %-6s 拼环失败 %d ways' % (nm, len(ways)), flush=True)
                break
            except Exception as e:
                print('  %-6s try%d %s: %s' % (nm, t, type(e).__name__, str(e)[:60]), flush=True)
                time.sleep(8 + t * 8)
    return out


if __name__ == '__main__':
    city = sys.argv[1]
    names = CITY[city]
    res = get(city, names)
    json.dump(res, open('_polys_%s.json' % city, 'w', encoding='utf-8'), ensure_ascii=False)
    print('saved', len(res), 'of', len(names), flush=True)
