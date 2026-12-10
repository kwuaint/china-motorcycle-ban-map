# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""苏州：分块抓 OSM 主干路网（不带 name 过滤），供锚点寻路与逐段求交。"""
import json, os, sys, time, urllib.parse, urllib.request

BASE = _boot.ROOT
EP = 'https://maps.mail.ru/osm/tools/overpass/api/interpreter'
HW = '^(motorway|trunk|primary|secondary|tertiary|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link)$'

LAT = [(31.15, 31.25), (31.25, 31.35), (31.35, 31.45)]
LNG = [(120.46, 120.58), (120.58, 120.70), (120.70, 120.83)]


def get(q, timeout=150):
    url = EP + '?' + urllib.parse.urlencode({'data': q})
    req = urllib.request.Request(url, headers={'User-Agent': 'WorkBuddy/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode('utf-8'))


def main():
    out = os.path.join(BASE, '_suzhou_net.json')
    allw = {}
    if os.path.exists(out):
        allw = {e['id']: e for e in json.load(open(out, encoding='utf-8'))}
    only = sys.argv[1:]
    for i, (s, n) in enumerate(LAT):
        for j, (w, e) in enumerate(LNG):
            key = '%d%d' % (i, j)
            if only and key not in only:
                continue
            q = ('[out:json][timeout:120];way["highway"~"%s"](%.4f,%.4f,%.4f,%.4f);out geom;' % (HW, s, w, n, e))
            try:
                d = get(q)
                els = d.get('elements', [])
                print('block %s %s ways=%d' % (key, (s, w, n, e), len(els)), flush=True)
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
                print('block %s FAILED %s' % (key, ex), flush=True)
            time.sleep(1.0)
        json.dump(list(allw.values()), open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    print('total unique ways', len(allw), flush=True)


if __name__ == '__main__':
    main()
