# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""把串好的北界链画在区界底图上，看整体走向。"""
import json
import sys

from PIL import Image, ImageDraw, ImageFont

import realgeo as R


def main():
    d = json.load(open('_gz_chain.json', encoding='utf-8'))
    chain, J, roads = d['chain'], d['junctions'], d['roads']
    polys = json.load(open('_polys_广州.json', encoding='utf-8'))

    ll = [p for v in polys.values() for p in v] + chain
    s = min(p[0] for p in ll) - .01
    n = max(p[0] for p in ll) + .01
    w = min(p[1] for p in ll) - .01
    e = max(p[1] for p in ll) + .01

    W = 1700
    scale = W / (e - w)
    H = int((n - s) * scale) + 20
    img = Image.new('RGB', (W, H), 'white')
    dr = ImageDraw.Draw(img)

    def px(p):
        return ((p[1] - w) * scale, (n - p[0]) * scale + 10)

    for k, ring in polys.items():
        dr.line([px(p) for p in ring] + [px(ring[0])], fill='#cfcfcf', width=2)
    try:
        f = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 15)
        fb = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 18)
    except Exception:
        f = fb = ImageFont.load_default()

    for k, ring in polys.items():
        c = [sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)]
        dr.text(px(c), k, fill='#aaaaaa', font=f)

    dr.line([px(p) for p in chain], fill='#e60023', width=4)
    for i, j in enumerate(J):
        x, y = px(j)
        dr.ellipse([x - 5, y - 5, x + 5, y + 5], fill='#0055ff', outline='white')
        if 0 < i < len(J) - 1:
            dr.text((x + 6, y - 6), str(i), fill='#0055ff', font=f)

    # 每段中点上标段长
    idx = 0
    for r in roads:
        mid = chain[min(idx + r['len_m'] // 30, len(chain) - 1)]
        idx += max(1, r['len_m'] // 30)
        x, y = px(mid)
        dr.text((x, y - 14), '%dk' % (r['len_m'] / 1000.0), fill='#333333', font=f)

    img.save('_gz_chainview.png')
    print('saved _gz_chainview.png', img.size)


if __name__ == '__main__':
    main()
