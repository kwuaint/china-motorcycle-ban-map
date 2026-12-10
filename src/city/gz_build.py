# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""广州：市中心区 = 六城区 ∩ 通告北界道路链以南。

做法：把通告北界那串道路按通告顺序拼成一条折线（相邻道路取最近端点相连），
两端顺着末端方向延伸到区界之外，再向南方闭合，得到“链以南”的裁剪多边形。
裁剪多边形只用于取交集，最终边界仍是真实道路与真实区界。
"""
import json

import admingeo as A
import areageo as AG
import floodgeo as F
import realgeo as R

CHAIN = ['北环高速公路', '增槎路', '西槎路', '石潭路', '大冈街', '黄石西路', '黄石东路',
         '白云大道北', '同泰路', '同和路', '同宝路', '沙太路', '中成路', '中元路',
         '天源路', '广汕路', '开创大道', '广深高速公路']


def chain_polyline(ways, roads):
    """严格按通告顺序把道路拼成一条 W→E 折线。

    第一条路取最长链并从西端起算；其后每段在该路的所有链里取“端点离上一段
    末端最近”的一条。不跨路重排，避免跳到别的路上再跳回来。
    """
    cands = []
    missing = []
    for r in roads:
        ch = R.road_chains(ways, r)
        if not ch:
            missing.append(r)
            continue
        cands.append((r, ch))
    if len(cands) < 3:
        return None, missing, []

    r0, ch0 = cands[0]
    first = max(ch0, key=lambda c: R.plen(c['pts']))
    seq = list(first['pts'])
    if seq[0][1] > seq[-1][1]:
        seq.reverse()
    used = [r0]
    jumps = []

    for idx, (nm, chs) in enumerate(cands[1:]):
        tail = seq[-1]
        nxt = cands[idx + 2][1] if idx + 2 < len(cands) else None
        best = None
        for c in chs:
            p = c['pts']
            d0, d1 = R.dist(tail, p[0]), R.dist(tail, p[-1])
            d = min(d0, d1)
            end = p[-1] if d1 < d0 else p[0]
            # 前瞻：末端应朝下一段路靠近
            ahead = 0.0
            if nxt:
                ahead = min(min(R.dist(end, q['pts'][0]), R.dist(end, q['pts'][-1])) for q in nxt)
            score = d + ahead * 0.6
            if best is None or score < best[0]:
                best = (score, p, d1 < d0, d)
        sc, p, rev, d = best
        seg = list(reversed(p)) if rev else list(p)
        jumps.append((nm, d))
        used.append(nm)
        seq += seg
    return seq, missing, used, jumps


def clip_polygon(seq, pad_deg=0.06, south_deg=0.35):
    """链两端沿末端方向延伸，再向南方闭合"""
    if len(seq) < 4:
        return None

    def extend(pts, at_end, steps=40, step=0.004):
        # 末端方向（取最后 6 个点拟合）
        k = 6 if len(pts) > 8 else 2
        if at_end:
            a, b = pts[-k], pts[-1]
        else:
            a, b = pts[k], pts[0]
        dy, dx = b[0] - a[0], b[1] - a[1]
        n = (dy * dy + dx * dx) ** 0.5 or 1.0
        dy, dx = dy / n, dx / n
        p = list(pts[-1] if at_end else pts[0])
        out = []
        for _ in range(steps):
            p = [p[0] + dy * step, p[1] + dx * step]
            out.append(list(p))
        return out if at_end else list(reversed(out))

    east_ext = extend(seq, True)
    west_ext = extend(seq, False)
    lat_min = min(p[0] for p in seq) - south_deg
    lng_min = min(p[1] for p in seq) - pad_deg
    lng_max = max(p[1] for p in seq) + pad_deg
    poly = list(seq) + east_ext
    poly.append([lat_min, lng_max])
    poly.append([lat_min, lng_min])
    poly += list(reversed(west_ext))
    poly.append(list(seq[0]))
    return poly


def main():
    ways = json.load(open('_gz_ways.json', encoding='utf-8'))
    polys_d = json.load(open('_polys_广州.json', encoding='utf-8'))
    polys = list(polys_d.values())

    seq, missing, used, jumps = chain_polyline(ways, CHAIN)
    print('chain pts', len(seq) if seq else 0, 'missing', missing)
    print('used roads', used)
    for nm, d in jumps:
        if d > 600:
            print('  JUMP %-8s %.0fm' % (nm, d))
    if not seq:
        return
    clip = clip_polygon(seq)
    json.dump(clip, open('_gz_clip.json', 'w', encoding='utf-8'))

    # 用裁剪多边形 + 区界并集做区域
    res, err = AG.build_area('广州', polys, road_ways=ways, seed=[23.1285, 113.2644],
                             cell_m=80, clip_poly=clip)
    print('build:', err or json.dumps(res['meta'], ensure_ascii=False))
    if res:
        ys = [p[0] for p in res['ring']]
        xs = [p[1] for p in res['ring']]
        print('bbox %.4f,%.4f-%.4f,%.4f' % (min(ys), min(xs), max(ys), max(xs)))
        json.dump(res, open('_gz_res.json', 'w', encoding='utf-8'), ensure_ascii=False)


if __name__ == '__main__':
    main()
