#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""为“无闭合禁摩面、但有明确禁摩路段”的城市绘制线状图层。

这些城市保留说明页，不再强行画闭合多边形；但官方通告中明确列出的
禁行道路 / 高架 / 隧道，按 OpenStreetMap 真实路网绘制成线段。

输出：_lines_<slug>.json  {ring: [], segments: [...], meta: {...}}
"""
import hashlib
import json
import os
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE, 'src'))
import boot  # noqa: F401

import realgeo as R
from cities_geo import CITY_GEO, bbox
from geometry import rdp, wgs2gcj

CACHE_DIR = os.path.join(boot.ROOT, 'network_cache', 'lines')
os.makedirs(CACHE_DIR, exist_ok=True)

# 每个 spec: (地图标签, 用于 OSM name 正则的核心词列表, 最短链 km, 最多取几条链)
CITIES = {
    '北京': [
        ('二环主路', ['二环'], 8, 1),
        ('三环主路', ['三环'], 8, 1),
        ('四环主路', ['四环'], 10, 1),
        ('五环主路', ['五环'], 10, 1),
        ('长安街及其延长线', ['长安', '复兴', '建国'], 2, 2),
        ('广场东侧路', ['广场东'], 0.2, 1),
        ('广场西侧路', ['广场西'], 0.2, 1),
        ('人大会堂西路', ['人大会堂西'], 0.2, 1),
        ('府右街', ['府右'], 0.3, 1),
        ('南长街', ['南长'], 0.2, 1),
        ('北长街', ['北长'], 0.2, 1),
        ('南池子大街', ['南池子'], 0.2, 1),
        ('北池子大街', ['北池子'], 0.2, 1),
        ('西四东大街', ['西四东'], 0.2, 1),
        ('西安门大街', ['西安门'], 0.2, 1),
        ('西黄城根北街', ['西黄城根北'], 0.2, 1),
        ('西黄城根南街', ['西黄城根南'], 0.2, 1),
    ],
    '西安': [
        ('东三环（主路禁行）', ['东三环'], 3, 1),
        ('西三环（主路禁行）', ['西三环'], 3, 1),
        ('南三环东段（主路禁行）', ['南三环'], 2, 2),
        ('北三环（分车型限速）', ['北三环'], 3, 1),
        ('灞河东路（22:00—6:00，≥400CC）', ['灞河东路'], 1, 1),
        ('河堤路（22:00—6:00，≥400CC）', ['河堤路'], 1, 1),
        ('欧亚大道（22:00—6:00，≥400CC）', ['欧亚大道'], 1, 1),
        ('太华北路（22:00—6:00，≥400CC）', ['太华北路'], 1, 1),
        ('北辰大道（22:00—6:00，≥400CC）', ['北辰大道'], 1, 1),
        ('北关正街—未央路（22:00—6:00，≥400CC）', ['北关正街', '未央路'], 1, 2),
    ],
    '济南': [
        ('二环南高架快速路', ['二环南高架', '二环南路高架'], 3, 1),
        ('北园高架', ['北园高架'], 3, 1),
        ('工业北路高架', ['工业北路高架', '工业北路快速路'], 3, 1),
        ('顺河高架', ['顺河高架'], 3, 1),
        ('二环东路高架', ['二环东路高架', '二环东高架'], 3, 1),
        ('工业北路快速路东延（郭店立交—大正路）', ['工业北路'], 3, 1),
        ('泉城路步行街（限时禁行）', ['泉城路'], 0.3, 1),
    ],
    '西宁': [
        ('东关大街（7:00—21:00）', ['东关大街'], 0.5, 1),
        ('东大街（7:00—21:00）', ['东大街'], 0.5, 1),
        ('西大街（7:00—21:00）', ['西大街'], 0.5, 1),
        ('黄河路（7:00—21:00）', ['黄河路'], 0.5, 1),
        ('凤凰山快速路（高架/隧道 24h）', ['凤凰山'], 1, 1),
        ('同仁路高架桥（24h）', ['同仁路高架'], 0.5, 1),
        ('昆仑路高架桥（24h）', ['昆仑路高架'], 0.5, 1),
        ('共和路高架桥（24h）', ['共和路高架'], 0.5, 1),
        ('海湖路高架桥（24h）', ['海湖路高架'], 0.5, 1),
        ('湟水路高架桥（24h）', ['湟水路高架'], 0.5, 1),
        ('峡口路高架桥（24h）', ['峡口路高架'], 0.5, 1),
    ],
    # 乌鲁木齐现行官方口径：河滩快速路辅道可通行，主路靠右可通行；
    # 禁行的是城市高架桥、隧道等，因此不把河滩快速路画成禁摩路段。
    '乌鲁木齐': [
        ('外环路高架（24h）', ['外环路高架'], 1, 2),
        ('西山快速路（24h）', ['西山快速路'], 1, 1),
        ('东进场路高架（24h）', ['东进场路高架'], 1, 1),
        ('克拉玛依路高架（24h）', ['克拉玛依路高架'], 1, 1),
        ('温泉路高架（24h）', ['温泉路高架'], 0.5, 1),
        ('雅玛里克山隧道（24h）', ['雅玛里克山隧道'], 0.3, 1),
        ('卫星路隧道（24h）', ['卫星路隧道'], 0.3, 1),
        ('石火山隧道（24h）', ['石火山隧道'], 0.3, 1),
        ('雪莲山隧道（24h）', ['雪莲山隧道'], 0.3, 1),
    ],
    '重庆': [
        ('内环快速路', ['内环快速'], 3, 2),
        ('机场快速路', ['机场快速'], 2, 1),
        ('渝都大道（全天禁摩）', ['渝都大道'], 1, 1),
        ('南滨路（22:00—06:00）', ['南滨路'], 1, 1),
        ('金开大道西段（夜间噪声限行）', ['金开大道'], 1, 1),
        ('金州大道（夜间噪声限行）', ['金州大道'], 1, 1),
    ],
    '金华': [
        ('一环快速路（全天禁摩）', ['环城东路', '环城南路', '环城西路', '环城北路'], 1, 4),
        ('罗电线（20:00—06:00，≥250CC）', ['罗电线'], 0.5, 1),
        ('新朝线（20:00—06:00，≥250CC）', ['新朝线'], 0.5, 1),
        ('金九线（20:00—06:00，≥250CC）', ['金九线'], 0.5, 1),
        ('赤黄公路婺城段（20:00—06:00，≥250CC）', ['赤黄'], 0.5, 1),
    ],
    '台州': [
        ('白云山中路（300ml+ 分时段）', ['白云山中路'], 0.3, 1),
        ('市府大道（300ml+ 分时段）', ['市府大道'], 0.5, 1),
        ('枫南路（300ml+ 分时段）', ['枫南路'], 0.3, 1),
        ('县前街（300ml+ 分时段）', ['县前街'], 0.3, 1),
        ('文化路（300ml+ 分时段）', ['文化路'], 0.3, 1),
        ('南官大道（300ml+ 分时段）', ['南官大道'], 0.3, 1),
        ('双水路（300ml+ 分时段）', ['双水路'], 0.3, 1),
        ('内环快速路主线（全天禁摩）', ['内环快速'], 1, 2),
        ('一江山大道主线（全天禁摩）', ['一江山大道'], 1, 1),
    ],
    '潍坊': [
        ('宝通街高架路（禁摩，地面可通行）', ['@宝通街高架'], 1, 1),
    ],
    '拉萨': [
        ('雅叶高速拉林段（高速禁摩）', ['雅叶'], 2, 2),
        ('林拉公路（高速禁摩）', ['林拉'], 2, 2),
    ],
    '银川': [
        ('京藏高速（高速禁摩）', ['京藏'], 2, 2),
        ('银川绕城高速（高速禁摩）', ['银川绕城'], 2, 2),
        ('乌玛高速（高速禁摩）', ['乌玛'], 2, 2),
        ('青银高速（高速禁摩）', ['青银'], 2, 1),
        ('银昆高速（高速禁摩）', ['银昆'], 2, 1),
    ],
}


def fetch_ways(city, bbox_tuple, cores):
    """按道路核心名抓取 OSM way，带缓存。"""
    cores = [c for c in dict.fromkeys(cores) if c]
    key = hashlib.md5(('v1|%s|%s|%s' % (city, bbox_tuple, '|'.join(cores))).encode()).hexdigest()[:16]
    cache = os.path.join(CACHE_DIR, '%s_%s.json' % (city, key))
    if os.path.exists(cache):
        with open(cache, encoding='utf-8') as f:
            return json.load(f)

    s, w, n, e = bbox_tuple
    elements = []
    for i in range(0, len(cores), 8):
        part = cores[i:i + 8]
        pat = '|'.join(R._re_escape(c[1:] if c.startswith('@') else c) for c in part)
        q = ('[out:json][timeout:180];'
             'way["highway"~"%s"]["name"~"%s"](%s,%s,%s,%s);out geom;'
             % (R.HIGHWAY_RE, pat, s, w, n, e))
        got = []
        for attempt in range(4):
            d = R.overpass(q, timeout=240, retries=2)
            got = d.get('elements', [])
            if got:
                break
            print('    chunk %d empty, retry %d' % (i // 8 + 1, attempt + 1), flush=True)
            time.sleep(3 + attempt * 4)
        elements.extend(got)
        print('    chunk %d: %d ways' % (i // 8 + 1, len(got)), flush=True)

    ways = []
    seen = set()
    for el in elements:
        if el['id'] in seen:
            continue
        tags = el.get('tags') or {}
        geom = el.get('geometry') or []
        nodes = el.get('nodes') or []
        if len(geom) < 2 or len(nodes) != len(geom):
            continue
        seen.add(el['id'])
        ways.append({
            'id': el['id'],
            'name': tags.get('name', ''),
            'highway': tags.get('highway', ''),
            'nodes': nodes,
            'pts': [[g['lat'], g['lon']] for g in geom],
        })
    with open(cache, 'w', encoding='utf-8') as f:
        json.dump(ways, f, ensure_ascii=False)
    return ways


def gcj_path(pts):
    path = []
    for lat, lng in pts:
        glng, glat = wgs2gcj(lng, lat)
        path.append([round(glat, 6), round(glng, 6)])
    return path


SMALL_BBOX = {
    '乌鲁木齐': (43.65, 87.45, 43.98, 87.85),
    '潍坊': (36.65, 118.95, 36.80, 119.35),
    '拉萨': (29.55, 90.95, 29.80, 91.35),
    '银川': (38.25, 106.10, 38.55, 106.40),
}


def build_city(city, specs, refresh=False):
    b = SMALL_BBOX.get(city, bbox(city))
    cores = []
    for _label, cs, _min, _max in specs:
        for c in cs:
            core = '@' + c[1:] if c.startswith('@') else R.core_of(c)[0]
            if core and core not in cores:
                cores.append(core)
    if refresh:
        cache = os.path.join(CACHE_DIR, '%s_%s.json' % (
            city, hashlib.md5(('v1|%s|%s|%s' % (city, b, '|'.join(cores))).encode()).hexdigest()[:16]))
        if os.path.exists(cache):
            os.remove(cache)
    ways = fetch_ways(city, b, cores)
    print('  ways', len(ways), flush=True)

    segments = []
    for label, cs, min_km, max_chains in specs:
        core_list = [('@' + c[1:] if c.startswith('@') else R.core_of(c)[0]) for c in cs]
        matched = [w for w in ways if any(
            (c[1:] in w['name']) if c.startswith('@') else R.ways_match(w['name'], c)
            for c in core_list)]
        chains = R.stitch(matched)
        chains.sort(key=lambda c: -R.plen(c['pts']))
        used = 0
        for chain in chains:
            length_km = R.plen(chain['pts']) / 1000.0
            if length_km < min_km:
                continue
            path = gcj_path(rdp(chain['pts'], 0.000012))
            if len(path) < 2:
                continue
            segments.append({
                'name': label,
                'path': path,
                'length_km': round(length_km, 2),
            })
            used += 1
            if used >= max_chains:
                break
        if not used:
            print('    !! no segment for', label, flush=True)

    meta = {
        'mode': 'line',
        'points': sum(len(s['path']) for s in segments),
        'segments': len(segments),
        'length_km': round(sum(s['length_km'] for s in segments), 1),
        'method': 'OpenStreetMap named road chains, WGS-84 to GCJ-02',
    }
    out = os.path.join(boot.ROOT, '_lines_%s.json' % {'北京': 'bj', '西安': 'xa', '济南': 'jn',
                                                      '西宁': 'xn', '乌鲁木齐': 'wlmq', '重庆': 'cq',
                                                      '金华': 'jhua', '台州': 'tz', '潍坊': 'wf',
                                                      '拉萨': 'ls', '银川': 'yc'}[city])
    json.dump({'ring': [], 'segments': segments, 'meta': meta},
              open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    print('  ->', os.path.basename(out), len(segments), 'segments,', meta['length_km'], 'km', flush=True)


def main():
    only = sys.argv[1:]
    for city, specs in CITIES.items():
        if only and city not in only:
            continue
        print('##', city, flush=True)
        build_city(city, specs, refresh='--refresh' in only)


if __name__ == '__main__':
    main()
