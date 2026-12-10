# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""批量生成真实边界：逐城尝试 洪水填充 → 求交走线，记录质量结果。
输出 real_results.json：{city: {ok, method, ring, segments, meta, issues, reason, seconds}}
"""
import json, glob, os, sys, time, traceback

import realgeo as R
import floodgeo as F
from cities_geo import bbox

BASE = _boot.ROOT
OUT = os.path.join(BASE, 'real_results.json')


def load_cities():
    seen = {}
    for f in sorted(glob.glob(os.path.join(BASE, 'data', 'g*.json'))):
        for c in json.load(open(f, encoding='utf-8')):
            seen[c['city']] = c
    return seen


def inside_ratio(ring, pt):
    return R.point_in_ring(ring, pt)


def evaluate(res, city, bb):
    """质量门：面积合理 + 城市中心在环内 + 点数够"""
    ring = res['ring']
    area = res['meta'].get('area_km2') or 0
    lat0, lng0, lat1, lng1 = bb
    center = [(lat0 + lat1) / 2, (lng0 + lng1) / 2]
    ok = True
    issues = []
    if not (2 <= area <= 3200):
        ok = False
        issues.append('面积异常 %.1f km²' % area)
    if len(ring) < 20:
        ok = False
        issues.append('边界点数过少 %d' % len(ring))
    if not inside_ratio(ring, center):
        issues.append('城市中心不在环内')
    return ok, issues


def boundary_ways(c, ways):
    """统一使用全部通告道路当墙：环路上的次级道路也能帮助闭合"""
    return ways


def run(city, c, refresh=False):
    bb = bbox(city)
    t0 = time.time()
    rec = {'city': city, 'ok': False, 'reason': '', 'issues': []}
    try:
        ways = R.fetch_city_ways(city, bb, c['roads'], refresh=refresh)
        rec['ways'] = len(ways)
        if not ways:
            rec['reason'] = '未匹配到道路'
            return rec

        walls = boundary_ways(c, ways)
        res, err = F.flood_boundary(city, walls, seed=[(bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2])
        if res:
            ok, issues = evaluate(res, city, bb)
            rec.update(ok=ok, method='flood', ring=res['ring'], segments=res['segments'],
                       meta=res['meta'], issues=issues, roads_used=res.get('roads_used'))
            if not ok:
                rec['reason'] = '洪水填充质量不达标'
                rec['ok'] = False
        else:
            rec['reason'] = '洪水填充失败：' + str(err)

        if not rec['ok']:
            # 退路：逐条求交、沿路走线
            res2, err2 = R.build_ring_from_roads(city, c['roads'], ways)
            if res2:
                ok2, issues2 = evaluate(res2, city, bb)
                gaps = res2['meta'].get('gaps', 0)
                if gaps > 2:
                    ok2 = False
                    issues2.append('%d 处接缝无路可循' % gaps)
                if ok2:
                    rec.update(ok=True, method='ring', ring=res2['ring'],
                               segments=res2['segments'], meta=res2['meta'],
                               issues=issues2)
                    rec['reason'] = ''
                else:
                    rec['alt_issues'] = issues2
                    rec['reason'] = rec['reason'] + '；走线法也未达标：' + '、'.join(issues2)
            else:
                rec['reason'] = rec['reason'] + '；走线法失败：' + str(err2)
    except Exception as ex:
        rec['reason'] = '异常：%s' % ex
        rec['trace'] = traceback.format_exc()[-600:]
    rec['seconds'] = round(time.time() - t0, 1)
    return rec


def main():
    only = sys.argv[1:] or None
    cities = load_cities()
    todo = [k for k, v in cities.items()
            if (v.get('has_ban') and (v.get('boundary_type') in ('road_list', 'ring_road')))]
    if only:
        todo = [k for k in todo if k in only]
    results = {}
    if os.path.exists(OUT):
        results = json.load(open(OUT, encoding='utf-8'))
    log = open(os.path.join(BASE, 'real_build_log.txt'), 'a', encoding='utf-8')
    for i, city in enumerate(todo, 1):
        if city in results and results[city].get('ok'):
            print('[%d/%d] %s 已有结果，跳过' % (i, len(todo), city), flush=True)
            continue
        rec = run(city, cities[city])
        results[city] = rec
        with open(OUT, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False)
        line = '[%d/%d] %-4s %-6s %-5s %5.1fs %s' % (
            i, len(todo), city, 'OK' if rec['ok'] else 'FAIL',
            rec.get('method', '-'), rec['seconds'], rec['reason'][:70])
        print(line, flush=True)
        log.write(line + '\n')
        log.flush()
    ok = sum(1 for r in results.values() if r.get('ok'))
    print('done: %d ok / %d total' % (ok, len(results)), flush=True)


if __name__ == '__main__':
    main()
