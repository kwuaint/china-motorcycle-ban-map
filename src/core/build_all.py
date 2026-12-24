# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import boot
"""批量生成城市禁摩页面。
输入: data/g*.json 汇总
输出: out/<pinyin>.html + out/index.html 汇总 + quality_report.json
"""
import json, glob, os, sys, re, time
sys.path.insert(0, boot.SRC)
from geometry import fetch_network, build_ring, wgs2gcj
from cities_geo import CITY_GEO, bbox
from render import render

DATA_DIR = boot.DATA_DIR
OUT_DIR = boot.OUT_DIR
CACHE_DIR = boot.CACHE_DIR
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
 '唐山':'tangshan',
 '秦皇岛':'qinhuangdao',
 '邯郸':'handan',
 '邢台':'xingtai',
 '保定':'baoding',
 '张家口':'zhangjiakou',
 '承德':'chengde',
 '沧州':'cangzhou',
 '廊坊':'langfang',
 '衡水':'hengshui',
 '辛集':'xinji',
 '定州':'dingzhou',
 '大同':'datong',
 '阳泉':'yangquan',
 '长治':'zhangzhi',
 '晋城':'jincheng',
 '朔州':'shuozhou',
 '晋中':'jinzhong',
 '运城':'yuncheng',
 '忻州':'xinzhou',
 '临汾':'linfen',
 '吕梁':'lvliang',
 '包头':'baotou',
 '乌海':'wuhai',
 '赤峰':'chifeng',
 '通辽':'tongliao',
 '呼伦贝尔':'hulunbeier',
 '巴彦淖尔':'bayannaoer',
 '乌兰察布':'wulanchabu',
 '乌兰浩特':'wulanhaote',
 '鞍山':'anshan',
 '抚顺':'fushun',
 '本溪':'benxi',
 '丹东':'dandong',
 '锦州':'jinzhou',
 '营口':'yingkou',
 '阜新':'fuxin',
 '辽阳':'liaoyang',
 '盘锦':'panjin',
 '铁岭':'tieling',
 '朝阳':'zhaoyang',
 '葫芦岛':'huludao',
 '吉林':'jilin',
 '四平':'siping',
 '辽源':'liaoyuan',
 '通化':'tonghua',
 '白山':'baishan',
 '松原':'songyuan',
 '白城':'baicheng',
 '延吉':'yanji',
 '齐齐哈尔':'qiqihaer',
 '鸡西':'jixi',
 '鹤岗':'hegang',
 '双鸭山':'shuangyashan',
 '大庆':'daqing',
 '伊春':'yichun_hl',
 '佳木斯':'jiamusi',
 '七台河':'qitaihe',
 '牡丹江':'mudanjiang',
 '黑河':'heihe',
 '绥化':'suihua',
 '淄博':'zibo',
 '枣庄':'zaozhuang',
 '东营':'dongying',
 '济宁':'jining',
 '泰安':'taian',
 '威海':'weihai',
 '日照':'rizhao',
 '临沂':'linyi',
 '德州':'dezhou',
 '聊城':'liaocheng',
 '滨州':'binzhou',
 '菏泽':'heze',
 '连云港':'lianyungang',
 '淮安':'huaian',
 '盐城':'yancheng',
 '镇江':'zhenjiang',
 '泰州':'taizhou_js',
 '宿迁':'suqian',
 '湖州':'huzhou',
 '衢州':'quzhou',
 '舟山':'zhoushan',
 '丽水':'lishui',
 '芜湖':'wuhu',
 '蚌埠':'bengbu',
 '淮南':'huainan',
 '马鞍山':'maanshan',
 '淮北':'huaibei',
 '铜陵':'tongling',
 '安庆':'anqing',
 '黄山':'huangshan',
 '滁州':'chuzhou',
 '阜阳':'fuyang',
 '宿州':'suzhou_ah',
 '六安':'luan',
 '亳州':'bozhou',
 '池州':'chizhou',
 '宣城':'xuancheng',
 '莆田':'putian',
 '三明':'sanming',
 '漳州':'zhangzhou',
 '南平':'nanping',
 '龙岩':'longyan',
 '宁德':'ningde',
 '景德镇':'jingdezhen',
 '萍乡':'pingxiang',
 '九江':'jiujiang',
 '新余':'xinyu',
 '鹰潭':'yingtan',
 '赣州':'ganzhou',
 '吉安':'jian',
 '宜春':'yichun_jx',
 '抚州':'fuzhou_jx',
 '上饶':'shangrao',
 '开封':'kaifeng',
 '洛阳':'luoyang',
 '平顶山':'pingdingshan',
 '安阳':'anyang',
 '鹤壁':'hebi',
 '新乡':'xinxiang',
 '焦作':'jiaozuo',
 '濮阳':'puyang',
 '许昌':'xuchang',
 '漯河':'tahe',
 '三门峡':'sanmenxia',
 '南阳':'nanyang',
 '商丘':'shangqiu',
 '周口':'zhoukou',
 '驻马店':'zhumadian',
 '黄石':'huangshi',
 '十堰':'shiyan',
 '宜昌':'yichang',
 '襄阳':'xiangyang',
 '鄂州':'ezhou',
 '荆门':'jingmen',
 '孝感':'xiaogan',
 '荆州':'jingzhou',
 '黄冈':'huanggang',
 '咸宁':'xianning',
 '随州':'suizhou',
 '恩施':'enshi',
 '株洲':'zhuzhou',
 '湘潭':'xiangtan',
 '衡阳':'hengyang',
 '邵阳':'shaoyang',
 '岳阳':'yueyang',
 '常德':'changde',
 '张家界':'zhangjiajie',
 '益阳':'yiyang',
 '郴州':'chenzhou',
 '永州':'yongzhou',
 '怀化':'huaihua',
 '娄底':'loudi',
 '吉首':'jishou',
 '汕头':'shantou',
 '韶关':'shaoguan',
 '湛江':'zhanjiang',
 '肇庆':'zhaoqing',
 '江门':'jiangmen',
 '茂名':'maoming',
 '梅州':'meizhou',
 '汕尾':'shanwei',
 '河源':'heyuan',
 '阳江':'yangjiang',
 '清远':'qingyuan',
 '潮州':'chaozhou',
 '揭阳':'jieyang',
 '云浮':'yunfu',
 '柳州':'liuzhou',
 '桂林':'guilin',
 '梧州':'wuzhou',
 '北海':'beihai',
 '防城港':'fangchenggang',
 '钦州':'qinzhou',
 '贵港':'guigang',
 '玉林':'yulin_gx',
 '百色':'baise',
 '贺州':'hezhou',
 '河池':'hechi',
 '来宾':'laibin',
 '崇左':'chongzuo',
 '三亚':'sanya',
 '儋州':'danzhou',
 '自贡':'zigong',
 '攀枝花':'panzhihua',
 '泸州':'luzhou',
 '德阳':'deyang',
 '广元':'guangyuan',
 '遂宁':'suining',
 '内江':'neijiang',
 '乐山':'leshan',
 '南充':'nanchong',
 '眉山':'meishan',
 '宜宾':'yibin',
 '广安':'guangan',
 '达州':'dazhou',
 '雅安':'yaan',
 '巴中':'bazhong',
 '资阳':'ziyang',
 '西昌':'xichang',
 '六盘水':'liupanshui',
 '遵义':'zunyi',
 '安顺':'anshun',
 '毕节':'bijie',
 '铜仁':'tongren',
 '兴义':'xingyi',
 '凯里':'kaili',
 '都匀':'duyun',
 '曲靖':'qujing',
 '玉溪':'yuxi',
 '保山':'baoshan',
 '昭通':'zhaotong',
 '丽江':'lijiang',
 '普洱':'puer',
 '临沧':'lincang',
 '楚雄':'chuxiong',
 '蒙自':'mengzi',
 '文山':'wenshan',
 '景洪':'jinghong',
 '大理':'dali',
 '铜川':'tongchuan',
 '宝鸡':'baoji',
 '咸阳':'xianyang',
 '渭南':'weinan',
 '延安':'yanan',
 '汉中':'hanzhong',
 '榆林':'yulin_sx',
 '安康':'ankang',
 '商洛':'shangluo',
 '金昌':'jinchang',
 '白银':'baiyin',
 '天水':'tianshui',
 '武威':'wuwei',
 '张掖':'zhangye',
 '平凉':'pingliang',
 '酒泉':'jiuquan',
 '庆阳':'qingyang',
 '定西':'dingxi',
 '陇南':'longnan',
 '临夏':'linxia',
 '海东':'haidong',
 '石嘴山':'shizuishan',
 '吴忠':'wuzhong',
 '固原':'guyuan',
 '中卫':'zhongwei',
 '昌吉':'changji',
 '库尔勒':'kuerle',
 '阿克苏':'akesu',
 '喀什':'kashi',
 '和田':'hetian',
 '伊宁':'yining',
 '石河子':'shihezi',
 '绵阳':'mianyang',
 '香格里拉':'xianggelila',
 '合作':'hezuo',
 '香港':'xianggang',
 '澳门':'aomen',
 '台北':'taibei',
 '新北':'xinbei',
 '桃园':'taoyuan',
 '台中':'taizhong',
 '台南':'tainan',
 '高雄':'gaoxiong',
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
    # 新增城市（第三方汇总、未逐城核实）：统一加“示意 + 待核实”标注
    if c.get('_new'):
        overrides = dict(overrides)
        lvl = c.get('_level', '')
        overrides.setdefault('boundary_badge', '示意图 · 待核实')
        overrides.setdefault('legend',
            '紫红色圆圈为该城市的示意范围（非真实禁摩边界）。%s等级：%s'
            % (lvl, c.get('area_desc', '')[:60]))
        overrides.setdefault('disclaimer',
            '【待核实】本城政策信息来源为第三方汇总手册（截至2026年2月），非官方逐城核实。'
            '图中圆圈仅为城市位置的示意，不代表真实禁摩范围、边界或方向。'
            '具体是否禁摩、禁行区域、时段、车型与例外情形，请以当地公安机关交通管理部门'
            '最新通告和现场禁令标志为准。本页不具法定效力，不构成通行建议。')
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
    mode = ring_data['meta'].get('mode', 'road')
    if mode == 'line':
        display_title = city + '禁摩/限行路段'
    elif mode == 'none' and not has_ban:
        display_title = city + '不禁摩 · 通行说明'
    elif mode == 'none' and has_ban:
        display_title = city + '禁摩规定 · 说明页'
    else:
        display_title = city + '禁摩区域'
    clean_status = status.replace('非闭合禁摩面', '线状路段（不构成面）')
    data = {
        'city': city,
        'title': display_title,
        'h1': display_title,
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
        'status_text': clean_status + ' · 供参考，非权威边界',
        'sources': sources,
        'landmarks': [],
        'ring_data': ring_data,
        'credit': '底图：腾讯地图 · GCJ-02 · ' + clean_status,
    }
    data.update(overrides)
    if mode == 'line':
        data['boundary_badge'] = '线状禁摩/限行路段 · 不闭合'
        data['toggle_road'] = '禁摩/限行路段'
        data['roads_heading'] = '通告中的禁摩/限行路段'
    elif mode == 'none':
        data['boundary_badge'] = '说明页 · 不绘制范围'
        data['roads_heading'] = '通告内容与限制说明'
    else:
        data['toggle_road'] = '边界道路'
        data['roads_heading'] = '通告中的边界道路 / 区域'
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
