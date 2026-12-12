#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""北京二/三/四/五环主路：把 OSM 中所有主路链都画出来，不再只取最长一条。

OSM 中环路主路按方向、按立交、按名称被切成大量 way；旧版 draw_lines.py
只取每条路最长的一条 stitch 链，导致四环只剩 13 km。这里按 highway 等级
过滤出主路（trunk / motorway，排除辅路与匝道），stitch 后保留所有 >=0.5 km
的链，保证整条环路完整绘制；其余长安街与棋盘街巷仍沿用 draw_lines.py 的数据。
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE, 'src'))
import boot  # noqa: F401

import realgeo as R
from cities_geo import bbox
from geometry import rdp, wgs2gcj
from draw_lines import fetch_ways, gcj_path, CITIES, SMALL_BBOX

# 环路 -> (OSM highway 等级, 保留的最短链 km, 标签)
RINGS = [
    ('二环', 'trunk', 8.0, '二环主路'),
    ('三环', 'trunk', 0.5, '三环主路'),
    ('四环', 'trunk', 0.5, '四环主路'),
    ('五环', 'motorway', 0.5, '五环主路'),
]
EXCLUDE = ('辅路', '匝道', '训练场')


def build():
    # 复用 draw_lines 抓取时用的 bbox 与核心词缓存
    old_specs = CITIES['北京']
    cores = []
    for _label, cs, _min, _max in old_specs:
        for c in cs:
            core = '@' + c[1:] if c.startswith('@') else R.core_of(c)[0]
            if core and core not in cores:
                cores.append(core)
    b = SMALL_BBOX.get('北京', bbox('北京'))
    ways = fetch_ways('北京', b, cores)
    print('ways', len(ways), flush=True)

    line_data = json.load(open(os.path.join(boot.ROOT, '_lines_bj.json'), encoding='utf-8'))
    # 先丢掉旧版环路段，保留非环路部分
    ring_labels = {x[3] for x in RINGS}
    keep = [s for s in line_data['segments'] if s['name'] not in ring_labels]

    ring_segments = []
    for ring, hw, min_km, label in RINGS:
        matched = [w for w in ways
                   if ring in w['name'] and w['highway'] == hw
                   and not any(x in w['name'] for x in EXCLUDE)]
        chains = R.stitch(matched)
        kept = 0
        total = 0.0
        for ch in chains:
            km = R.plen(ch['pts']) / 1000.0
            if km < min_km:
                continue
            path = gcj_path(rdp(ch['pts'], 0.000012))
            if len(path) < 2:
                continue
            ring_segments.append({'name': label, 'path': path, 'length_km': round(km, 2)})
            kept += 1
            total += km
        print('%s: %d chains, %.1f km' % (label, kept, total), flush=True)

    # 环路段放在最前面，便于图层辨识
    segments = ring_segments + keep
    meta = {
        'mode': 'line',
        'points': sum(len(s['path']) for s in segments),
        'segments': len(segments),
        'length_km': round(sum(s['length_km'] for s in segments), 1),
        'method': 'OpenStreetMap named mainline chains, WGS-84 to GCJ-02',
    }
    out = os.path.join(boot.ROOT, '_lines_bj.json')
    json.dump({'ring': [], 'segments': segments, 'meta': meta},
              open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    print('->', len(segments), 'segments,', meta['length_km'], 'km', flush=True)


if __name__ == '__main__':
    build()
