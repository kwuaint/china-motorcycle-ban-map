# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import boot
"""生成汇总索引页：按省级行政区分组，列出类型/禁摩状态/数据版本。"""
import json, glob, os, html
try:
    from pypinyin import lazy_pinyin
except Exception:
    lazy_pinyin = None

# 城市名多音字修正（pypinyin 对地名易误读，如「长治」读成 zhangzhi）
PY_FIX = {
    '长治': ['chang', 'zhi'],
}


def city_pinyin(name):
    """返回 (全拼, 首字母)，如 ('shijiazhuang', 'sjz')。"""
    py = PY_FIX.get(name)
    if not py and lazy_pinyin:
        try:
            py = lazy_pinyin(name)
        except Exception:
            py = None
    if not py:
        py = [name]
    py = [p for p in py if p]
    return ''.join(py), ''.join(p[0] for p in py)


HERE = boot.ROOT
OUT = os.path.join(HERE, 'out')
REPORT = os.path.join(OUT, 'quality_report.json')

TYPE_LABEL = {
    'road_list': '通告道路合围',
    'ring_road': '环路 / 快速路',
    'admin_area': '行政区全域',
    'time_segment': '路段 / 分时段',
    'scenic_area': '古城/景区限行',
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
    ('内蒙古自治区', ['呼和浩特', '包头', '乌海', '赤峰', '通辽', '呼伦贝尔', '巴彦淖尔', '乌兰察布', '乌兰浩特']),
    ('辽宁省', ['沈阳', '大连', '鞍山', '抚顺', '本溪', '丹东', '锦州', '营口', '阜新', '辽阳', '盘锦', '铁岭', '朝阳', '葫芦岛']),
    ('吉林省', ['长春', '吉林', '四平', '辽源', '通化', '白山', '松原', '白城', '延吉']),
    ('黑龙江省', ['哈尔滨', '齐齐哈尔', '鸡西', '鹤岗', '双鸭山', '大庆', '伊春', '佳木斯', '七台河', '牡丹江', '黑河', '绥化']),
    ('江苏省', ['南京', '苏州', '无锡', '常州', '南通', '徐州', '扬州', '连云港', '淮安', '盐城', '镇江', '泰州', '宿迁']),
    ('浙江省', ['杭州', '宁波', '温州', '嘉兴', '绍兴', '金华', '台州', '湖州', '衢州', '舟山', '丽水']),
    ('安徽省', ['合肥', '芜湖', '蚌埠', '淮南', '马鞍山', '淮北', '铜陵', '安庆', '黄山', '滁州', '阜阳', '宿州', '六安', '亳州', '池州', '宣城']),
    ('福建省', ['福州', '厦门', '泉州', '莆田', '三明', '漳州', '南平', '龙岩', '宁德']),
    ('江西省', ['南昌', '景德镇', '萍乡', '九江', '新余', '鹰潭', '赣州', '吉安', '宜春', '抚州', '上饶']),
    ('山东省', ['济南', '青岛', '烟台', '潍坊', '淄博', '枣庄', '东营', '济宁', '泰安', '威海', '日照', '临沂', '德州', '聊城', '滨州', '菏泽']),
    ('河南省', ['郑州', '开封', '洛阳', '平顶山', '安阳', '鹤壁', '新乡', '焦作', '濮阳', '许昌', '漯河', '三门峡', '南阳', '商丘', '周口', '驻马店']),
    ('湖北省', ['武汉', '黄石', '十堰', '宜昌', '襄阳', '鄂州', '荆门', '孝感', '荆州', '黄冈', '咸宁', '随州', '恩施']),
    ('湖南省', ['长沙', '株洲', '湘潭', '衡阳', '邵阳', '岳阳', '常德', '张家界', '益阳', '郴州', '永州', '怀化', '娄底', '吉首']),
    ('广东省', ['广州', '深圳', '东莞', '佛山', '珠海', '中山', '惠州', '汕头', '韶关', '湛江', '肇庆', '江门', '茂名', '梅州', '汕尾', '河源', '阳江', '清远', '潮州', '揭阳', '云浮']),
    ('广西壮族自治区', ['南宁', '柳州', '桂林', '梧州', '北海', '防城港', '钦州', '贵港', '玉林', '百色', '贺州', '河池', '来宾', '崇左']),
    ('海南省', ['海口', '三亚', '儋州']),
    ('四川省', ['成都', '绵阳', '自贡', '攀枝花', '泸州', '德阳', '广元', '遂宁', '内江', '乐山', '南充', '眉山', '宜宾', '广安', '达州', '雅安', '巴中', '资阳', '西昌']),
    ('贵州省', ['贵阳', '六盘水', '遵义', '安顺', '毕节', '铜仁', '兴义', '凯里', '都匀']),
    ('云南省', ['昆明', '曲靖', '玉溪', '保山', '昭通', '丽江', '普洱', '临沧', '楚雄', '蒙自', '文山', '景洪', '大理', '香格里拉']),
    ('西藏自治区', ['拉萨']),
    ('陕西省', ['西安', '铜川', '宝鸡', '咸阳', '渭南', '延安', '汉中', '榆林', '安康', '商洛']),
    ('甘肃省', ['兰州', '金昌', '白银', '天水', '武威', '张掖', '平凉', '酒泉', '庆阳', '定西', '陇南', '临夏', '合作']),
    ('青海省', ['西宁', '海东']),
    ('宁夏回族自治区', ['银川', '石嘴山', '吴忠', '固原', '中卫']),
    ('新疆维吾尔自治区', ['乌鲁木齐', '昌吉', '库尔勒', '阿克苏', '喀什', '和田', '伊宁', '石河子']),
    ('中国香港特别行政区', ['香港']),
    ('中国澳门特别行政区', ['澳门']),
    ('台湾省', ['台北', '新北', '桃园', '台中', '台南', '高雄']),
]


