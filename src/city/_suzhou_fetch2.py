# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""苏州：补齐剩余 bbox 块（504 的块用更严等级 / 更小 bbox）。"""
import json, os, sys, time, urllib.parse, urllib.request

BASE = _boot.ROOT
OUT = os.path.join(BASE, '_suzhou_net.json')
EP = 'https://maps.mail.ru/osm/tools/overpass/api/interpreter'
HW_FULL = '^(motorway|trunk|primary|secondary|tertiary|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link)$'
HW_STRICT = '^(motorway|trunk|primary|secondary)$'

BLOCKS = {
    '01a': (31.15, 120.58, 31.20, 120.70, HW_STRICT),
    '01b': (31.20, 120.58, 31.25, 120.70, HW_STRICT),
    '12':  (31.25, 120.70, 31.35, 120.83, HW_FULL),
    '20':  (31.35, 120.46, 31.45, 120.58, HW_FULL),
    '21':  (31.35, 120.58, 31.45, 120.70, HW_STRICT),
    '21a': (31.35, 120.58, 31.40, 120.70, HW_STRICT),
    '21b': (31.40, 120.58, 31.45, 120.70, HW_STRICT),
    '22':  (31.35, 120.70, 31.45, 120.83, HW_FULL),
}


def get(q, timeout=150):
    url = EP + '?' + urllib.parse.urlencode({'data': q})
    req = urllib.request.Request(url, headers={'User-Agent': 'WorkBuddy/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode('utf-8'))


def main():
    allw = {e['id']: e for e in json.load(open(OUT, encoding='utf-8'))}
    for key in sys.argv[1:]:
        s, w, n, e, hw = BLOCKS[key]
        q = ('[out:json][timeout:120];way["highway"~"%s"](%.4f,%.4f,%.4f,%.4f);out geom;' % (hw, s, w, n, e))
        try:
            d = get(q)
            els = d.get('elements', [])
            print('%s ways=%d' % (key, len(els)), flush=True)
            for el in els:
                g = el.get('geometry') or []
                nd = el.get('nodes') or []
                if len(g) < 2 or len(nd) != len(g):
                    continue
                t = el.get('tags') or {}
                allw[el['id']] = {'id': el['id'], 'name': t.get('name', ''),
                                  'highway': t.get('highway', ''), 'nodes': nd,
                                  'pts': [[p['lat'], p['lon']] for p in g]}
        except Exception as ex:
            print('%s FAILED %s' % (key, ex), flush=True)
        json.dump(list(allw.values()), open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
        time.sleep(1.0)
    print('total', len(allw), flush=True)


if __name__ == '__main__':
    main()
