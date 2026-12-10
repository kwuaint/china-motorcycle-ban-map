# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import _boot
"""批量生成城市禁摩页面。
输入: data/g*.json 汇总
输出: out/<pinyin>.html + out/index.html 汇总 + quality_report.json
"""
import json, glob, os, sys, re, time
sys.path.insert(0, _boot.SRC)
from geometry import fetch_network, build_ring, wgs2gcj
from cities_geo import CITY_GEO, bbox
from render import render

DATA_DIR = _boot.DATA_DIR
OUT_DIR = _boot.OUT_DIR
CACHE_DIR = _boot.CACHE_DIR
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

# 离线模式（--offline）：跳过路网抓取，直接生成示意版
OFFLINE = False

# 城市拼音文件名
PINYIN = {
 '北京':'beijing','上海':'shanghai','广州':'guangzhou','深圳':'shenzhen','杭州':'hangzhou',
 '成都':'chengdu','南京':'nanjing','武汉':'wuhan','重庆':'chongqing','苏州':'suzhou','天津':'tianjin',
 '长沙':'changsha','青岛':'qingdao','西安':'xian','郑州':'zhengzhou','合肥':'hefei','宁波':'ningbo',
 '无锡':'wuxi','济南':'jinan','福州':'fuzhou','厦门':'xiamen','东莞':'dongguan','佛山':'foshan',
 '大连':'dalian','沈阳':'shenyang','昆明':'kunming','南昌':'nanchang','哈尔滨':'haerbin','泉州':'quanzhou',
 '常州':'changzhou','南通':'nantong','烟台':'yantai','温州':'wenzhou','长春':'changchun',
 '南宁':'nanning','贵阳':'guiyang','石家庄':'shijiazhuang','太原':'taiyuan','珠海':'zhuhai',
 '嘉兴':'jiaxing','金华':'jinhua','绍兴':'shaoxing','潍坊':'weifang','徐州':'xuzhou',
 '惠州':'huizhou','台州':'taizhou','呼和浩特':'huhehaote','乌鲁木齐':'wulumuqi','扬州':'yangzhou',
 '中山':'zhongshan','海口':'haikou','拉萨':'lasa','兰州':'lanzhou','西宁':'xining','银川':'yinchuan',
}

def load_cities():
    seen = {}
    for f in sorted(glob.glob(os.path.join(DATA_DIR, 'g*.json'))):
        try:
            for c in json.load(open(f, encoding='utf-8')):
                seen[c['city']] = c  # 后来的覆盖（长沙用 g5 精炼版）
        except Exception as e:
            print('WARN load', f, e)
    return list(seen.values())

def slug(city):
    return PINYIN.get(city, 'city_' + str(abs(hash(city)) % 10000))

def fallback_ring(city):
    """无法用道路围成环时，生成一个以城市中心为圆心的示意小环（明确标注为示意）。"""
    lat, lng, h = CITY_GEO[city]
    r = h * 0.35
    ring = []
    for i in range(36):
        a = 2 * math.pi * i / 36
        ring.append([round(lat + r*math.sin(a), 6), round(lng + r*math.cos(a), 6)])
    return {'segments': [], 'ring': ring,
            'meta': {'points': len(ring), 'area_km2': 0, 'mode': 'schematic', 'matched': 0, 'total': 0}}

import math

def render_city(c, ring_data, status, out, overrides=None):
    """统一渲染：真实路网 / 示意范围 都走这里。"""
    overrides = overrides or {}
    city = c['city']
    has_ban = c.get('has_ban')
    ring = ring_data['ring']
    if ring:
        lats = [p[0] for p in ring]; lngs = [p[1] for p in ring]
        center = [round(sum(lats)/len(lats), 5), round(sum(lngs)/len(lngs), 5)]
    else:
        lat, lng, _h = CITY_GEO[city]
        center = [round(lat, 5), round(lng, 5)]
    schematic = ring_data['meta'].get('mode') == 'schematic'

    sources = []
    if c.get('notice_url'):
        sources.append((c.get('notice_title') or '官方通告', c['notice_url']))
    for u in c.get('sources', [])[:3]:
        if u != c.get('notice_url'):
            sources.append(('补充来源', u))

    roads_text = c.get('area_desc') or ('、'.join(c.get('roads', [])) + ' 相关道路')
    btype = c.get('boundary_type') or ''
    if not has_ban or btype == 'none':
        schem_reason = '该市无明确禁摩合围区'
    elif btype == 'road_list':
        schem_reason = '路网数据源暂不可用'
    elif btype == 'ring_road':
        schem_reason = '该市按环路/快速路管理，无单一合围道路清单'
    else:
        schem_reason = '该市按行政区全域管理，无合围道路清单'
    data = {
        'city': city,
        'title': city + '禁摩区域',
        'has_ban': bool(has_ban),
        'center': center,
        'zoom': 11 if not has_ban else (12 if not schematic else 11),
        'notice_no': (c.get('notice_title') or '以官方通告为准')[:40],
        'badge_hot': '中心城区禁摩' if has_ban else '已解禁 / 无禁摩区',
        'boundary_badge': c.get('boundary_type', '').replace('road_list','通告道路合围').replace('ring_road','环路/快速路').replace('admin_area','行政区全域').replace('none','无合围区'),
        'legend': ('该市无明确禁摩合围区，本页不绘制禁摩范围。' if not has_ban else
                   ('紫红色线为禁摩区域边界，闭合形成禁摩合围面。' if not schematic else
                    ('当前为城市示意范围（%s），不代表真实禁摩边界。' % schem_reason))),
        'legend_sub': ('已解禁 / 无禁摩区，以下为通告与通行说明。' if not has_ban else '例外情形以官方通告为准。'),
        'roads_text': roads_text,
        'disclaimer': ('%s。本页不绘制禁摩范围，仅提供通告与通行说明；内容已核实，但不构成通行建议，以现场标志和警方最新通告为准。' % schem_reason
                       if not has_ban else
                       ('本图为技术性重建，边界由通告道路名在 OpenStreetMap 路网上自动匹配生成，未经逐路口人工核对，可能存在偏差；不具法定效力，以现场标志和警方最新通告为准。'
                        if not schematic else
                        ('%s。图中虚线范围为城市示意，不代表真实边界；本页的通告内容、道路清单与来源链接均已核实，可作信息参考，但不构成通行建议，以现场标志和警方最新通告为准。' % schem_reason))),
        'status_text': status + ' · 供参考，非权威边界',
        'sources': sources,
        'landmarks': [],
        'ring_data': ring_data,
        'credit': '底图：腾讯地图 · GCJ-02 · ' + status,
    }
    data.update(overrides)
    n = render(data, out)
    return {'bytes': n, 'status': status, 'points': len(ring),
            'mode': ring_data['meta'].get('mode', 'road'),
            'matched': ring_data['meta'].get('matched', 0),
            'total': ring_data['meta'].get('total', 0),
            'missing': ring_data['meta'].get('missing', [])}


