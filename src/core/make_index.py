# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import boot
"""生成汇总索引页：按省级行政区分组，列出类型/禁摩状态/数据版本。"""
import json, glob, os, html

HERE = boot.ROOT
OUT = os.path.join(HERE, 'out')
REPORT = os.path.join(OUT, 'quality_report.json')

TYPE_LABEL = {
    'road_list': '通告道路合围',
    'ring_road': '环路 / 快速路',
    'admin_area': '行政区全域',
    'none': '无禁摩 / 已解禁',
}

# 按省级行政区分组（直辖市单列），省内城市按重要性排序
PROVINCES = [
    ('北京市', ['北京']),
    ('上海市', ['上海']),
    ('天津市', ['天津']),
    ('重庆市', ['重庆']),
    ('河北省', ['石家庄']),
    ('山西省', ['太原']),
    ('内蒙古自治区', ['呼和浩特']),
    ('辽宁省', ['沈阳', '大连']),
    ('吉林省', ['长春']),
    ('黑龙江省', ['哈尔滨']),
    ('江苏省', ['南京', '苏州', '无锡', '常州', '南通', '徐州', '扬州']),
    ('浙江省', ['杭州', '宁波', '温州', '嘉兴', '绍兴', '金华', '台州']),
    ('安徽省', ['合肥']),
    ('福建省', ['福州', '厦门', '泉州']),
    ('江西省', ['南昌']),
    ('山东省', ['济南', '青岛', '烟台', '潍坊']),
    ('河南省', ['郑州']),
    ('湖北省', ['武汉']),
    ('湖南省', ['长沙']),
    ('广东省', ['广州', '深圳', '东莞', '佛山', '珠海', '中山', '惠州']),
    ('广西壮族自治区', ['南宁']),
    ('海南省', ['海口']),
    ('四川省', ['成都']),
    ('贵州省', ['贵阳']),
    ('云南省', ['昆明']),
    ('西藏自治区', ['拉萨']),
    ('陕西省', ['西安']),
    ('甘肃省', ['兰州']),
    ('青海省', ['西宁']),
    ('宁夏回族自治区', ['银川']),
    ('新疆维吾尔自治区', ['乌鲁木齐']),
]


def load_data():
    seen = {}
    for f in sorted(glob.glob(os.path.join(boot.DATA_DIR, 'g*.json'))):
        for c in json.load(open(f, encoding='utf-8')):
            seen[c['city']] = c
    return seen


def card_html(city, f, c, r):
    btype = c.get('boundary_type', '')
    has_ban = bool(c.get('has_ban'))
    detail = r.get('detail') or {}
    mode = detail.get('mode', '') if isinstance(detail, dict) else ''
    # 卡片标签按数据来源细分：路段闭环 / 行政区 / 线状路段 / 说明页
    if mode == 'road':
        ver, vcls = '路段闭环区禁摩', 'real'
    elif mode == 'admin':
        ver, vcls = '行政区禁摩', 'real'
    elif mode == 'line':
        ver, vcls = '线状路段禁摩', 'line'
    elif mode == 'none':
        ver, vcls = '说明页', 'free'
    else:
        ver = ('示意版' if has_ban else '说明页')
        vcls = ('schem' if has_ban else 'free')
    status = '禁摩 / 限行' if has_ban else '已解禁 / 无'
    return (
        '<a class="card" href="cities/%s">'
        '<span class="city">%s<i class="ver %s">%s</i></span>'
        '<span class="meta">%s · <b class="%s">%s</b></span>'
        '</a>' % (
            html.escape(f, quote=True), html.escape(city), vcls, ver,
            html.escape(TYPE_LABEL.get(btype, btype)),
            'ok' if has_ban else 'free', html.escape(status))
    )


