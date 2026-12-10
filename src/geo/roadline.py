# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""道路“轴中线”提取：把一条路在 OSM 里所有碎段 + 双向车道的点，沿主方向
分箱取中位，得到一条干净的中线。用于拼接通告里那串锯齿状边界道路。
"""
import math

from realgeo import dist, rdp


def _pca_dir(pts):
    n = len(pts)
    my = sum(p[0] for p in pts) / n
    mx = sum(p[1] for p in pts) / n
    syy = sxx = sxy = 0.0
    k = 111320.0 * math.cos(math.radians(my))
    for p in pts:
        dy = (p[0] - my) * 110540.0
        dx = (p[1] - mx) * k
        syy += dy * dy
        sxx += dx * dx
        sxy += dx * dy
    # 主方向
    if syy + sxx == 0:
        return (0.0, 1.0)
    theta = 0.5 * math.atan2(2 * sxy, sxx - syy)
    return (math.sin(theta), math.cos(theta))   # (dy, dx) 单位方向


def axis_centerline(pts, bin_m=60.0, min_pts=6):
    """沿主方向分箱，取每箱内点的均值，返回有序中心线"""
    pts = [list(p) for p in pts]
    if len(pts) < min_pts:
        return None
    d = _pca_dir(pts)
    dy, dx = d
    lat0 = sum(p[0] for p in pts) / len(pts)
    k = 111320.0 * math.cos(math.radians(lat0))

    def proj(p):
        return (p[0] * 110540.0) * dy + (p[1] * k) * dx

    vals = [proj(p) for p in pts]
    lo, hi = min(vals), max(vals)
    if hi - lo < bin_m:
        return None
    nb = int((hi - lo) / bin_m) + 1
    bins = [[] for _ in range(nb)]
    for p, v in zip(pts, vals):
        i = min(nb - 1, int((v - lo) / bin_m))
        bins[i].append(p)
    line = []
    for b in bins:
        if not b:
            continue
        line.append([sum(p[0] for p in b) / len(b), sum(p[1] for p in b) / len(b)])
    if len(line) < 2:
        return None
    return rdp(line, 0.00004)


def road_line(ways, name, prev_end=None, next_hint=None, core_fn=None,
              match_fn=None, bin_m=60.0):
    """一条通告道路的中线；端点朝 prev_end 一端为起点"""
    core, _ = core_fn(name)
    sel = [w for w in ways if match_fn(w['name'], core)]
    if not sel:
        return None, 0
    pts = [p for w in sel for p in w['pts']]
    line = axis_centerline(pts, bin_m=bin_m)
    if not line:
        return None, len(sel)
    if prev_end is not None and dist(line[0], prev_end) > dist(line[-1], prev_end):
        line.reverse()
    elif prev_end is None and next_hint is not None and len(line) > 1:
        if dist(line[0], next_hint) < dist(line[-1], next_hint):
            line.reverse()
    return line, len(sel)