def build_city(c, force=False):
    city = c['city']
    out = os.path.join(OUT_DIR, slug(city) + '.html')
    if os.path.exists(out) and not force:
        return 'skip', os.path.basename(out), None
    if city not in CITY_GEO:
        return 'nogeo', city, None

    btype = c.get('boundary_type')
    has_ban = c.get('has_ban')

    # 已解禁/无禁摩：生成说明页，不绘制任何“禁摩范围”
    if not has_ban or btype == 'none':
        ring_data = {'segments': [], 'ring': [],
                     'meta': {'points': 0, 'area_km2': 0, 'mode': 'none', 'matched': 0, 'total': 0}}
        detail = render_city(c, ring_data, '该市无现行禁摩合围区（已解禁 / 未检索到禁摩通告）', out)
        return 'ok', os.path.basename(out), detail

    cache = os.path.join(CACHE_DIR, slug(city) + '.json')
    # 离线模式：不访问路网数据源，直接生成示意版
    if OFFLINE:
        ring_data = fallback_ring(city)
        detail = render_city(c, ring_data, '示意版 · 路网数据源恢复后将替换为真实边界', out)
        return 'fallback', os.path.basename(out), detail
    # 熔断：连续 3 次路网抓取失败后，跳过网络尝试，直接降级
    if getattr(build_city, '_fail_streak', 0) >= 3:
        ring_data = fallback_ring(city)
        detail = render_city(c, ring_data, '路网数据源暂不可用 · 显示城市示意范围', out)
        return 'fallback', os.path.basename(out), detail
    try:
        ways = fetch_network(bbox(city), cache_path=cache)
        build_city._fail_streak = 0
    except Exception as e:
        build_city._fail_streak = getattr(build_city, '_fail_streak', 0) + 1
        print('  FETCH FAIL -> fallback', city, str(e)[:60], flush=True)
        ring_data = fallback_ring(city)
        detail = render_city(c, ring_data, '路网数据源暂不可用 · 显示城市示意范围', out)
        return 'fallback', os.path.basename(out), detail

    # 提取道路名（去掉括号说明与方向描述）
    roads = []
    for r in c.get('roads', []):
        core = re.split(r'[（(]', r)[0].strip()
        if core and core not in roads:
            roads.append(core)
    ring, missing = build_ring(roads, ways)
    if ring and ring['meta']['matched'] >= 3:
        ring_data = ring
        ring_data['meta']['missing'] = missing
        status = '按通告道路名匹配 OSM 路网 · 匹配 %d/%d 段' % (
            ring['meta']['matched'], ring['meta']['total'])
    else:
        ring_data = fallback_ring(city)
        status = '未匹配到足够道路 · 显示城市示意范围（非真实边界）'
    detail = render_city(c, ring_data, status, out)
    return 'ok', os.path.basename(out), detail

if __name__ == '__main__':
    force = '--force' in sys.argv
    OFFLINE = '--offline' in sys.argv
    only = None
    if '--only' in sys.argv:
        only = sys.argv[sys.argv.index('--only')+1]
    cities = load_cities()
    print('cities', len(cities))
    report = []
    for c in cities:
        if only and c['city'] != only:
            continue
        r = build_city(c, force=force)
        print('%-4s %-8s %s' % (r[0], c['city'], r[1]))
        report.append({'city': c['city'], 'result': r[0], 'file': r[1], 'detail': r[2]})
    json.dump(report, open(os.path.join(OUT_DIR, 'quality_report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('report saved')