def main():
    cities = load_data()
    report = {}
    if os.path.exists(REPORT):
        for r in json.load(open(REPORT, encoding='utf-8')):
            report[r['city']] = r

    sections = []
    used = set()
    for prov, lst in PROVINCES:
        cards = []
        for city in lst:
            c = cities.get(city)
            r = report.get(city, {})
            f = r.get('file') or ''
            if not c or not f.endswith('.html'):
                continue
            cards.append(card_html(city, f, c, r))
            used.add(city)
        if cards:
            sections.append('<h2>%s <span class="cnt">%d 城</span></h2><div class="grid">%s</div>'
                            % (html.escape(prov), len(cards), '\n'.join(cards)))

    rest = [k for k in cities if k not in used]
    if rest:
        cards = [card_html(k, (report.get(k) or {}).get('file', ''), cities[k], report.get(k) or {})
                 for k in sorted(rest)]
        sections.append('<h2>其他 <span class="cnt">%d 城</span></h2><div class="grid">%s</div>'
                        % (len(cards), '\n'.join(cards)))

    nban = sum(1 for c in cities.values() if c.get('has_ban'))
    nfree = len(cities) - nban
    nreal = sum(1 for r in report.values()
                if isinstance(r.get('detail'), dict)
                and r['detail'].get('mode') in ('road', 'admin'))
    nprov = sum(1 for _p, lst in PROVINCES if any(k in cities for k in lst))

    doc = '''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>全国主要城市禁摩区域地图</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#f5f6f8;color:#1f2430}
header{background:#fff;border-bottom:1px solid #e5e7eb;padding:28px 24px}
h1{margin:0 0 8px;font-size:26px}p{margin:0;color:#6b7280;font-size:13px;line-height:1.7}
.wrap{max-width:1180px;margin:0 auto;padding:24px}
.stats{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:26px}
.stat{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:12px 18px;font-size:12px;color:#6b7280}
.stat b{font-size:20px;display:block;color:#d6006e}
h2{font-size:14px;margin:26px 0 12px;display:flex;align-items:center;gap:8px;padding-bottom:6px;border-bottom:1px solid #e5e7eb}
h2 .cnt{font-size:11px;font-weight:400;color:#9ca3af;background:#eef1f5;border-radius:999px;padding:2px 8px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(196px,1fr));gap:12px}
a.card{display:flex;flex-direction:column;gap:6px;background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:13px 15px;text-decoration:none;color:inherit;transition:.15s}
a.card:hover{border-color:#d6006e;box-shadow:0 6px 18px rgba(214,0,110,.1);transform:translateY(-2px)}
.city{font-size:15px;font-weight:700;display:flex;align-items:center;gap:6px}
.ver{font-style:normal;font-size:9px;font-weight:400;padding:1px 5px;border-radius:4px}
.ver.real{background:#e6f5f2;color:#0f766e;border:1px solid #b8e6dc}
.ver.line{background:#fff4e5;color:#b45309;border:1px solid #fcd9a8}
.ver.schem{background:#f3f4f6;color:#9ca3af;border:1px solid #e5e7eb}
.ver.free{background:#f0fdf4;color:#0f766e;border:1px solid #bbf7d0}
.meta{font-size:11px;color:#6b7280}.meta b.ok{color:#0f766e}.meta b.free{color:#b45309}
.note{margin-top:28px;background:#fffbeb;border:1px solid #fde68a;border-radius:10px;padding:14px 16px;font-size:12px;line-height:1.9;color:#78350f}
.note b{color:#92400e}
@media (max-width:560px){.grid{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}header{padding:20px 16px}.wrap{padding:16px}}
</style></head><body>
<header><h1>全国主要城市禁摩区域地图</h1>
<p>按省级行政区分组，覆盖 __NPROV__ 个省级行政区、__N__ 个城市。每城为独立页面（英文文件名、中文界面），点击卡片查看。</p></header>
<div class="wrap">
<div class="stats">
<div class="stat"><b>__NPROV__</b>省级行政区</div>
<div class="stat"><b>__N__</b>城市总数</div>
<div class="stat"><b>__BAN__</b>现行禁摩 / 限行</div>
<div class="stat"><b>__FREE__</b>已解禁 / 无禁摩区</div>
<div class="stat"><b>__REAL__</b>已用真实路网边界</div>
</div>
__SECTIONS__
<div class="note"><b>关于当前版本（务必先读）：</b>每城的禁摩通告、道路清单、来源链接均已按官方文件核实。卡片标签分四类：<b>路段闭环区禁摩</b>按通告列明的边界道路在真实路网上逐段围合成闭合面（29 城）；<b>行政区禁摩</b>按全市/行政区的真实行政区界绘制（12 城）；<b>线状路段禁摩</b>只画出官方列明的禁行/限行路段，不强行闭合（11 城）；<b>说明页</b>为无统一禁摩面的城市，不绘制任何范围（3 城）。所有边界均取自 OpenStreetMap 真实路网或行政区界（长沙为人工逐路核对版），未做形状拟合。<br><br>所有内容不具法定效力，通行请以现场标志和当地警方最新通告为准。底图：腾讯地图（GCJ-02）。</div>
</div></body></html>'''
    doc = (doc.replace('__NPROV__', str(nprov))
              .replace('__N__', str(len(cities)))
              .replace('__BAN__', str(nban))
              .replace('__FREE__', str(nfree))
              .replace('__REAL__', str(nreal))
              .replace('__SECTIONS__', '\n'.join(sections)))
    p = os.path.join(OUT, 'index.html')
    open(p, 'wb').write(doc.encode('utf-8'))
    print('written', p, len(doc.encode('utf-8')), 'bytes,', len(cities), 'cities,',
          nprov, 'provinces,', nreal, 'real')


if __name__ == '__main__':
    main()
