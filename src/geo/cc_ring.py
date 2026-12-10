# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""长春：安达街—辽宁路—长白路—亚泰大街—自由大路—工农大路 合围区"""
import json
import realgeo as R
from gz_chain2 import chains_of, nearest_on, junctions, slice_chain

WAYS = json.load(open('_cc_ways.json', encoding='utf-8'))
ROADS = [
    ('安达街',   ['安达街']),
    ('辽宁路',   ['辽宁路']),
    ('长白路',   ['长白路']),
    ('亚泰大街', ['亚泰大街', '亚泰大街快速路', '北亚泰大街']),
    ('自由大路', ['自由大路', '东自由大路']),
    ('工农大路', ['工农大路']),
]
# 六角锚点（顺路序：i 路末 → i+1 路首）
ANCHORS = [
    (43.8926, 125.2952),  # 安达×辽宁（左上）
    (43.9069, 125.3175),  # 辽宁×长白（顶中）
    (43.9060, 125.3320),  # 长白×亚泰（右上）
    (43.8620, 125.3300),  # 亚泰×自由（右下）
    (43.8619, 125.3010),  # 自由×工农（底中）
    (43.8765, 125.2827),  # 工农×安达（左下）
]

def pick(names, hint):
    """按锚点选最合适的方向链：端点离锚点近的优先"""
    ch = chains_of(WAYS, names, min_len=60)
    best = None
    for c in ch:
        for rev in (False, True):
            p = c['pts'][::-1] if rev else c['pts']
            d0 = R.dist(p[0], hint)
            d1 = R.dist(p[-1], hint)
            score = min(d0, d1)
            if best is None or score < best[0]:
                best = (score, p)
    return best[1]

def main():
    # 为每条路选一条覆盖它那一边的链
    chains = []
    for i, (nm, names) in enumerate(ROADS):
        hint_in = ANCHORS[i - 1] if i > 0 else ANCHORS[-1]
        hint_out = ANCHORS[i]
        ch = chains_of(WAYS, names, min_len=60)
        # 亚泰大街：用道路等级加权的真实路网寻路，得到 J3->J4 的完整连续走线
        # （原按纬度硬串会产生公里级直线跳，见 _cc_yatai_path.json 生成逻辑）
        if nm == '亚泰大街':
            path = json.load(open('_cc_yatai_path.json', encoding='utf-8'))
            best = (0, path)
        else:
            best = None
            for c in ch:
                for rev in (False, True):
                    p = c['pts'][::-1] if rev else c['pts']
                    d = min(R.dist(p[0], hint_in) + R.dist(p[-1], hint_out),
                            R.dist(p[-1], hint_in) + R.dist(p[0], hint_out))
                    if best is None or d < best[0]:
                        pp = p if R.dist(p[0], hint_in) <= R.dist(p[-1], hint_in) else p[::-1]
                        best = (d, pp)
        chains.append(best[1])
        a, b = best[1][0], best[1][-1]
        print('%d %-6s %6.2fkm  %.5f,%.5f -> %.5f,%.5f  score=%.0fm' %
              (i + 1, nm, R.plen(best[1]) / 1000, a[0], a[1], b[0], b[1], best[0]))

    # 相邻路求角点
    J = []
    gaps = []
    for i in range(6):
        A, B = chains[i], chains[(i + 1) % 6]
        d, p, nh = junctions(A, B, ANCHORS[i])
        J.append(p)
        gaps.append(d)
        print('J%d %.5f,%.5f gap=%.0fm hits=%d 锚=%.5f,%.5f' %
              (i + 1, p[0], p[1], d, nh, ANCHORS[i][0], ANCHORS[i][1]))

    # 沿每条路从 J[i-1] 切到 J[i]
    ring = []
    for i in range(6):
        seg = slice_chain(chains[i], J[i - 1], J[i])
        if ring:
            ring.extend(seg[1:])
        else:
            ring.extend(seg)
    if R.dist(ring[0], ring[-1]) > 1:
        ring.append(list(ring[0]))
    import ringgeo as G
    print('ring %d pts  %.1fkm  %.1fkm²  maxgap %.0fm' %
          (len(ring), R.plen(ring) / 1000, G.ring_area_km2(ring), max(gaps)))
    for nm, p in [('人民广场', (43.885, 125.324)), ('重庆路', (43.878, 125.325)),
                  ('长春站', (43.909, 125.325)), ('南湖', (43.866, 125.310))]:
        print('  %s in=%s' % (nm, R.point_in_ring(ring, p)))
    json.dump(ring, open('_cc_ring.json', 'w', encoding='utf-8'), ensure_ascii=False)

if __name__ == '__main__':
    main()
