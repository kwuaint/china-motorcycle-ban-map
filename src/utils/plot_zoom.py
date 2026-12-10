# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""局部放大核对：给定 bbox，画这一带的通告道路链 + 所有具名路，标名字。"""
import json
import sys

from PIL import Image, ImageDraw, ImageFont

import realgeo as R

FULL = [
    ('01北环', ['广州环城高速']),
    ('02增槎', ['增槎路']),
    ('03西槎', ['西槎路']),
    ('04石潭', ['石潭西路', '石潭路', '潭村石潭西路', '石潭南路']),
    ('05大冈街', ['大冈街', '大冈西街', '大冈东街', '大冈中街', '大冈横街']),
    ('06黄石西', ['黄石西路']),
    ('07黄石东', ['黄石东路']),
    ('08白云大道北', ['白云大道北']),
    ('09同泰', ['同泰路']),
    ('10同和', ['广州大道北']),
    ('11同宝', ['同宝路']),
    ('12沙太', ['沙太北路', '沙太中路', '沙太南路']),
    ('13中成', ['中成路']),
    ('14中元', ['元岗路']),
    ('15天源', ['天源路']),
    ('16广汕', ['广汕公路', '广汕一路', '广汕二路']),
    ('17开创', ['开创大道']),
    ('18广深', ['京港澳高速', '京港澳高速（京珠高速）', '广深大道西']),
]
COLORS = ['#e6194b', '#3cb44b', '#ff8c00', '#4363d8', '#911eb4', '#00a3a3',
          '#f032e6', '#808000', '#000075', '#9a6324', '#800000', '#20b2aa',
          '#b8860b', '#000000', '#ff1493', '#2f4f4f', '#8b0000', '#006400']


def main():
    s, w, n, e = (float(x) for x in sys.argv[1:5])
    out = sys.argv[5] if len(sys.argv) > 5 else '_gz_zoom.png'
    ways = json.load(open('_gz_ways3.json', encoding='utf-8'))
    sel_all = [(nm, names) for nm, names in FULL]
    targets = {x for _, ns in sel_all for x in ns}

    W = 1900
    scale = W / (e - w)
    H = int((n - s) * scale) + 30
    img = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(img)

    def px(p):
        return ((p[1] - w) * scale, (n - p[0]) * scale + 15)

    try:
        font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 17)
        small = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 13)
    except Exception:
        font = small = ImageFont.load_default()

    # 其它具名路人细灰线
    for wy in ways:
        if wy['name'] in targets:
            continue
        pts = wy['pts']
        if not pts or not (s - .02 < pts[0][0] < n + .02 and w - .02 < pts[0][1] < e + .02):
            continue
        d.line([px(p) for p in pts], fill='#e2e2e2', width=3)

    drawn = []
    for i, (road, names) in enumerate(sel_all):
        sel = [x for x in ways if x['name'] in names]
        if not sel:
            continue
        col = COLORS[i]
        for c in R.stitch(sel):
            if R.plen(c['pts']) < 100:
                continue
            d.line([px(p) for p in c['pts']], fill=col, width=6)
            drawn.append((road, R.plen(c['pts']), c['pts'][0], c['pts'][-1], col))

    # 端点圆点 + 序号
    seen = []
    for road, ln, a, b, col in drawn:
        for p in (a, b):
            x, y = px(p)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=col, outline='white', width=2)
            seen.append((road, ln, p, col))

    # 名字标在最长链中点
    for i, (road, names) in enumerate(sel_all):
        sel = [x for x in ways if x['name'] in names]
        if not sel:
            continue
        ch = R.stitch(sel)[0]
        mid = ch['pts'][len(ch['pts']) // 2]
        x, y = px(mid)
        col = COLORS[i]
        d.text((x + 4, y - 22), '%s %d' % (road, round(R.plen(ch['pts']))), fill=col, font=font)

    # 相邻端点连通性检查
    for k in range(len(drawn) - 1):
        r1, l1, a1, b1, c1 = drawn[k]
        r2, l2, a2, b2, c2 = drawn[k + 1]
        best = min(((R.dist(b1, a2), 'a2'), (R.dist(b1, b2), 'b2')))
        if best[0] > 250:
            x1, y1 = px(b1)
            d.text((x1 + 6, y1 + 6), 'gap %.0fm' % best[0], fill='#cc0000', font=small)

    img.save(out)
    print('saved', out, img.size)
    for road, ln, a, b, col in drawn:
        print('%-12s %5dm  (%.4f,%.4f) -> (%.4f,%.4f)' % (road, ln, a[0], a[1], b[0], b[1]))


if __name__ == '__main__':
    main()
