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
    'time_segment': '路段 / 分时段',
    'scenic_area': '景区禁摩区',
    'none': '无禁摩 / 已解禁',
}

# 按省级行政区分组（直辖市单列），省内城市按重要性排序
PROVINCES = [
    ('北京市', ['北京']),
    ('上海市', ['上海']),
    ('天津市', ['天津']),
    ('重庆市', ['重庆']),
    ('河北省', ['石家庄', '唐山', '秦皇岛', '邯郸', '邢台', '保定', '张家口', '承德', '沧州', '廊坊', '衡水', '辛集', '定州']),
    ('山西省', ['太原', '大同', '阳泉', '长治', '晋城', '朔州', '晋中', '运城', '忻州', '临汾', '吕梁']),
    ('内蒙古自治区', ['呼和浩特', '包头', '乌海', '赤峰', '通辽', '呼伦贝尔', '巴彦淖尔', '乌兰察布', '兴安盟']),
    ('辽宁省', ['沈阳', '大连', '鞍山', '抚顺', '本溪', '丹东', '锦州', '营口', '阜新', '辽阳', '盘锦', '铁岭', '朝阳', '葫芦岛']),
    ('吉林省', ['长春', '吉林', '四平', '辽源', '通化', '白山', '松原', '白城', '延边']),
    ('黑龙江省', ['哈尔滨', '齐齐哈尔', '鸡西', '鹤岗', '双鸭山', '大庆', '伊春', '佳木斯', '七台河', '牡丹江', '黑河', '绥化']),
    ('江苏省', ['南京', '苏州', '无锡', '常州', '南通', '徐州', '扬州', '连云港', '淮安', '盐城', '镇江', '泰州', '宿迁']),
    ('浙江省', ['杭州', '宁波', '温州', '嘉兴', '绍兴', '金华', '台州', '湖州', '衢州', '舟山', '丽水']),
    ('安徽省', ['合肥', '芜湖', '蚌埠', '淮南', '马鞍山', '淮北', '铜陵', '安庆', '黄山', '滁州', '阜阳', '宿州', '六安', '亳州', '池州', '宣城']),
    ('福建省', ['福州', '厦门', '泉州', '莆田', '三明', '漳州', '南平', '龙岩', '宁德']),
    ('江西省', ['南昌', '景德镇', '萍乡', '九江', '新余', '鹰潭', '赣州', '吉安', '宜春', '抚州', '上饶']),
    ('山东省', ['济南', '青岛', '烟台', '潍坊', '淄博', '枣庄', '东营', '济宁', '泰安', '威海', '日照', '临沂', '德州', '聊城', '滨州', '菏泽']),
    ('河南省', ['郑州', '开封', '洛阳', '平顶山', '安阳', '鹤壁', '新乡', '焦作', '濮阳', '许昌', '漯河', '三门峡', '南阳', '商丘', '周口', '驻马店']),
    ('湖北省', ['武汉', '黄石', '十堰', '宜昌', '襄阳', '鄂州', '荆门', '孝感', '荆州', '黄冈', '咸宁', '随州', '恩施']),
    ('湖南省', ['长沙', '株洲', '湘潭', '衡阳', '邵阳', '岳阳', '常德', '张家界', '益阳', '郴州', '永州', '怀化', '娄底', '湘西']),
    ('广东省', ['广州', '深圳', '东莞', '佛山', '珠海', '中山', '惠州', '汕头', '韶关', '湛江', '肇庆', '江门', '茂名', '梅州', '汕尾', '河源', '阳江', '清远', '潮州', '揭阳', '云浮']),
    ('广西壮族自治区', ['南宁', '柳州', '桂林', '梧州', '北海', '防城港', '钦州', '贵港', '玉林', '百色', '贺州', '河池', '来宾', '崇左']),
    ('海南省', ['海口', '三亚', '儋州']),
    ('四川省', ['成都', '自贡', '攀枝花', '泸州', '德阳', '广元', '遂宁', '内江', '乐山', '南充', '眉山', '宜宾', '广安', '达州', '雅安', '巴中', '资阳', '凉山']),
    ('贵州省', ['贵阳', '六盘水', '遵义', '安顺', '毕节', '铜仁', '黔西南', '黔东南', '黔南']),
    ('云南省', ['昆明', '曲靖', '玉溪', '保山', '昭通', '丽江', '普洱', '临沧', '楚雄', '红河', '文山', '西双版纳', '大理']),
    ('西藏自治区', ['拉萨']),
    ('陕西省', ['西安', '铜川', '宝鸡', '咸阳', '渭南', '延安', '汉中', '榆林', '安康', '商洛']),
    ('甘肃省', ['兰州', '金昌', '白银', '天水', '武威', '张掖', '平凉', '酒泉', '庆阳', '定西', '陇南', '临夏']),
    ('青海省', ['西宁', '海东']),
    ('宁夏回族自治区', ['银川', '石嘴山', '吴忠', '固原', '中卫']),
    ('新疆维吾尔自治区', ['乌鲁木齐', '昌吉', '巴音郭楞', '阿克苏', '喀什', '和田', '伊犁', '石河子']),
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
    elif c.get('_new'):
        ver, vcls = '示意图·待核实', 'todo'
    else:
        ver = ('示意图' if has_ban else '说明页')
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
    def _mode_count(mode):
        return sum(1 for r in report.values()
                   if isinstance(r.get('detail'), dict)
                   and r['detail'].get('mode') == mode)
    nroad = _mode_count('road')
    nadmin = _mode_count('admin')
    nline = _mode_count('line')
    nnone = _mode_count('none')
    nreal = nroad + nadmin
    nschem = sum(1 for city, c in cities.items() if c.get('_new'))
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
.ver.todo{background:#eef2ff;color:#4f46e5;border:1px solid #c7d2fe}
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
<div class="stat"><b>__SCHEM__</b>示意图·待核实</div>
</div>
__SECTIONS__
<div class="note"><b>关于当前版本（务必先读）：</b>卡片标签分五类：<b>路段闭环区禁摩</b>按通告列明的边界道路在真实路网上逐段围合成闭合面（__NROAD__ 城）；<b>行政区禁摩</b>按全市/行政区的真实行政区界绘制（__NADMIN__ 城）；<b>线状路段禁摩</b>只画出官方列明的禁行/限行路段，不强行闭合（__NLINE__ 城）；<b>说明页</b>为无统一禁摩面的城市，不绘制任何范围（__NNONE__ 城）。以上四类的通告、道路清单、来源链接均已按官方文件核实，边界取自 OpenStreetMap 真实路网或行政区界（长沙为人工逐路核对版），未做形状拟合。<br><br><b>示意图·待核实（__SCHEM__ 城）：</b>这批城市来自第三方限摩政策汇总手册（截至 2026 年 2 月），尚未逐城核对官方通告；卡片圆圈仅标示城市大致位置，不代表真实禁摩范围或边界，按省补充以扩大覆盖。是否禁摩、禁行区域、时段与例外情形，请以当地公安机关交通管理部门最新通告和现场标志为准。<br><br>所有内容不具法定效力，通行请以现场标志和当地警方最新通告为准。底图：腾讯地图（GCJ-02）。</div>
</div></body></html>'''
    doc = (doc.replace('__NPROV__', str(nprov))
              .replace('__N__', str(len(cities)))
              .replace('__BAN__', str(nban))
              .replace('__FREE__', str(nfree))
              .replace('__REAL__', str(nreal))
              .replace('__NROAD__', str(nroad))
              .replace('__NADMIN__', str(nadmin))
              .replace('__NLINE__', str(nline))
              .replace('__NNONE__', str(nnone))
              .replace('__SCHEM__', str(nschem))
              .replace('__SECTIONS__', '\n'.join(sections)))
    p = os.path.join(OUT, 'index.html')
    open(p, 'wb').write(doc.encode('utf-8'))
    print('written', p, len(doc.encode('utf-8')), 'bytes,', len(cities), 'cities,',
          nprov, 'provinces,', nreal, 'real')


if __name__ == '__main__':
    main()
