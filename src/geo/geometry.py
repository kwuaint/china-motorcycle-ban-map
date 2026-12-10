# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""从 OSM 路网按道路名匹配并构建闭合边界几何。
核心算法：
1. Overpass 抓取城市 bbox 内所有具名道路（带几何）
2. 对每个通告道路名，模糊匹配 OSM way，取最长/最接近的一段中心线
3. 按通告顺序，相邻道路在各自端点处直连（取最近端点对）
4. WGS-84 -> GCJ-02 转换
5. 输出 {segments:[{name,path,mode}], ring:[...], meta:{...}}
"""
import urllib.request, urllib.parse, json, math, os, time

OVERPASS_ENDPOINTS = [
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.osm.ch/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
OVERPASS = OVERPASS_ENDPOINTS[0]

# ---------- 坐标转换 WGS-84 -> GCJ-02 ----------
def _out_of_china(lng, lat):
    return not (73.66 < lng < 135.05 and 3.86 < lat < 53.55)

def _transformlat(lng, lat):
    ret = -100.0 + 2.0*lng + 3.0*lat + 0.2*lat*lat + 0.1*lng*lat + 0.2*math.sqrt(abs(lng))
    ret += (20.0*math.sin(6.0*lng*math.pi) + 20.0*math.sin(2.0*lng*math.pi)) * 2.0/3.0
    ret += (20.0*math.sin(lat*math.pi) + 40.0*math.sin(lat/3.0*math.pi)) * 2.0/3.0
    ret += (160.0*math.sin(lat/12.0*math.pi) + 320*math.sin(lat*math.pi/30.0)) * 2.0/3.0
    return ret

def _transformlng(lng, lat):
    ret = 300.0 + lng + 2.0*lat + 0.1*lng*lng + 0.1*lng*lat + 0.1*math.sqrt(abs(lng))
    ret += (20.0*math.sin(6.0*lng*math.pi) + 20.0*math.sin(2.0*lng*math.pi)) * 2.0/3.0
    ret += (20.0*math.sin(lng*math.pi) + 40.0*math.sin(lng/3.0*math.pi)) * 2.0/3.0
    ret += (150.0*math.sin(lng/12.0*math.pi) + 300.0*math.sin(lng/30.0*math.pi)) * 2.0/3.0
    return ret

def wgs2gcj(lng, lat):
    if _out_of_china(lng, lat):
        return lng, lat
    a = 6378245.0
    ee = 0.00669342162296594323
    dlat = _transformlat(lng - 105.0, lat - 35.0)
    dlng = _transformlng(lng - 105.0, lat - 35.0)
    radlat = lat / 180.0 * math.pi
    magic = math.sin(radlat)
    magic = 1 - ee * magic * magic
    sqrtmagic = math.sqrt(magic)
    dlat = (dlat * 180.0) / ((a * (1 - ee)) / (magic * sqrtmagic) * math.pi)
    dlng = (dlng * 180.0) / (a / sqrtmagic * math.cos(radlat) * math.pi)
    return lng + dlng, lat + dlat

# ---------- 工具 ----------
def dist(a, b):
    """粗略平面距离（度），用于比较"""
    return math.hypot(a[0]-b[0], a[1]-b[1])

def fetch_network(bbox, cache_path=None):
    """bbox = (south, west, north, east)。抓取所有具名道路 way 几何。"""
    if cache_path and os.path.exists(cache_path):
        with open(cache_path, encoding='utf-8') as f:
            return json.load(f)
    s, w, n, e = bbox
    q = ('[out:json][timeout:180];'
         'way["highway"~"^(motorway|trunk|primary|secondary|tertiary|link|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link|unclassified|residential)$"]'
         '["name"](%s,%s,%s,%s);out geom;' % (s, w, n, e))
    # GET 方式（POST 会被公共实例限流）；短超时 + 快速失败，避免 55 城串行卡死
    url_q = urllib.parse.quote(q)
    err = None
    for endpoint in OVERPASS_ENDPOINTS:
        try:
            r = urllib.request.Request(endpoint + '?data=' + url_q,
                                       headers={'User-Agent': 'Mozilla/5.0',
                                                'Accept': 'application/json, text/plain, */*'})
            b = urllib.request.urlopen(r, timeout=45).read()
            d = json.loads(b)  # 若返回错误 XML 会抛异常 -> 换实例
            ways = []
            for el in d.get('elements', []):
                geom = el.get('geometry', [])
                if len(geom) < 2:
                    continue
                name = el.get('tags', {}).get('name', '')
                if not name:
                    continue
                pts = [(g['lat'], g['lon']) for g in geom]  # WGS-84 (lat,lng)
                ways.append({'id': el['id'], 'name': name, 'pts': pts,
                             'highway': el.get('tags', {}).get('highway', '')})
            if not ways:
                err = RuntimeError('empty ways from %s' % endpoint)
                continue
            if cache_path:
                with open(cache_path, 'w', encoding='utf-8') as f:
                    json.dump(ways, f, ensure_ascii=False)
            return ways
        except Exception as ex:
            err = ex
    raise RuntimeError('Overpass failed: %s' % err)

def match_road(ways, road_name):
    """按道路名匹配 OSM ways，返回合并后的点集（WGS-84 lat,lng）。
    支持别名：去掉括号说明、'路/大道/高速/公路'后缀精确匹配、包含匹配。"""
    import re
    core = re.split(r'[（(]', road_name)[0].strip()
    cands = []
    for w in ways:
        nm = w['name']
        # 精确 core 或互相包含
        if nm == core or core == nm or core in nm or nm in core:
            cands.append(w)
    if not cands:
        return None
    # 按长度降序，取前若干条拼接
    cands.sort(key=lambda w: len(w['pts']), reverse=True)
    # 只取最长的 1-3 条，避免同名不同段混入
    cands = cands[:3]
    pts = []
    for w in cands:
        seg = w['pts']
        # 方向对齐：如果 seg 起点更接近 pts 终点，则正向；否则反向
        if pts and dist(seg[0], pts[-1]) > dist(seg[-1], pts[-1]):
            seg = seg[::-1]
        pts.extend(seg)
    return pts

def rdp(points, eps=0.00002):
    """Douglas-Peucker 抽稀"""
    if len(points) < 3:
        return points
    a, b = points[0], points[-1]
    maxd, idx = 0, 0
    for i, p in enumerate(points[1:-1], 1):
        # 点到线段距离
        dx, dy = b[0]-a[0], b[1]-a[1]
        if dx == 0 and dy == 0:
            d = dist(p, a)
        else:
            t = max(0, min(1, ((p[0]-a[0])*dx + (p[1]-a[1])*dy)/(dx*dx+dy*dy)))
            proj = (a[0]+t*dx, a[1]+t*dy)
            d = dist(p, proj)
        if d > maxd:
            maxd, idx = d, i
    if maxd > eps:
        return rdp(points[:idx+1], eps)[:-1] + rdp(points[idx:], eps)
    return [a, b]

def build_ring(roads, ways, eps=0.00002):
    """roads: 通告道路名列表（按顺序）。返回 segments/ring（GCJ-02 lat,lng）。"""
    matched = []
    missing = []
    for name in roads:
        pts = match_road(ways, name)
        if pts and len(pts) >= 2:
            matched.append({'name': name, 'pts': pts})
        else:
            missing.append(name)
    if len(matched) < 3:
        return None, missing

    # WGS-84 -> GCJ-02；wgs2gcj 入参 (lng,lat) 返回 (gcj_lng, gcj_lat)
    for m in matched:
        conv = [wgs2gcj(p[1], p[0]) for p in m['pts']]  # -> (gcj_lng, gcj_lat)
        m['pts'] = [[lat, lng] for lng, lat in conv]  # 统一为 (lat,lng)

    # 按通告顺序连接：相邻道路取最近端点直连
    segments = []
    ordered = []
    prev = matched[0]['pts'][:]
    for i in range(1, len(matched)):
        nxt = matched[i]['pts'][:]
        # 决定 nxt 方向：让其起点靠近 prev 终点
        if dist(nxt[0], prev[-1]) > dist(nxt[-1], prev[-1]):
            nxt = nxt[::-1]
        # 直连：prev 终点 -> nxt 起点（中间点由两端点直接相连）
        bridge = [prev[-1], nxt[0]]
        ordered.append({'name': matched[i-1]['name'], 'pts': prev, 'mode': 'ROAD'})
        ordered.append({'name': '↳', 'pts': bridge, 'mode': 'DIRECT'})
        prev = nxt
    ordered.append({'name': matched[-1]['name'], 'pts': prev, 'mode': 'ROAD'})
    # 闭合：最后一点连回第一点
    ordered.append({'name': '↳闭合', 'pts': [prev[-1], matched[0]['pts'][0]], 'mode': 'DIRECT'})

    ring = []
    for seg in ordered:
        pts = rdp(seg['pts'], eps) if seg['mode'] == 'ROAD' else seg['pts']
        seg['path'] = [[round(p[0], 6), round(p[1], 6)] for p in pts]
        for p in seg['path']:
            if ring and ring[-1] == p:
                continue
            ring.append(p)
    # 面积（近似，km²）
    area = 0.0
    for i in range(len(ring)):
        j = (i+1) % len(ring)
        area += ring[i][1]*ring[j][0] - ring[j][1]*ring[i][0]
    area = abs(area)/2 * 111**2 * math.cos(math.radians(sum(p[0] for p in ring)/len(ring)))
    return {'segments': [{k: s[k] for k in ('name','path','mode')} for s in ordered],
            'ring': ring, 'meta': {'points': len(ring), 'area_km2': round(area,1),
                                   'matched': len(matched), 'total': len(roads)}}, missing
