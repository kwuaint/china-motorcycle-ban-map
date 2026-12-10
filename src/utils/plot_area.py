# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""画出广州最终禁摩面（红填充）+ 六区区界 + 北界链，供人工确认。"""
import json

from PIL import Image, ImageDraw, ImageFont

import realgeo as R


def main():
    res = json.load(open('_gz_area.json', encoding='utf-8'))
    ring = res['ring']
    polys = json.load(open('_polys_广州.json', encoding='utf-8'))
    ch = json.load(open('_gz_chain.json', encoding='utf-8'))

    s, w, n, e = 23.02, 113.13, 23.26, 113.62
    W = 1650
    sc = W / (e - w)
    H = int((n - s) * sc) + 20
    img = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(img)

    def px(p):
        return ((p[1] - w) * sc, (n - p[0]) * sc + 10)

    for k, rr in polys.items():
        d.line([px(p) for p in rr] + [px(rr[0])], fill='#c9c9c9', width=2)
    try:
        f = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 15)
    except Exception:
        f = ImageFont.load_default()
    for k, rr in polys.items():
        c = [sum(p[0] for p in rr) / len(rr), sum(p[1] for p in rr) / len(rr)]
        d.text(px(c), k, fill='#999999', font=f)

    d.polygon([px(p) for p in ring], fill='#ffd9d9', outline='#d00000')
    d.line([px(p) for p in ch['chain']], fill='#0055ff', width=3)

    for i, j in enumerate(ch['junctions']):
        x, y = px(j)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill='#0055ff')
        if 0 < i < len(ch['junctions']) - 1:
            d.text((x + 5, y - 5), str(i), fill='#0055ff', font=f)

    d.text((10, 10), 'area %.1f km2  points %d' % (
        res['meta']['area_km2'], res['meta']['points']), fill='#333333', font=f)
    img.save('_gz_area.png')
    print('saved _gz_area.png', img.size)


if __name__ == '__main__':
    main()
