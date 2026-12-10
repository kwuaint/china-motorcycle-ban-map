# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""把某城的真实边界结果画成 PNG，用于人工目检。"""
import json, os, sys, glob
from PIL import Image, ImageDraw

BASE = _boot.ROOT
sys.path.insert(0, BASE)


def draw(city, out_png=None):
    results = json.load(open(os.path.join(BASE, 'real_results.json'), encoding='utf-8'))
    rec = results.get(city)
    if not rec or not rec.get('ok'):
        print('no ok result for', city)
        return None
    ring = rec['ring']
    segs = rec.get('segments', [])

    # 找该城 OSM 缓存用于画底图
    import realgeo as R
    from cities_geo import bbox
    cities = {}
    for f in glob.glob(os.path.join(BASE, 'data', 'g*.json')):
        for c in json.load(open(f, encoding='utf-8')):
            cities[c['city']] = c
    ways = R.fetch_city_ways(city, bbox(city), cities[city]['roads'])

    # 边界为 GCJ-02，路网是 WGS-84，画图时统一到 WGS 近似（视觉误差 <1px 量级可接受）
    ys = [p[0] for p in ring] + [p[0] for w in ways for p in w['pts']]
    xs = [p[1] for p in ring] + [p[1] for w in ways for p in w['pts']]
    y0, y1, x0, x1 = min(ys), max(ys), min(xs), max(xs)
    pad = 0.006
    y0, y1, x0, x1 = y0 - pad, y1 + pad, x0 - pad, x1 + pad
    W, H = 1100, 950
    xy = lambda p: (int((p[1] - x0) / (x1 - x0) * W), int((y1 - p[0]) / (y1 - y0) * H))

    img = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(img)
    for w in ways:
        pts = [xy(p) for p in w['pts']]
        if len(pts) > 1:
            d.line(pts, fill=(226, 226, 226), width=1)
    for s in segs:
        pts = [xy(p) for p in s['path']]
        if len(pts) > 1:
            d.line(pts, fill=(120, 180, 255), width=2)
    d.line([xy(p) for p in ring], fill=(214, 0, 110), width=3)
    out_png = out_png or os.path.join(BASE, '_real_%s.png' % city)
    img.save(out_png)
    print('saved', out_png, 'ring pts', len(ring), 'area', rec['meta'].get('area_km2'))
    return out_png


if __name__ == '__main__':
    for c in sys.argv[1:]:
        draw(c)
