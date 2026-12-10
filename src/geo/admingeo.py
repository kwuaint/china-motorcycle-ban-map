# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""行政区边界几何：从 OSM 取 admin_level=6 的 relation，拼成多边形环。

不依赖 shapely：多区并集用「网格掩膜 + 点在内判定」实现，轮廓另行追踪。
"""
import json
import math
import os
import time
import urllib.parse
import urllib.request
from collections import defaultdict

MIRROR = "https://maps.mail.ru/osm/tools/overpass/api/interpreter"
CACHE = os.path.join(_boot.CACHE_DIR, 'admin')


def overpass(q, timeout=300, tries=3):
    last = None
    for i in range(tries):
        try:
            url = MIRROR + "?" + urllib.parse.urlencode({'data': q})
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            raw = urllib.request.urlopen(req, timeout=timeout).read()
            return json.loads(raw)
        except Exception as e:
            last = e
            time.sleep(4 + i * 6)
    raise last


def fetch_relations(names, bbox):
    """返回 [{id, name, admin_level, members:[{type,ref,role}]}]"""
    s, w, n, e = bbox
    pat = '|'.join(names)
    q = ('[out:json][timeout:240];'
         'rel["boundary"="administrative"]["name"~"^(%s)$"](%s,%s,%s,%s);'
         'out body;' % (pat, s, w, n, e))
    d = overpass(q)
    out = []
    for el in d.get('elements', []):
        t = el.get('tags') or {}
        out.append({'id': el['id'], 'name': t.get('name'),
                    'admin_level': t.get('admin_level'),
                    'members': el.get('members') or []})
    return out


def fetch_rel_geoms(rel_ids, chunk=3):
    """取每个 relation 成员 way 的几何：{rel_id: [{ref, role, pts}]}"""
    res = {}
    for i in range(0, len(rel_ids), chunk):
        part = rel_ids[i:i + chunk]
        q = ('[out:json][timeout:280];' + ''.join('rel(%d);' % r for r in part) +
             'out body;>;out skel qt;')
        # 上面这种写法拿不到 way 几何，改用 way(r) + out geom
        q = ('[out:json][timeout:280];' +
             '('.join([''] + ['rel(%d);' % r for r in part]) + ');' if False else
             '[out:json][timeout:280];' + ''.join('rel(%d);' % r for r in part) +
             'way(r);out geom;')
        d = overpass(q)
        ways = {}
        for el in d.get('elements', []):
            if el.get('type') != 'way':
                continue
            g = el.get('geometry') or []
            if len(g) < 2:
                continue
            ways[el['id']] = [[p['lat'], p['lon']] for p in g]
        # 需要按 relation 的 member 顺序归属，这里分 rel 单独补一次成员表
        res['_ways_%d' % part[0]] = ways
        time.sleep(1.0)
    return res


def relation_ways(rel_id):
    """单个 relation 的边界 way：[(ref, role, pts)]，带缓存"""
    os.makedirs(CACHE, exist_ok=True)
    cp = os.path.join(CACHE, 'rel_%d.json' % rel_id)
    if os.path.exists(cp):
        try:
            d = json.load(open(cp, encoding='utf-8'))
            if d:
                return d
        except Exception:
            pass
    q = '[out:json][timeout:280];rel(%d);way(r);out geom;' % rel_id
    d = overpass(q)
    ways = []
    for el in d.get('elements', []):
        g = el.get('geometry') or []
        if len(g) < 2:
            continue
        ways.append({'ref': el['id'],
                     'pts': [[p['lat'], p['lon']] for p in g]})
    if ways:
        json.dump(ways, open(cp, 'w', encoding='utf-8'), ensure_ascii=False)
    return ways


def ring_from_ways(ways, tol=1e-7):
    """把 way 点列按端点相接拼成闭环，返回点列（首尾相同）"""
    segs = [(w['pts'][0], w['pts'][-1], w['pts']) for w in ways if len(w['pts']) >= 2]
    if not segs:
        return []
    # 用四舍五入坐标当端点键
    def key(p):
        return (round(p[0], 7), round(p[1], 7))

    ring = list(segs[0][2])
    remain = segs[1:]
    guard = 0
    while remain and guard < 20000:
        guard += 1
        head, tail = key(ring[0]), key(ring[-1])
        hit = None
        for i, (a, b, pts) in enumerate(remain):
            ka, kb = key(a), key(b)
            if ka == tail:
                hit = (i, pts, False)
                break
            if kb == tail:
                hit = (i, list(reversed(pts)), False)
                break
            if ka == head:
                hit = (i, pts, True)
                break
            if kb == head:
                hit = (i, list(reversed(pts)), True)
                break
        if hit is None:
            break
        i, pts, at_head = hit
        remain.pop(i)
        if at_head:
            ring = list(reversed(pts)) + ring
        else:
            ring = ring + pts
        if key(ring[0]) == key(ring[-1]):
            return ring
    return ring if len(ring) > 3 and key(ring[0]) == key(ring[-1]) else []


def point_in_ring(pt, ring):
    y, x = pt
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        yi, xi = ring[i]
        yj, xj = ring[j]
        if (xi > x) != (xj > x):
            yy = (yj - yi) * (x - xi) / (xj - xi + 1e-18) + yi
            if y < yy:
                inside = not inside
        j = i
    return inside


def district_poly(name, bbox):
    """取单个区，返回环点列（最大环）"""
    rels = fetch_relations([name], bbox)
    if not rels:
        return None, '未找到 relation'
    rel = rels[0]
    ways = relation_ways(rel['id'])
    if not ways:
        return None, '无边界 way'
    ring = ring_from_ways(ways)
    if not ring:
        return None, '拼环失败（%d 段）' % len(ways)
    return ring, None


def multipoly_rings(names, bbox):
    """批量取多个区，返回 {name: ring} 与失败原因"""
    rels = fetch_relations(names, bbox)
    found = {r['name']: r for r in rels}
    out, errs = {}, {}
    for nm in names:
        if nm not in found:
            errs[nm] = '未找到 relation'
            continue
        ways = relation_ways(found[nm]['id'])
        ring = ring_from_ways(ways)
        if not ring:
            errs[nm] = '拼环失败（%d 段）' % len(ways)
        else:
            out[nm] = ring
    return out, errs
