# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""真实路网边界内核（v2）

流程：
1. 按通告道路名，一次性向 Overpass 抓取城市 bbox 内相关具名道路（way + 节点 id）
2. 用节点 id 精确拼接同名 / 近名路段，得到每条通告道路的连续中心线（chain）
3. 相邻道路两两求真实几何交点，得到每个"角点"的候选集合
4. 对整圈做 DP：选择一组角点，使沿道路走线总长最短（即走短弧，不绕城）
5. 沿道路几何切片成环，输出 segments/ring/meta/质量指标

不做任何图形拟合：环上每一段都来自真实道路几何，角点来自真实路口。
"""
import json, math, os, re, time, urllib.parse, urllib.request, hashlib
from geometry import wgs2gcj, rdp

BASE = _boot.ROOT
CACHE_DIR = os.path.join(BASE, 'network_cache', 'real')
CACHE_VERSION = 'v2'

ENDPOINTS = [
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.osm.ch/api/interpreter",
]

HIGHWAY_RE = ("^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|"
              "motorway_link|trunk_link|primary_link|secondary_link|tertiary_link|living_street)$")

SUFFIXES = ['快速路', '高速公路', '高速', '公路', '大道', '大街', '环线', '高架', '隧道',
            '大桥', '桥', '街', '路']


def log(*a):
    print(*a, flush=True)


# ---------------- Overpass ----------------
def _get(url, timeout=200):
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (compatible; ChinaMotorcycleBanMap/1.0)',
        'Accept': 'application/json, text/plain, */*',
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def overpass(q, timeout=200, retries=3):
    last = None
    for attempt in range(retries):
        for ep in ENDPOINTS:
            url = ep + '?' + urllib.parse.urlencode({'data': q})
            try:
                raw = _get(url, timeout)
                d = json.loads(raw)
                if 'elements' not in d:
                    last = RuntimeError('no elements key from %s' % ep)
                    continue
                return d
            except Exception as ex:
                last = ex
                continue
        time.sleep(3 + attempt * 4)
    raise RuntimeError('Overpass failed: %s' % last)


def core_of(name):
    """道路名去括号说明，再去掉尾部通名 / 主辅路限定"""
    s = re.split(r'[（(]', name)[0].strip()
    s = re.sub(r'\s+', '', s)
    s = re.sub(r'(主路|辅路|主道|辅道|主线|辅线)$', '', s)
    for suf in SUFFIXES:
        if s.endswith(suf) and len(s) > len(suf) + 1:
            return s[:-len(suf)], suf
    return s, ''


def _re_escape(s):
    return re.sub(r'([\\^$.|?*+()\[\]{}])', r'\\\1', s)


SIDE_WORDS = ('辅路', '辅道', '匝道', '连接线', '引道', '慢行', '非机动车')
VARIANT_CHARS = set('东西南北中一二三四五六七八九十新老大小主副内外延长线段支上下环线路街道桥隧高速公大道')


def ways_match(way_name, core):
    """way 名是否归属该通告道路（收紧版，避免「长沙大道」误吞「长沙绕城高速」）"""
    nm = re.sub(r'\s+', '', way_name)
    # 去掉括号里的附注（如「外环东路（克黄线）」「三环线（地面层）」）
    nm = re.split(r'[（(]', nm)[0]
    # 归一化：同一路段的地面层/高架/隧道等叫法归到主名
    nm = re.sub(r'(地面层|高架层|高架|地面上|地面|隧道|地道|辅路|辅道|主路|桥梁|立交桥|延长线)$', '', nm)
    if not nm or not core:
        return False
    if nm == core:
        return True
    # 主体在前：core + 变体后缀（东/西/南/北/中/一/二/三…/路/街/大道…）
    if nm.startswith(core):
        extra = nm[len(core):]
        if len(extra) <= 3 and all(ch in VARIANT_CHARS for ch in extra):
            return True
        return False
    # 主体在后：地名前缀 + core + 变体（如「长沙绕城高速」对 core=绕城）
    pos = nm.find(core)
    if pos > 0:
        pre, suf = nm[:pos], nm[pos + len(core):]
        if len(pre) <= 3 and len(suf) <= 3 and all(ch in VARIANT_CHARS for ch in suf):
            return True
    return False


def is_side_way(name):
    return any(w in name for w in SIDE_WORDS)


def pick_main_ways(ways, core):
    """同名道路里去掉辅路/匝道等从属路面；若只剩从属路面则退回"""
    main = [w for w in ways if not is_side_way(w['name'])]
    return main if main else ways


def fetch_city_ways(city, bbox, roads, refresh=False):
    """抓取该城相关道路的所有 way（带 nodes / geometry），带磁盘缓存"""
    os.makedirs(CACHE_DIR, exist_ok=True)
    cores = []
    for r in roads:
        c, _ = core_of(r)
        if len(c) >= 2 and c not in cores:
            cores.append(c)
    key = hashlib.md5(('%s|%s|%s|%s' % (CACHE_VERSION, city, bbox, '|'.join(cores))).encode()).hexdigest()[:16]
    cp = os.path.join(CACHE_DIR, '%s_%s.json' % (city, key))
    if os.path.exists(cp) and not refresh:
        with open(cp, encoding='utf-8') as f:
            return json.load(f)

    s, w, n, e = bbox
    elements = []
    chunk = 10
    for i in range(0, len(cores), chunk):
        part = cores[i:i + chunk]
        pat = '|'.join(_re_escape(c) for c in part)
        q = ('[out:json][timeout:180];'
             'way["highway"~"%s"]["name"~"%s"](%s,%s,%s,%s);out geom;'
             % (HIGHWAY_RE, pat, s, w, n, e))
        got = []
        for attempt in range(3):
            d = overpass(q, timeout=240)
            got = d.get('elements', [])
            if got:
                break
            time.sleep(3 + attempt * 3)
        elements.extend(got)
        time.sleep(1.2)

    ways = []
    seen_ids = set()
    for el in elements:
        if el['id'] in seen_ids:
            continue
        tags = el.get('tags') or {}
        geom = el.get('geometry') or []
        nodes = el.get('nodes') or []
        if len(geom) < 2 or len(nodes) != len(geom):
            continue
        seen_ids.add(el['id'])
        ways.append({
            'id': el['id'],
            'name': tags.get('name', ''),
            'highway': tags.get('highway', ''),
            'nodes': nodes,
            'pts': [[g['lat'], g['lon']] for g in geom],
        })
    if not ways:
        raise RuntimeError('Overpass 未返回可用道路（可能限流）')
    with open(cp, 'w', encoding='utf-8') as f:
        json.dump(ways, f, ensure_ascii=False)
    return ways

# ---------------- 拼链 ----------------
def stitch(ways):
    """把共享端点的 way 拼成连续链。返回 [{nodes, pts, closed}]"""
    if not ways:
        return []
    end_map = {}
    for i, wy in enumerate(ways):
        for end in (0, 1):
            nd = wy['nodes'][0] if end == 0 else wy['nodes'][-1]
            end_map.setdefault(nd, []).append((i, end))

    used = [False] * len(ways)
    chains = []

    def extend(nodes, pts):
        # 向两端生长
        changed = True
        while changed:
            changed = False
            for which in ('tail', 'head'):
                nd = nodes[-1] if which == 'tail' else nodes[0]
                for (i, end) in end_map.get(nd, []):
                    if used[i]:
                        continue
                    wy = ways[i]
                    # 方向：让 way 的对应端点接在 nd 上
                    wn, wp = wy['nodes'], wy['pts']
                    if end == 0:
                        seg_n, seg_p = wn, wp
                    else:
                        seg_n, seg_p = wn[::-1], wp[::-1]
                    if seg_n[0] != nd:
                        continue
                    used[i] = True
                    if which == 'tail':
                        nodes = nodes + seg_n[1:]
                        pts = pts + seg_p[1:]
                    else:
                        nodes = seg_n[:-1] + nodes
                        pts = seg_p[:-1] + pts
                    changed = True
                    break
        return nodes, pts

    for i, wy in enumerate(ways):
        if used[i]:
            continue
        used[i] = True
        nodes = list(wy['nodes'])
        pts = [list(p) for p in wy['pts']]
        nodes, pts = extend(nodes, pts)
        closed = nodes[0] == nodes[-1] and len(nodes) > 5
        chains.append({'nodes': nodes, 'pts': pts, 'closed': closed})

    chains.sort(key=lambda c: -plen(c['pts']))
    return chains


def plen(pts):
    return sum(dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def dist(a, b):
    """近似米（经纬度 -> 米）"""
    lat = math.radians((a[0] + b[0]) / 2)
    dx = (a[1] - b[1]) * 111320 * math.cos(lat)
    dy = (a[0] - b[0]) * 110540
    return math.hypot(dx, dy)


ALIAS_USED = {}


def road_chains(ways, road_name):
    """该通告道路对应的所有链（跨名字变体拼接后，按长度降序）。
    严格名匹配失败时逐步放宽（去掉末字/首字），并记录别名。"""
    core, _ = core_of(road_name)
    tries = [core]
    if len(core) >= 3:
        tries += [core[:-1], core[1:], core[:-2], core[2:]]
    for t in tries:
        sel = [w for w in ways if ways_match(w['name'], t)]
        if sel:
            if t != core:
                ALIAS_USED[road_name] = t
            return merge_continuations(stitch(pick_main_ways(sel, t)))
    return []


def _vec(a, b, steps=3):
    """a->b 的方向单位向量（取若干点平均，抗锯齿）"""
    if len(b) > steps + 1:
        b = b[steps]
    dy = b[0] - a[0]
    dx = b[1] - a[1]
    n = math.hypot(dy, dx) or 1e-9
    return dy / n, dx / n


def merge_continuations(chains, tol=80.0, cos_thresh=0.2):
    """按端点邻近 + 方向连续合并链，避免把对向车道首尾相接造成折返"""
    items = [{'pts': list(c['pts']), 'closed': c.get('closed', False)} for c in chains]
    merged = []
    while items:
        cur = items.pop(0)
        changed = True
        while changed:
            changed = False
            best = None
            for i, ch in enumerate(items):
                p = ch['pts']
                cands = [
                    (dist(cur['pts'][-1], p[0]), 'tail-head', i),
                    (dist(cur['pts'][-1], p[-1]), 'tail-tail', i),
                    (dist(cur['pts'][0], p[0]), 'head-head', i),
                    (dist(cur['pts'][0], p[-1]), 'head-tail', i),
                ]
                for d, mode, idx in cands:
                    if d > tol:
                        continue
                    if mode == 'tail-head':
                        v1 = _vec(cur['pts'][-4] if len(cur['pts']) > 3 else cur['pts'][0], cur['pts'][-1])
                        v2 = _vec(p[0], p[min(4, len(p) - 1)])
                        ok = v1[0] * v2[0] + v1[1] * v2[1] > cos_thresh
                        newp = cur['pts'] + p[1:]
                    elif mode == 'head-tail':
                        v1 = _vec(cur['pts'][3] if len(cur['pts']) > 3 else cur['pts'][-1], cur['pts'][0])
                        v2 = _vec(p[-1], p[max(0, len(p) - 5)])
                        ok = v1[0] * v2[0] + v1[1] * v2[1] > cos_thresh
                        newp = p[:-1] + cur['pts']
                    elif mode == 'tail-tail':
                        v1 = _vec(cur['pts'][-4] if len(cur['pts']) > 3 else cur['pts'][0], cur['pts'][-1])
                        v2 = _vec(p[-1], p[max(0, len(p) - 5)])
                        ok = v1[0] * v2[0] + v1[1] * v2[1] > cos_thresh
                        newp = cur['pts'] + p[::-1][1:]
                    else:
                        v1 = _vec(cur['pts'][3] if len(cur['pts']) > 3 else cur['pts'][-1], cur['pts'][0])
                        v2 = _vec(p[0], p[min(4, len(p) - 1)])
                        ok = v1[0] * v2[0] + v1[1] * v2[1] > cos_thresh
                        newp = p[::-1][:-1] + cur['pts']
                    if not ok:
                        continue
                    if best is None or d < best[0]:
                        best = (d, idx, newp)
            if best:
                _, i, newp = best
                items.pop(i)
                cur = {'pts': newp, 'closed': False}
                changed = True
        merged.append(cur)
    merged.sort(key=lambda c: -plen(c['pts']))
    return merged


# ---------------- 几何 ----------------
def seg_intersect(p1, p2, p3, p4):
    """lat,lng 平面上线段求交。返回 (point, t, u) 或 None"""
    x1, y1 = p1[1], p1[0]
    x2, y2 = p2[1], p2[0]
    x3, y3 = p3[1], p3[0]
    x4, y4 = p4[1], p4[0]
    d = (x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3)
    if abs(d) < 1e-14:
        return None
    t = ((x3 - x1) * (y4 - y3) - (y3 - y1) * (x4 - x3)) / d
    u = ((x3 - x1) * (y2 - y1) - (y3 - y1) * (x2 - x1)) / d
    if -0.001 <= t <= 1.001 and -0.001 <= u <= 1.001:
        return [y1 + t * (y2 - y1), x1 + t * (x2 - x1)], t, u
    return None


def _nearest_pair(A, B):
    """两条链最近点对（兜底用）"""
    best = None
    pa, pb = A['pts'], B['pts']
    if len(pa) > 400:
        pa = rdp(pa, 0.00006)
    if len(pb) > 400:
        pb = rdp(pb, 0.00006)
    for a in pa:
        for b in pb:
            d = dist(a, b)
            if best is None or d < best[3]:
                best = ([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], a, b, d)
    return best


def junction_matrix(chains_of, tol=140.0):
    """两两道路之间是否存在真实路口，返回 {(i,j): gap}"""
    n = len(chains_of)
    m = {}
    for i in range(n):
        for j in range(i + 1, n):
            best = None
            for A in chains_of[i]:
                for B in chains_of[j]:
                    for c in junction_candidates(A, B, snap_tol=tol, touch_tol=tol):
                        if best is None or c['gap'] < best:
                            best = c['gap']
                    if best == 0.0:
                        break
                if best == 0.0:
                    break
            if best is not None:
                m[(i, j)] = best
                m[(j, i)] = best
    return m


def order_by_junctions(chains_of, notice_order, min_cover=0.65):
    """在路口图上找一条覆盖最多道路的环，作为走线顺序。
    找到的环与通告顺序不一致时返回新顺序，否则返回 None。"""
    n = len(chains_of)
    if n < 4:
        return None
    jm = junction_matrix(chains_of)
    adj = {i: [] for i in range(n)}
    for (i, j), g in jm.items():
        if i < j:
            adj[i].append((j, g))
            adj[j].append((i, g))
    for i in adj:
        adj[i].sort(key=lambda x: x[1])

    best = {'cover': 0, 'gap': 1e18, 'path': None}

    def dfs(start, cur, path, seen, gap_sum):
        if len(path) >= best['cover']:
            if (start, ) and (start in [v for v, _ in adj[cur]]):
                cover = len(path)
                if cover > best['cover'] or (cover == best['cover'] and gap_sum < best['gap']):
                    best.update(cover=cover, gap=gap_sum, path=list(path))
        if len(path) >= n:
            return
        for v, g in adj[cur]:
            if v in seen:
                continue
            if len(path) + 1 + 0 < best['cover'] - 1:
                continue
            seen.add(v)
            path.append(v)
            dfs(start, v, path, seen, gap_sum + g)
            path.pop()
            seen.discard(v)

    for s in range(n):
        dfs(s, s, [s], {s}, 0.0)
        if best['cover'] == n and best['gap'] <= 1e-9:
            break

    if not best['path'] or best['cover'] < max(4, int(n * min_cover)):
        return None
    cyc = best['path']
    if cyc == list(range(n)):
        return None
    # 判断是否只是通告顺序的旋转
    for r in range(len(cyc)):
        rot = cyc[r:] + cyc[:r]
        if rot == list(range(n)):
            return None
    return cyc


def build_node_graph(ways):
    """把抓到的所有 way 建成节点图（用于接缝处沿真实路网补线）"""
    g = {}
    xy = {}
    for w in ways:
        nd, pts = w['nodes'], w['pts']
        for nid, p in zip(nd, pts):
            xy[nid] = p
        for i in range(len(nd) - 1):
            a, b = nd[i], nd[i + 1]
            d = dist(pts[i], pts[i + 1])
            if d <= 0.5:
                continue
            g.setdefault(a, []).append((b, d))
            g.setdefault(b, []).append((a, d))
    return g, xy


def _nearest_node(xy, pt, maxd=600.0):
    best = None
    for nid, p in xy.items():
        d = dist(p, pt)
        if d <= maxd and (best is None or d < best[0]):
            best = (d, nid)
    return best


def shortest_path(graph, xy, pa, pb, maxd=2600.0):
    """从 pa 到 pb 沿真实路网的最短路；找不到返回 None"""
    import heapq
    sa = _nearest_node(xy, pa, maxd=500)
    sb = _nearest_node(xy, pb, maxd=500)
    if not sa or not sb:
        return None
    s, t = sa[1], sb[1]
    if s == t:
        return [list(pa), list(pb)]
    h = [(0.0, s)]
    dd = {s: 0.0}
    prev = {s: None}
    while h:
        d0, u = heapq.heappop(h)
        if d0 > dd.get(u, 1e18):
            continue
        if u == t:
            break
        if d0 > maxd:
            continue
        for v, w in graph.get(u, ()):
            nd = d0 + w
            if nd < dd.get(v, 1e18) and nd <= maxd:
                dd[v] = nd
                prev[v] = u
                heapq.heappush(h, (nd, v))
    if t not in dd:
        return None
    path = []
    u = t
    while u is not None:
        path.append(list(xy[u]))
        u = prev[u]
    path.reverse()
    if dist(path[0], pa) < 3:
        path.insert(0, list(pa))
    if dist(path[-1], pb) < 3:
        path.append(list(pb))
    if len(path) < 2:
        return None
    return path


def chain_intersections(A, B, max_pts=600):
    """两条链的所有交点"""
    out = []
    pa, pb = A['pts'], B['pts']
    if len(pa) > max_pts:
        pa = rdp(pa, 0.00008)
    if len(pb) > max_pts:
        pb = rdp(pb, 0.00008)
    for i in range(len(pa) - 1):
        for j in range(len(pb) - 1):
            r = seg_intersect(pa[i], pa[i + 1], pb[j], pb[j + 1])
            if r:
                out.append(r[0])
    return out


def junction_candidates(A, B, snap_tol=90.0, touch_tol=130.0):
    """两链的路口候选：内部交点 / 端点相接 / 端点投影到对方链上"""
    out = []
    for p in chain_intersections(A, B):
        out.append({'pt': p, 'pa': p, 'pb': p, 'gap': 0.0, 'kind': 'X'})
    if out:
        return out

    # 端点相接
    pa, pb = A['pts'], B['pts']
    endsA = [pa[0], pa[-1]]
    endsB = [pb[0], pb[-1]]
    best = None
    for a in endsA:
        for b in endsB:
            d = dist(a, b)
            if d <= touch_tol and (best is None or d < best[0]):
                best = (d, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], a, b)
    if best:
        out.append({'pt': best[1], 'pa': best[2], 'pb': best[3],
                    'gap': best[0], 'kind': 'T'})
        return out

    # 端点投影到对方链（T 型路口）
    for a in endsA:
        acc, proj, d = project_on_chain(B, a)
        if d <= snap_tol:
            out.append({'pt': proj, 'pa': a, 'pb': proj, 'gap': d, 'kind': 'P'})
    for b in endsB:
        acc, proj, d = project_on_chain(A, b)
        if d <= snap_tol:
            out.append({'pt': proj, 'pa': proj, 'pb': b, 'gap': d, 'kind': 'P'})
    return out


def project_on_chain(chain, pt):
    """点投影到链上，返回 (累计距离, 点)"""
    pts = chain['pts']
    best = (1e18, 0, pts[0])
    acc = 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        seg = dist(a, b)
        if seg <= 0:
            continue
        # 参数
        ay, ax = a
        by, bx = b
        py, px = pt
        dy, dx = by - ay, bx - ax
        t = ((py - ay) * dy + (px - ax) * dx) / (dy * dy + dx * dx)
        t = max(0.0, min(1.0, t))
        proj = [ay + t * dy, ax + t * dx]
        d = dist(proj, pt)
        if d < best[0]:
            best = (d, acc + t * seg, proj)
        acc += seg
    return best[1], best[2], best[0]


def slice_chain(chain, c1, c2):
    """沿链取 c1..c2 之间的点（含两端），返回点集与长度"""
    pts = chain['pts']
    # 找最近段索引
    def locate(pt):
        bi, bt, bd = 0, 0.0, 1e18
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            ay, ax = a
            by, bx = b
            py, px = pt
            dy, dx = by - ay, bx - ax
            den = dy * dy + dx * dx
            t = 0 if den == 0 else ((py - ay) * dy + (px - ax) * dx) / den
            t = max(0.0, min(1.0, t))
            proj = [ay + t * dy, ax + t * dx]
            d = dist(proj, pt)
            if d < bd:
                bd, bi, bt = d, i, t
        return bi, bt, bd

    i1, t1, d1 = locate(c1)
    i2, t2, d2 = locate(c2)
    # 依序切片；若反了则反向取
    if (i1, t1) <= (i2, t2):
        seg = [list(c1)]
        for k in range(i1 + 1, i2 + 1):
            seg.append(list(pts[k]))
        seg.append(list(c2))
    else:
        seg = [list(c1)]
        for k in range(i1, i2, -1):
            seg.append(list(pts[k]))
        seg.append(list(c2))
    # 去重相邻同点
    out = []
    for p in seg:
        if not out or dist(out[-1], p) > 0.5:
            out.append(p)
    if len(out) < 2:
        out = [list(c1), list(c2)]
    length = sum(dist(out[i], out[i + 1]) for i in range(len(out) - 1))
    return out, length, max(d1, d2)


# ---------------- 成环（DP 选角点） ----------------
def build_ring_from_roads(city, roads, ways, gap_penalty=4.0):
    """返回 ring_result 或 (None, reason)"""
    n = len(roads)
    if n < 3:
        return None, '道路数不足 3 条'

    chains_of = []
    missing = []
    for r in roads:
        ch = road_chains(ways, r)
        if not ch:
            missing.append(r)
            chains_of.append([])
        else:
            chains_of.append(ch)
    keep = [i for i in range(n) if chains_of[i]]
    if len(keep) < 3:
        return None, '匹配到的道路不足 3 条（缺 %d）' % len(missing)
    roads = [roads[i] for i in keep]
    chains_of = [chains_of[i] for i in keep]
    n = len(roads)

    # 通告沿街列举的顺序 ≠ 真实走线顺序时，用路口图找一条覆盖最多的环
    reordered = order_by_junctions(chains_of, roads)
    if reordered:
        roads = [roads[i] for i in reordered]
        chains_of = [chains_of[i] for i in reordered]
        n = len(roads)

    # 角点候选：corner k 位于 road k-1 与 road k 之间
    corners = []
    for k in range(n):
        A_list = chains_of[k - 1]
        B_list = chains_of[k]
        cands = []
        for A in A_list:
            for B in B_list:
                for c in junction_candidates(A, B):
                    c2 = dict(c)
                    c2['A'] = A
                    c2['B'] = B
                    cands.append(c2)
        if not cands:
            # 最后兜底：最近点对（会记为 GAP，成本很高）
            best = None
            for A in A_list:
                for B in B_list:
                    r = _nearest_pair(A, B)
                    if r and (best is None or r[3] < best[1]):
                        best = (r[0], r[3], r[1], r[2], A, B)
            if best:
                cands.append({'pt': best[0], 'pa': best[2], 'pb': best[3],
                              'gap': best[1], 'kind': 'G',
                              'A': best[4], 'B': best[5]})
        # 去重（40m 内合并，优先 gap 小的）
        cands.sort(key=lambda c: c['gap'])
        dedup = []
        for c in cands:
            if all(dist(c['pt'], x['pt']) > 40 for x in dedup):
                dedup.append(c)
        corners.append(dedup)

    if any(not c for c in corners):
        bad = [roads[k] for k in range(n) if not corners[k]]
        return None, '角点无法确定：%s' % '、'.join(bad[:4])

    # 代价函数：沿 road k 从 corner k 到 corner k+1 的走线长度
    def cost(k, ca, cb):
        best = None
        for ch in chains_of[k]:
            seg, length, snap = slice_chain(ch, ca['pt'], cb['pt'])
            score = length + snap * 3
            if best is None or score < best[0]:
                best = (score, length, seg)
        if best is None:
            return 1e18, 1e9, None
        extra = (ca['gap'] + cb['gap']) * gap_penalty
        return best[0] + extra, best[1] + ca['gap'] + cb['gap'], best[2]

    # 固定 corner0 的每个候选做环形 DP
    best_total = None
    best_trace = None
    for c0 in corners[0]:
        # dp[k][i] = 到达 corner k 的第 i 个候选的最小代价
        dp = [None] * n
        prev_idx = [None] * n
        dp[0] = [0.0 if c0 is c else 1e18 for c in corners[0]]
        for k in range(1, n):
            dp[k] = [1e18] * len(corners[k])
            prev_idx[k] = [-1] * len(corners[k])
            for j, cb in enumerate(corners[k]):
                for i, ca in enumerate(corners[k - 1]):
                    if dp[k - 1][i] >= 1e18:
                        continue
                    cst, _, _ = cost(k - 1, ca, cb)
                    tot = dp[k - 1][i] + cst
                    if tot < dp[k][j]:
                        dp[k][j] = tot
                        prev_idx[k][j] = i
        # 闭合：corner n-1 -> corner 0 (road n-1)
        for j, cj in enumerate(corners[n - 1]):
            if dp[n - 1][j] >= 1e18:
                continue
            cst, _, _ = cost(n - 1, cj, c0)
            tot = dp[n - 1][j] + cst
            if best_total is None or tot < best_total:
                best_total = tot
                # 回溯
                trace = [None] * n
                trace[n - 1] = j
                cur = j
                for k in range(n - 1, 0, -1):
                    cur = prev_idx[k][cur]
                    trace[k - 1] = cur
                best_trace = trace

    if best_trace is None:
        return None, 'DP 无可行解'

    chosen = [corners[k][best_trace[k]] for k in range(n)]

    # 生成环
    graph, gxy = build_node_graph(ways)
    segments = []
    ring = []
    routed = 0
    failed_gap = 0
    max_snap = 0.0
    for k in range(n):
        ca = chosen[k]
        cb = chosen[(k + 1) % n]
        # 角点处的接缝：优先沿真实路网补线，避免直线跳连
        if ca['gap'] > 3:
            conn = shortest_path(graph, gxy, ca['pa'], ca['pb'], maxd=2600)
            if conn:
                routed += 1
                segments.append({'name': roads[k - 1] + '／' + roads[k],
                                 'mode': 'CONN', 'path': conn})
                for p in conn:
                    if not ring or dist(ring[-1], p) > 1.0:
                        ring.append(p)
            else:
                failed_gap += 1
                segments.append({'name': roads[k - 1] + '／' + roads[k],
                                 'mode': 'GAP', 'path': [ca['pa'], ca['pb']]})
                for p in (ca['pa'], ca['pb']):
                    if not ring or dist(ring[-1], p) > 1.0:
                        ring.append(p)
        best = None
        for ch in chains_of[k]:
            seg, length, snap = slice_chain(ch, ca['pt'], cb['pt'])
            score = length + snap * 3
            if best is None or score < best[0]:
                best = (score, seg, length, snap)
        seg = best[1]
        max_snap = max(max_snap, best[3])
        segments.append({'name': roads[k], 'mode': 'ROAD', 'path': seg})
        for p in seg:
            if ring and dist(ring[-1], p) < 1.0:
                continue
            ring.append(p)

    # 闭合
    if dist(ring[-1], ring[0]) > 1.0:
        ring.append(list(ring[0]))

    # WGS-84 -> GCJ-02
    def conv(path):
        out = []
        for p in path:
            lng, lat = wgs2gcj(p[1], p[0])
            out.append([round(lat, 6), round(lng, 6)])
        return out

    ring_g = conv(rdp(ring, 0.000012))
    segs_g = []
    for s in segments:
        if s['mode'] in ('ROAD', 'GAP', 'CONN'):
            p = conv(rdp(s['path'], 0.000012)) if len(s['path']) > 2 else conv(s['path'])
            segs_g.append({'name': s['name'], 'mode': s['mode'], 'path': p})

    area = ring_area_km2(ring_g)
    meta = {
        'mode': 'road',
        'source': 'OpenStreetMap (ODbL)',
        'matched': n,
        'total': len(roads) + len(missing),
        'missing': missing,
        'points': len(ring_g),
        'area_km2': round(area, 1),
        'gaps': failed_gap,
        'routed': routed,
        'max_snap_m': round(max_snap, 0),
    }
    # 质量判定
    issues = []
    if missing:
        issues.append('缺 %d 条：%s' % (len(missing), '、'.join(missing[:5])))
    if failed_gap:
        issues.append('%d 处接缝无路网可循' % failed_gap)
    if max_snap > 300:
        issues.append('角点偏离道路 %.0fm' % max_snap)
    if area <= 0:
        issues.append('面积为 0')
    return {'segments': segs_g, 'ring': ring_g, 'meta': meta,
            'issues': issues}, None


def ring_area_km2(ring):
    if len(ring) < 3:
        return 0.0
    lat0 = math.radians(sum(p[0] for p in ring) / len(ring))
    s = 0.0
    for i in range(len(ring) - 1):
        y1, x1 = ring[i]
        y2, x2 = ring[i + 1]
        s += (x1 * 111320 * math.cos(lat0)) * (y2 * 110540) - (x2 * 111320 * math.cos(lat0)) * (y1 * 110540)
    return abs(s) / 2 / 1e6


def point_in_ring(ring, pt):
    y, x = pt
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        yi, xi = ring[i]
        yj, xj = ring[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-18) + xi):
            inside = not inside
        j = i
    return inside
