# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""广州通告 18 段道路：把 OSM 命中链画成一张图，肉眼逐段核对。"""
import json

from PIL import Image, ImageDraw, ImageFont

import realgeo as R

MAP = [
    ('北环高速公路', ['广州环城高速']),
    ('增槎路', ['增槎路']),
    ('西槎路', ['西槎路']),
    ('石潭路', ['石潭西路', '石潭路', '潭村石潭西路']),
    ('大冈街', ['大冈街', '大冈西街', '大冈东街', '大冈中街', '大冈横街']),
    ('黄石西路', ['黄石西路']),
    ('黄石东路', ['黄石东路']),
    ('白云大道北', ['白云大道北']),
    ('同泰路', ['同泰路']),
    ('同和路', ['广州大道北']),
    ('同宝路', ['同宝路']),
    ('沙太路', ['沙太北路', '沙太中路', '沙太南路']),
    ('中成路', ['中成路']),
    ('中元路', ['元岗路']),
    ('天源路', ['天源路']),
    ('广汕路', ['广汕公路', '广汕一路', '广汕二路']),
    ('开创大道', ['开创大道']),
    ('广深高速公路', ['京港澳高速', '京港澳高速（京珠高速）', '广深大道西']),
]

COLORS = ['#e6194b', '#3cb44b', '#ff8c00', '#4363d8', '#911eb4', '#00a3a3',
          '#f032e6', '#808000', '#000075', '#9a6324', '#800000', '#20b2aa',
          '#b8860b', '#000000', '#ff1493', '#2f4f4f', '#8b0000', '#006400']


def main():
    ways = json.load(open('_gz_ways3.json', encoding='utf-8'))
    polys = json.load(open('_polys_广州.json', encoding='utf-8'))

    ll = [p for v in polys.values() for p in v]
    lat0, lat1 = min(p[0] for p in ll), max(p[0] for p in ll)
    lon0, lon1 = min(p[1] for p in ll), max(p[1] for p in ll)
    print('district bbox', lat0, lat1, lon0, lon1)

    W = 1800
    scale = W / (lon1 - lon0)
    H = int((lat1 - lat0) * scale * 1.0) + 40
    img = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(img)

    def px(p):
        return ((p[1] - lon0) * scale, (lat1 - p[0]) * scale * 1.0 + 20)

    # 区界
    for name, ring in polys.items():
        d.line([px(p) for p in ring] + [px(ring[0])], fill='#c8c8c8', width=2)

    try:
        font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 22)
        fs = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 16)
    except Exception:
        font = fs = ImageFont.load_default()

    for name, ring in polys.items():
        c = [sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)]
        d.text(px(c), name, fill='#999999', font=fs)

    legend = []
    for i, (road, names) in enumerate(MAP):
        sel = [w for w in ways if w['name'] in names]
        if not sel:
            legend.append((i + 1, road, 0, 0, COLORS[i]))
            continue
        chains = R.stitch(sel)
        col = COLORS[i]
        for c in chains:
            if R.plen(c['pts']) < 120:
                continue
            d.line([px(p) for p in c['pts']], fill=col, width=5)
        longest = chains[0]
        mid = longest['pts'][len(longest['pts']) // 2]
        x, y = px(mid)
        d.rectangle([x - 3, y - 3, x + 24, y + 24], fill='white', outline=col, width=2)
        d.text((x + 2, y + 1), str(i + 1), fill=col, font=font)
        legend.append((i + 1, road, len(sel), round(R.plen(longest['pts'])), col))

    # 图例
    lx, ly = 10, H - 26 * len(legend) - 10
    d.rectangle([lx - 6, ly - 6, lx + 420, H - 6], fill='white', outline='#cccccc')
    for k, (n, road, cnt, ln, col) in enumerate(legend):
        yy = ly + 26 * k
        d.line([lx, yy + 10, lx + 28, yy + 10], fill=col, width=6)
        d.text((lx + 34, yy), '%02d %s  way%d %dm' % (n, road, cnt, ln), fill='#333333', font=fs)

    img.save('_gz_check.png')
    print('saved _gz_check.png', img.size)
    for n, road, cnt, ln, col in legend:
        print('%02d %-8s way=%-4d longest=%dm' % (n, road, cnt, ln))


if __name__ == '__main__':
    main()