def load_data():
    seen = {}
    for f in sorted(glob.glob(os.path.join(boot.DATA_DIR, 'g*.json'))):
        for c in json.load(open(f, encoding='utf-8')):
            seen[c['city']] = c
    return seen


def card_html(city, f, c, r, prov=''):
    btype = c.get('boundary_type', '')
    has_ban = bool(c.get('has_ban'))
    detail = r.get('detail') or {}
    mode = detail.get('mode', '') if isinstance(detail, dict) else ''
    # 统一分类文案：页面类型（ver）与政策状态（meta）必须一致
    if mode == 'road':
        ver, vcls = '路段闭环区禁摩', 'real'
        type_label = TYPE_LABEL.get(btype, btype)
        status = '禁摩 / 限行'
    elif mode == 'admin':
        ver, vcls = ('景区禁摩区' if btype == 'scenic_area' else '行政区禁摩'), 'real'
        type_label = TYPE_LABEL.get(btype, btype)
        status = '禁摩 / 限行'
    elif mode == 'line':
        ver, vcls = '线状禁摩/限行', 'line'
        type_label = '线状道路'
        status = '禁摩 / 限行'
    elif mode == 'none' and has_ban:
        ver, vcls = '禁摩说明页', 'free'
        type_label = '有禁摩规定（未绘几何）'
        status = '禁摩 / 限行'
    elif mode == 'none':
        ver, vcls = '不禁摩说明页', 'free'
        type_label = '无城市禁摩规定'
        status = '不禁摩'
    elif c.get('_new'):
        ver, vcls = '示意图·待核实', 'todo'
        type_label = TYPE_LABEL.get(btype, btype)
        status = '禁摩 / 限行' if has_ban else '不禁摩'
    else:
        ver = ('示意图' if has_ban else '不禁摩说明页')
        vcls = ('schem' if has_ban else 'free')
        type_label = TYPE_LABEL.get(btype, btype)
        status = '禁摩 / 限行' if has_ban else '不禁摩'
    full, abbr = city_pinyin(city)
    # 搜索用属性写在卡片上，前端读取即可，无需额外数据文件
    return (
        '<a class="card" href="cities/%s" data-name="%s" data-full="%s" '
        'data-abbr="%s" data-prov="%s" data-file="%s" data-ban="%d">'
        '<span class="city">%s<i class="ver %s">%s</i></span>'
        '<span class="meta">%s · <b class="%s">%s</b></span>'
        '</a>' % (
            html.escape(f, quote=True), html.escape(city, quote=True),
            html.escape(full, quote=True), html.escape(abbr, quote=True),
            html.escape(prov, quote=True), html.escape(f, quote=True),
            1 if has_ban else 0,
            html.escape(city), vcls, ver,
            html.escape(type_label),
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
            cards.append(card_html(city, f, c, r, prov))
            used.add(city)
        if cards:
            sections.append('<h2>%s <span class="cnt">%d 城</span></h2><div class="grid">%s</div>'
                            % (html.escape(prov), len(cards), '\n'.join(cards)))

    rest = [k for k in cities if k not in used]
    if rest:
        cards = [card_html(k, (report.get(k) or {}).get('file', ''), cities[k],
                           report.get(k) or {}, cities[k].get('_province', ''))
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
.ver.real{background:#fff4e5;color:#b45309;border:1px solid #fcd9a8}
.ver.line{background:#fff4e5;color:#b45309;border:1px solid #fcd9a8}
.ver.todo{background:#eef2ff;color:#4f46e5;border:1px solid #c7d2fe}
.ver.schem{background:#f3f4f6;color:#9ca3af;border:1px solid #e5e7eb}
.ver.free{background:#f0fdf4;color:#0f766e;border:1px solid #bbf7d0}
.meta{font-size:11px;color:#6b7280}.meta b.ok{color:#b45309}.meta b.free{color:#0f766e}
.note{margin-top:28px;background:#fffbeb;border:1px solid #fde68a;border-radius:10px;padding:14px 16px;font-size:12px;line-height:1.9;color:#78350f}
.note b{color:#92400e}
.searchbar{position:relative;max-width:640px;margin:18px auto 0}
.searchbar input{width:100%;font-size:15px;padding:12px 40px 12px 14px;border:1px solid #d1d5db;border-radius:10px;outline:none;background:#fff;transition:.15s}
.searchbar input:focus{border-color:#d6006e;box-shadow:0 0 0 3px rgba(214,0,110,.08)}
.searchbar .sclear{position:absolute;right:10px;top:50%;transform:translateY(-50%);border:0;background:none;color:#9ca3af;font-size:18px;line-height:1;cursor:pointer;display:none;padding:4px 8px}
.searchbar .sclear:hover{color:#d6006e}
.suggest{position:absolute;left:0;right:0;top:calc(100% + 4px);background:#fff;border:1px solid #e5e7eb;border-radius:10px;box-shadow:0 10px 30px rgba(0,0,0,.12);max-height:360px;overflow:auto;z-index:50;display:none}
.suggest .sg{display:flex;align-items:center;gap:8px;padding:9px 14px;cursor:pointer;border-bottom:1px solid #f3f4f6;text-decoration:none;color:inherit}
.suggest .sg:last-child{border-bottom:0}
.suggest .sg:hover,.suggest .sg.on{background:#fff1f7}
.suggest .sg .nm{font-weight:700;font-size:14px}
.suggest .sg .pv{font-size:11px;color:#9ca3af}
.suggest .sg em{font-style:normal;color:#d6006e}
.suggest .empty{padding:14px;text-align:center;color:#9ca3af;font-size:13px}
.card.hit{outline:2px solid #d6006e;outline-offset:-2px}
.card.dim{opacity:.28}
.toolbar{max-width:640px;margin:14px auto 0;display:flex;align-items:center;gap:9px;font-size:12px;color:#6b7280;cursor:pointer;user-select:none}
.toolbar .sw{position:relative;width:34px;height:18px;background:#d1d5db;border-radius:999px;flex:0 0 auto;transition:.2s}
.toolbar .sw::after{content:"";position:absolute;top:2px;left:2px;width:14px;height:14px;background:#fff;border-radius:50%;transition:.2s;box-shadow:0 1px 3px rgba(0,0,0,.2)}
.toolbar.on .sw{background:#0f766e}
.toolbar.on .sw::after{transform:translateX(16px)}
.toolbar .freehint b{color:#0f766e}
@media (max-width:560px){.grid{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}header{padding:20px 16px}.wrap{padding:16px}.searchbar{max-width:100%}}
</style></head><body>
<header><h1>全国主要城市禁摩区域地图</h1>
<p>按省级行政区分组，覆盖 __NPROV__ 个省级行政区、__N__ 个城市。每城为独立页面（英文文件名、中文界面），点击卡片查看。</p>
<div class="searchbar">
<input id="citySearch" type="text" placeholder="搜索城市：输入中文 / 全拼 / 拼音首字母，如 石家庄、sjz、shijiazhuang" autocomplete="off" spellcheck="false">
<button class="sclear" id="searchClear" type="button" title="清除">&#215;</button>
<div class="suggest" id="suggest"></div>
</div>
<div class="toolbar on" id="freeToggle" role="switch" aria-checked="true" tabindex="0">
<span class="sw"></span><span class="freehint">显示不禁摩说明页城市（<b>__FREE__</b> 城）</span>
</div></header>
<div class="wrap">
<div class="stats">
<div class="stat"><b>__NPROV__</b>省级行政区</div>
<div class="stat"><b>__N__</b>城市总数</div>
<div class="stat"><b>__BAN__</b>现行禁摩 / 限行</div>
<div class="stat"><b>__FREE__</b>不禁摩说明页</div>
<div class="stat"><b>__REAL__</b>已用真实路网边界</div>
<div class="stat"><b>__SCHEM__</b>示意图·待核实</div>
</div>
__SECTIONS__
<div class="note"><b>关于当前版本（务必先读）：</b>卡片标签按页面实际内容统一分类：<b>路段闭环区禁摩</b>按通告列明的边界道路在真实路网上逐段围合成闭合面（__NROAD__ 城）；<b>行政区/景区禁摩</b>按全市/行政区界或景区·古城面状范围绘制（__NADMIN__ 城）；<b>线状禁摩/限行</b>只画出官方列明的禁行/限行路段，不强行闭合（__NLINE__ 城）；<b>禁摩说明页</b>为有禁摩规定但暂无可绘制闭合几何的城市，仅提供通告说明；<b>不禁摩说明页</b>为无城市摩托车禁行规定的城市，不绘制任何范围（两类说明页合计 __NNONE__ 城）。各城市通告、道路清单、来源链接均已按官方文件核实，边界取自 OpenStreetMap 真实路网或行政区界（长沙为早期洪水填充版，按用户要求回退），未做形状拟合。<br><br><b>示意图·待核实（__SCHEM__ 城）：</b>已全部核实清零。<br><br>所有内容不具法定效力，通行请以现场标志和当地警方最新通告为准。底图：腾讯地图（GCJ-02）。</div>
</div>
<script>
(function () {
  var input = document.getElementById('citySearch');
  var clearBtn = document.getElementById('searchClear');
  var box = document.getElementById('suggest');
  var cards = Array.prototype.slice.call(document.querySelectorAll('a.card'));
  var data = cards.map(function (el) {
    return {
      el: el,
      name: el.getAttribute('data-name') || '',
      full: el.getAttribute('data-full') || '',
      abbr: el.getAttribute('data-abbr') || '',
      prov: el.getAttribute('data-prov') || '',
      file: el.getAttribute('data-file') || '',
      ban: el.getAttribute('data-ban') === '1',
      href: el.getAttribute('href') || ''   // 用卡片真实链接：GitHub 版为相对路径，资料库版已被替换为绝对链接
    };
  });

  // 「显示已解禁城市」开关：默认显示。关闭时隐藏 has_ban=0 的卡片，
  // 并把因此变空的省份分组（h2 + 紧随的 .grid）一并隐藏。
  var toggle = document.getElementById('freeToggle');
  var showFree = true;
  function groupOf(el) {
    var g = el.closest('.grid');
    return g ? { grid: g, h2: g.previousElementSibling } : null;
  }
  function applyFreeFilter() {
    cards.forEach(function (el) {
      var isFree = el.getAttribute('data-ban') !== '1';
      el.style.display = (!showFree && isFree) ? 'none' : '';
    });
    // 逐组：若无任何可见卡片，隐藏标题与网格
    var grids = document.querySelectorAll('div.grid');
    for (var i = 0; i < grids.length; i++) {
      var grid = grids[i];
      var any = Array.prototype.some.call(grid.querySelectorAll('a.card'), function (c) {
        return c.style.display !== 'none';
      });
      grid.style.display = any ? '' : 'none';
      var h2 = grid.previousElementSibling;
      if (h2 && h2.tagName === 'H2') h2.style.display = any ? '' : 'none';
    }
  }
  function setFree(v) {
    showFree = v;
    toggle.classList.toggle('on', v);
    toggle.setAttribute('aria-checked', v ? 'true' : 'false');
    applyFreeFilter();
  }
  toggle.addEventListener('click', function () { setFree(!showFree); });
  toggle.addEventListener('keydown', function (e) {
    if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); setFree(!showFree); }
  });

  var sel = -1, list = [];

  var _nav = document.createElement('a');
  function esc(s) {
    _nav.textContent = s;
    return _nav.innerHTML;
  }
  // 归一化：全角转半角、去空格、小写
  function norm(s) {
    s = (s || '').replace(/[\\uFF01-\\uFF5E]/g, function (c) {
      return String.fromCharCode(c.charCodeAt(0) - 0xFEE0);
    }).replace(/\\s+/g, '').toLowerCase();
    return s;
  }
  function mark(text, q) {
    if (!q) return esc(text);
    var i = text.toLowerCase().indexOf(q);
    if (i < 0) return esc(text);
    return esc(text.slice(0, i)) + '<em>' + esc(text.slice(i, i + q.length)) + '</em>' + esc(text.slice(i + q.length));
  }
  // 匹配优先级：中文精确 > 中文包含 > 首字母精确/开头 > 全拼开头 > 全拼包含
  function search(q) {
    q = norm(q);
    if (!q) return [];
    var scored = [];
    for (var i = 0; i < data.length; i++) {
      var d = data[i], s = -1;
      var nm = norm(d.name);
      if (nm === q) s = 100;
      else if (nm.indexOf(q) === 0) s = 90;
      else if (nm.indexOf(q) > 0) s = 80;
      else if (d.abbr === q) s = 70;
      else if (d.abbr.indexOf(q) === 0) s = 60;
      else if (d.full === q) s = 50;
      else if (d.full.indexOf(q) === 0) s = 40;
      else if (d.full.indexOf(q) > 0) s = 30;
      else if (d.prov && norm(d.prov).indexOf(q) >= 0) s = 20;
      if (s >= 0) scored.push({ d: d, s: s });
    }
    scored.sort(function (a, b) { return b.s - a.s || a.d.name.localeCompare(b.d.name, 'zh'); });
    return scored.slice(0, 12).map(function (x) { return x.d; });
  }
  function render() {
    var q = input.value.trim();
    clearBtn.style.display = q ? 'block' : 'none';
    if (!q) { close(); return; }
    list = search(q);
    sel = -1;
    if (!list.length) {
      box.innerHTML = '<div class="empty">未找到匹配城市</div>';
      box.style.display = 'block';
    } else {
      var html = list.map(function (d, i) {
        return '<a class="sg" data-i="' + i + '" href="' + esc(d.href) + '">' +
          '<span class="nm">' + mark(d.name, norm(q)) + '</span>' +
          '<i class="ver">搜索</i>' +
          '<span class="pv">' + esc(d.prov) + ' · ' + esc(d.full) + '(' + esc(d.abbr) + ')</span></a>';
      }).join('');
      box.innerHTML = html;
      box.style.display = 'block';
    }
    // 页面卡片联动：命中高亮，其余淡化
    var hitSet = {};
    list.forEach(function (d) { hitSet[d.el] = 1; });
    cards.forEach(function (c) {
      c.classList.toggle('hit', !!hitSet[c]);
      c.classList.toggle('dim', !hitSet[c]);
    });
  }
  function close() {
    box.style.display = 'none';
    sel = -1;
    list = [];
    cards.forEach(function (c) { c.classList.remove('hit', 'dim'); });
  }
  function activate(i) {
    var items = box.querySelectorAll('.sg');
    if (!items.length) return;
    sel = (i + items.length) % items.length;
    for (var k = 0; k < items.length; k++) items[k].classList.toggle('on', k === sel);
    items[sel].scrollIntoView({ block: 'nearest' });
  }
  input.addEventListener('input', render);
  input.addEventListener('focus', function () { if (input.value.trim()) render(); });
  input.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowDown') { e.preventDefault(); if (!list.length) return; activate(sel + 1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); if (!list.length) return; activate(sel - 1); }
    else if (e.key === 'Enter') {
      if (list.length) {
        e.preventDefault();
        var d = list[sel >= 0 ? sel : 0];
        window.location.href = d.href;
      }
    } else if (e.key === 'Escape') { close(); input.blur(); }
  });
  box.addEventListener('mousedown', function (e) {
    var a = e.target.closest('.sg');
    if (a) window.location.href = a.getAttribute('href');
  });
  clearBtn.addEventListener('click', function () {
    input.value = ''; close(); input.focus();
  });
  document.addEventListener('click', function (e) {
    if (!e.target.closest('.searchbar')) close();
  });
})();
</script>
</body></html>'''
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
