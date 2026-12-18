# -*- coding: utf-8 -*-
import os, sys
_SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import boot
"""城市禁摩区域页面生成器：纯数据驱动，输出单文件 HTML。
用法: python render.py <data.json> <out.html>
数据字段见 data/README.md / 示例 data/changsha.json
"""
import json, sys, html, os

TMAP_KEY = "OB4BZ-D4W3U-B7VVO-4PJWW-6TKDJ-WPB77"

TPL = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__ · 腾讯地图叠加</title>
<style>
:root{--accent:#d6006e;--accent-soft:rgba(214,0,110,.14);--ink:#1f2430;--muted:#6b7280;--line:#e5e7eb;--paper:#ffffff;--ok:#0f766e;--warn:#b42318}
*{box-sizing:border-box}
html,body{margin:0;padding:0;height:100%;overflow:hidden;background:#eef1f5;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;color:var(--ink)}
#map{position:absolute;inset:0;width:100%;height:100vh;z-index:0}
.panel{position:absolute;left:16px;top:16px;z-index:2147483000;width:352px;pointer-events:auto;max-height:calc(100vh - 32px);overflow-y:auto;background:var(--paper);border:1px solid var(--line);border-radius:14px;box-shadow:0 10px 34px rgba(17,24,39,.16);padding:18px 18px 14px}
.panel::-webkit-scrollbar{width:8px}.panel::-webkit-scrollbar-thumb{background:#d9dde5;border-radius:8px}
.eyebrow{font-size:11px;letter-spacing:.12em;color:var(--muted);text-transform:uppercase}
h1{margin:6px 0 10px;font-size:22px;line-height:1.25;letter-spacing:-.02em}
.badges{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px}
.badge{font-size:11px;padding:4px 9px;border-radius:999px;background:#f3f4f6;color:#4b5563;border:1px solid var(--line)}
.badge.hot{background:var(--accent-soft);color:var(--accent);border-color:rgba(214,0,110,.28);font-weight:600}
h2{margin:16px 0 7px;font-size:13px;font-weight:700;letter-spacing:.01em}
p{margin:0;font-size:12px;line-height:1.7;color:#4b5563}
.legend{display:flex;gap:10px;align-items:flex-start;padding:11px 12px;border-radius:10px;background:#fafafa;border:1px solid var(--line)}
.swatch{flex:0 0 22px;height:22px;margin-top:1px;border-radius:5px;background:var(--accent-soft);border:3px solid var(--accent)}
body.schematic .swatch{background:transparent;border:2px dashed var(--accent)}
body.schematic .legend{background:#fffbeb;border-color:#fde68a}
.legend p{font-size:12px}.legend .sub{display:block;color:var(--muted);font-size:11px;margin-top:2px}
.controls{border-top:1px solid var(--line);margin-top:14px;padding-top:4px}
.toggles{display:flex;flex-wrap:wrap;gap:8px 14px;margin:4px 0 12px}
.toggles label{display:flex;align-items:center;gap:6px;font-size:12px;color:#374151;cursor:pointer;user-select:none}
input[type=checkbox]{accent-color:var(--accent);width:14px;height:14px;cursor:pointer}
.btns{display:flex;gap:8px}
button{font:inherit;font-size:12px;padding:7px 12px;border-radius:8px;border:1px solid var(--line);background:#fff;color:#374151;cursor:pointer;transition:.15s}
button:hover{border-color:var(--accent);color:var(--accent)}
button.primary{background:var(--accent);border-color:var(--accent);color:#fff}
button.primary:hover{background:#b8005e;color:#fff}
.result{margin-top:9px;padding:10px 12px;border-radius:9px;border:1px solid var(--line);background:#f9fafb;font-size:12px;line-height:1.6;color:var(--muted)}
.result strong{display:block;font-size:13px;margin-bottom:2px}
.result .coord{font-size:11px;color:var(--muted);font-variant-numeric:tabular-nums}
.result.inside{background:#fff1f5;border-color:#fbc6d8;color:#9d174d}.result.inside strong{color:var(--warn)}
.result.outside{background:#effaf7;border-color:#b8e6dc;color:#115e52}.result.outside strong{color:var(--ok)}
.status{margin-top:10px;font-size:11px;line-height:1.6;color:var(--muted);padding:8px 10px;border-radius:8px;background:#f8fafc;border:1px solid var(--line)}
.status.warn{background:#fffbeb;border-color:#fde68a;color:#92400e}
.roads p{font-size:11.5px}
.warning{margin-top:14px;padding:11px 12px;border-radius:10px;background:#fffbeb;border:1px solid #fde68a}
.warning h2{margin:0 0 5px;color:#92400e}.warning p{color:#78350f;font-size:11.5px}.warning strong{color:#92400e}
.sources a{display:block;font-size:11px;color:#2563eb;text-decoration:none;margin-top:5px;line-height:1.5}
.sources a:hover{text-decoration:underline}
.credit{position:absolute;right:12px;bottom:10px;z-index:15;font-size:11px;color:#4b5563;background:rgba(255,255,255,.88);border:1px solid var(--line);border-radius:7px;padding:5px 9px}
.fatal{position:absolute;inset:0;z-index:1;pointer-events:none;display:none;place-items:center;background:#f3f4f6;padding:24px}.fatal div{max-width:460px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:22px;font-size:13px;line-height:1.8}
.wm{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);z-index:6;pointer-events:none;font-size:15px;font-weight:700;letter-spacing:.08em;color:#92400e;opacity:.8;text-shadow:0 1px 0 #fff,0 0 10px #fff,0 0 3px #fff;white-space:nowrap}
body.noban .legend{background:#f0fdf4;border-color:#bbf7d0}
body.noban .legend .swatch{display:none}
body.noban .toggles label.tgl-poly,body.noban .probe{display:none}
body.noban:not(.lineonly) .toggles label.tgl-road,body.noban:not(.lineonly) .legend .swatch{display:none}
body.lineonly .legend .swatch{background:transparent;border:0;border-top:3px solid var(--accent);border-radius:0;height:0;margin-top:12px}
body.lineonly .toggles label.tgl-poly{display:none}
body.nogeo .legend{background:#fffbeb;border-color:#fde68a}
body.nogeo .legend .swatch{display:none}
body.nogeo .toggles label.tgl-poly,body.nogeo .toggles label.tgl-road,body.nogeo .probe{display:none}
@media (max-width:760px){.panel{left:8px;right:8px;top:auto;bottom:8px;width:auto;max-height:46vh;padding:14px}.credit{display:none}}
</style>
<script src="https://map.qq.com/api/gljs?v=1.exp&key=__TMAP_KEY__"></script>
</head>
<body class="__BODY_CLASS__">
<div id="map"></div>
__WATERMARK__
<aside class="panel">
  <div class="eyebrow">腾讯地图 · 政策区域叠加</div>
  <h1>__H1__</h1>
  <div class="badges">
    <span class="badge hot">__BADGE_HOT__</span>
    <span class="badge">__NOTICE_NO__</span>
    <span class="badge">GCJ-02</span>
    <span class="badge">__BOUNDARY_BADGE__</span>
  </div>
  <div class="legend">
    <div class="swatch"></div>
    <p>__LEGEND__<span class="sub">__LEGEND_SUB__</span></p>
  </div>
  <div class="controls">
    <h2>图层与操作</h2>
    <div class="toggles">
      <label class="tgl-poly"><input checked id="tglPoly" type="checkbox">禁摩多边形</label>
      <label class="tgl-road"><input checked id="tglRoad" type="checkbox">__TOGGLE_ROAD__</label>
      <label><input checked id="tglLabel" type="checkbox">参考地标</label>
    </div>
    <div class="btns">
      <button class="primary" id="btnFit">适应视野</button>
      <button id="btnClear">清除标记</button>
      <button id="btnCopy">复制坐标</button>
    </div>
  </div>
  <div class="status" id="status">正在加载边界几何…</div>
  <div class="probe">
    <h2>点击地图测一测</h2>
    <p>__PROBE_TEXT__</p>
    <div class="result" id="result">尚未选点 · 点击地图后显示结果</div>
  </div>
  <div class="roads">
    <h2>__ROADS_HEADING__</h2>
    <p>__ROADS__</p>
  </div>
  <div class="warning">
    <h2>精度与免责</h2>
    <p>__DISCLAIMER__</p>
  </div>
  <div class="sources">
    <h2>资料来源</h2>
    __SOURCES__
    __GEOM_SOURCE__
  </div>
</aside>
<div class="credit">__CREDIT__</div>
<div class="fatal" id="fatal"><div><strong>地图未能加载</strong><br>请检查网络后刷新。图层操作与坐标数据仍可正常使用。</div></div>
<script>
const RING_DATA = __RING_DATA__;
const BAN_PATH = RING_DATA.ring;
const BAN_RINGS = (RING_DATA.rings && RING_DATA.rings.length) ? RING_DATA.rings : [BAN_PATH];
const ROAD_SEGMENTS = RING_DATA.segments || [];
const LANDMARKS = __LANDMARKS__;
const CENTER = __CENTER__;
const ZOOM = __ZOOM__;
const SCHEMATIC = __SCHEMATIC__;
const HAS_BAN = __HAS_BAN__;
const STATUS_TEXT = __STATUS_TEXT__;
let map, polygonLayer, roadLayer, roadLabelLayer, labelLayer, clickLayer, bounds, bound=false, activeRing=BAN_PATH.map(p=>[p[0],p[1]]);

function setStatus(t,w){const e=document.getElementById('status');if(!e)return;e.textContent=t;e.className=w?'status warn':'status';}
function pointInPolygon(lat,lng,path){let inside=false;for(let i=0,j=path.length-1;i<path.length;j=i++){const yi=path[i][0],xi=path[i][1],yj=path[j][0],xj=path[j][1];if(((yi>lat)!==(yj>lat))&&(lng<(xj-xi)*(lat-yi)/(yj-yi)+xi))inside=!inside;}return inside;}
function fit(){if(map&&bounds)map.fitBounds(bounds,{padding:90});}
function midOf(path){if(!path.length)return CENTER;let total=0,segs=[];for(let i=1;i<path.length;i++){const d=Math.hypot(path[i][0]-path[i-1][0],path[i][1]-path[i-1][1]);segs.push(d);total+=d;}let acc=0;for(let i=0;i<segs.length;i++){if(acc+segs[i]>=total/2){const t=segs[i]?(total/2-acc)/segs[i]:0;return[path[i][0]+(path[i+1][0]-path[i][0])*t,path[i][1]+(path[i+1][1]-path[i][1])*t];}acc+=segs[i];}return path[0];}
function bindUI(){
  if(bound)return;bound=true;
  const panel=document.querySelector('.panel');['click','mousedown','touchstart'].forEach(ev=>panel.addEventListener(ev,e=>e.stopPropagation()));
  document.getElementById('tglPoly').addEventListener('change',e=>{if(polygonLayer)polygonLayer.setVisible(e.target.checked);});
  document.getElementById('tglRoad').addEventListener('change',e=>{if(roadLayer)roadLayer.setVisible(e.target.checked);if(roadLabelLayer)roadLabelLayer.setVisible(e.target.checked);});
  document.getElementById('tglLabel').addEventListener('change',e=>{if(labelLayer)labelLayer.setVisible(e.target.checked);});
  document.getElementById('btnFit').addEventListener('click',fit);
  document.getElementById('btnClear').addEventListener('click',()=>{if(clickLayer)clickLayer.setGeometries([]);const b=document.getElementById('result');b.className='result';b.textContent='尚未选点 · 点击地图后显示结果';});
  document.getElementById('btnCopy').addEventListener('click',async()=>{const t=JSON.stringify(activeRing),btn=document.getElementById('btnCopy');try{await navigator.clipboard.writeText(t);btn.textContent='已复制';setTimeout(()=>btn.textContent='复制坐标',1400);}catch(err){window.prompt('复制以下坐标：',t);}});
}
function drawSegments(){
  const geoms=[],labels=[];
  ROAD_SEGMENTS.forEach((seg,i)=>{const pts=(seg.path||[]).map(p=>[p[0],p[1]]);if(pts.length<2)return;
    geoms.push({id:'road'+i,styleId:'road',paths:pts.map(p=>new TMap.LatLng(p[0],p[1]))});
    const m=midOf(pts);labels.push({id:'roadlabel'+i,styleId:'roadlabel',position:new TMap.LatLng(m[0],m[1]),content:seg.name});});
  roadLayer.setGeometries(geoms);roadLabelLayer.setGeometries(labels);
}
function init(){
  bindUI();
  if(typeof TMap==='undefined'){setStatus('地图组件未加载，图层操作仍可用但地图不显示',true);return;}
  try{
    const hasRing=BAN_PATH.length>=3;
    if(hasRing){const all=BAN_RINGS.flat();const lats=all.map(p=>p[0]),lngs=all.map(p=>p[1]);
      bounds=new TMap.LatLngBounds(new TMap.LatLng(Math.min.apply(null,lats),Math.min.apply(null,lngs)),new TMap.LatLng(Math.max.apply(null,lats),Math.max.apply(null,lngs)));}
    else{const pts=[];ROAD_SEGMENTS.forEach(s=>(s.path||[]).forEach(p=>pts.push(p)));
      if(pts.length){const lats=pts.map(p=>p[0]),lngs=pts.map(p=>p[1]);
        bounds=new TMap.LatLngBounds(new TMap.LatLng(Math.min.apply(null,lats),Math.min.apply(null,lngs)),new TMap.LatLng(Math.max.apply(null,lats),Math.max.apply(null,lngs)));}
      else{bounds=new TMap.LatLngBounds(new TMap.LatLng(CENTER[0]-0.03,CENTER[1]-0.03),new TMap.LatLng(CENTER[0]+0.03,CENTER[1]+0.03));}}
    map=new TMap.Map('map',{center:new TMap.LatLng(CENTER[0],CENTER[1]),zoom:ZOOM,pitch:0,rotation:0});
    if(HAS_BAN&&hasRing){polygonLayer=new TMap.MultiPolygon({id:'ban-area',map:map,styles:{ban:new TMap.PolygonStyle({color:SCHEMATIC?'rgba(214,0,110,0.03)':'rgba(214,0,110,0.16)',showBorder:true,borderColor:SCHEMATIC?'#b45c86':'#d6006e',borderWidth:SCHEMATIC?2:3})},geometries:BAN_RINGS.map((ring,i)=>({id:'ban'+i,styleId:'ban',paths:ring.map(p=>new TMap.LatLng(p[0],p[1]))}))});}
    roadLayer=new TMap.MultiPolyline({id:'roads',map:map,styles:{road:new TMap.PolylineStyle({color:'#d6006e',width:5,borderWidth:1,borderColor:'#ffffff'})},geometries:[]});
    roadLabelLayer=new TMap.MultiLabel({id:'roadlabels',map:map,styles:{roadlabel:new TMap.LabelStyle({color:'#a10054',size:12,offset:{x:0,y:-10},alignment:'center',verticalAlignment:'middle',strokeColor:'#ffffff',strokeWidth:4})},geometries:[]});
    labelLayer=new TMap.MultiLabel({id:'landmarks',map:map,styles:{lm:new TMap.LabelStyle({color:'#1f2430',size:12,offset:{x:0,y:0},alignment:'center',verticalAlignment:'middle',strokeColor:'#ffffff',strokeWidth:3})},geometries:LANDMARKS.map((d,i)=>({id:'lm'+i,styleId:'lm',position:new TMap.LatLng(d[1],d[2]),content:d[0]}))});
    clickLayer=new TMap.MultiCircle({id:'probe',map:map,styles:{dot:new TMap.CircleStyle({color:'rgba(31,36,48,0.90)',showBorder:true,borderColor:'#ffffff',borderWidth:2})},geometries:[]});
    map.on('click',evt=>{if(!HAS_BAN)return;const lat=evt.latLng.lat,lng=evt.latLng.lng;clickLayer.setGeometries([{id:'probe-1',styleId:'dot',center:new TMap.LatLng(lat,lng),radius:130}]);const inside=BAN_RINGS.some(r=>pointInPolygon(lat,lng,r));const b=document.getElementById('result');b.className='result '+(SCHEMATIC?'':(inside?'inside':'outside'));b.innerHTML='<strong>'+(SCHEMATIC?'该点在示意范围内（示意范围不代表真实禁摩边界）':(inside?'该点位于禁摩合围范围内':'该点在禁摩合围范围外'))+'</strong><span class="coord">'+lat.toFixed(5)+', '+lng.toFixed(5)+' · '+(SCHEMATIC?'示意范围，不可作为执法或通行依据':'依据道路合围线，仅供参考')+'</span>';});
    drawSegments();fit();setStatus(STATUS_TEXT,false);
  }catch(err){setStatus('地图初始化异常，图层操作仍可用；请刷新重试',true);}
}
if(document.readyState==='complete')init();else window.addEventListener('load',init);
</script>
</body>
</html>
'''


# 政府官方公告/通知/公告的 URL -> 正式标题。
# 补充来源链接命中这些 URL 时，用官方标题替换“补充来源/补充来源2/…”；
# 政策解读、问答、提案答复、行政复议、12345 工单、媒体报道等一律保持“补充来源”。
OFFICIAL_SOURCE_TITLES = {
    'https://epaper.cz001.com.cn/czrbpaper/pad/con/202610/29/content_190318.html': '常州市公安局交通管理局关于新开通高架道路限制车辆通行的通告',
    'https://cdgaj.chengdu.gov.cn/cdsgaj/tzgg/2022-08/17/content_8b27d6b2cfde4e3d8e3b161cef73fd62.shtml': '成都市公安局交通管理局关于摩托车交通秩序管理的通告',
    'https://www.dg.gov.cn/liaobu/ywdt/tzgg/content/post_4378994.html': '关于寮步镇部分道路实施临时交通管制的公告',
    'https://www.harbin.gov.cn/haerbin/c106945/202609/c01_1145040.shtml': '哈尔滨市公安交通管理局关于在市区内部分区域加强摩托车通行管理的通告',
    'https://www.hd.gov.cn/hdzfxxgk/zfgb/gb2025/gb202510/202603/t20260309_2192559.html': '邯郸市人民政府关于规范城区道路通行管理的通告',
    'https://www.huizhou.gov.cn/zmhd/jgfk/content/mpost_5476988.html': '关于《惠州市公安局关于在惠城中心区实施摩托车限制通行措施的通告（修订征求意见稿）》公开征求意见结果反馈情况的公告',
    'https://gaj.huizhou.gov.cn/gkmlpt/content/3/3840/post_3840229.html': '惠州市公安局关于惠城中心区道路交通限行通告',
    'https://ncjj.nc.gov.cn/ncjtglj/jtgg/201609/4cbbf3909ace4965b47d70e6a703f9a1.shtml': '南昌市公安局交通管理局关于摩托车禁止通行范围的通告',
    'https://qhd.gov.cn/index/news/details.html?id=526539': '秦皇岛市人民政府关于恢复实施城市区机动车尾号限行措施的通告',
    'https://www.shanghai.gov.cn/nw12344/20200814/0001-12344_28765.html': '市公安局关于印发《本市道路禁止通行、限制通行规定》的通知',
    'https://ga.sz.gov.cn/gkmlpt/content/12/12556/post_12556590.html': '深圳市公安局交通管理局关于禁止摩托车在部分道路行驶的通告',
    'https://gaj.sjz.gov.cn/columns/8b1f0c74-b14b-4979-a0d1-77274c117892/202112/15/d8243766-0bcc-4c9d-b41b-9638ec66944a.html': '石家庄市人民政府关于市区道路通行管理的通告',
    'https://www.zjtz.gov.cn/col/col1229198170/art/2026/art_ce8ca9ada93248c8a021041920397960.html': '关于台州市区内环快速路主线、一江山大道主线实行客货分道行驶的通告',
    'https://wzga.wenzhou.gov.cn/art/2020/12/23/art_1229430223_3759335.html': '温州市公安局交通管理局关于对龙湾行政区域内人力和机动客货运三轮车、摩托车实施限行的通告',
    'https://wzjj.wenzhou.gov.cn/col/col1475918/art/2026/art_f5b63a52c566415f9a943c850de8b517.html': '关于瓯越大道高架路采取交通管理措施的通告',
    'https://www.yantai.gov.cn/art/2020/12/7/art_41808_3979.html': '烟台市人民政府办公室转发市公安局关于加强和改进市区摩托车管理的意见的通知',
    'http://gat.hebei.gov.cn/default.php?do=detail&mod=article&tid=41900': '河北省公安厅对政协河北省第十三届委员会第四次会议第0635号提案的答复',
    'https://mp.weixin.qq.com/s?__biz=MzAwMjYzNjc1OQ==&mid=2650374363&idx=1&sn=edab002dd7f1b91866c50cefe04a1159&chksm=8396e9712ed525329f83ca6d02924bddfab721df8ac52da47d738d1e6f6abdf9942534519591#rd': '保定市公安局 保定市生态环境局关于加强摩托车城市通行管理的通告',
    'https://baoding.gov.cn/content-173-160607.html': '6月17日起 这些机动车禁止驶入保定主城区',
    'https://zjk.hebnews.cn/2014-07/10/content_4029164.htm': '张家口主城区道路禁行限行通告',
    'https://ga.chengde.gov.cn/art/2018/8/31/art_3023_168125.html': '承德市公安局交通警察支队关于调整主城区摩托车、三轮车限行的通告',
    'https://www.lfnews.cn/portal.php?mod=view&aid=4962': '7时至19时，市区四条道路部分路段摩托车禁行',
    'https://mp.weixin.qq.com/s?__biz=MzU2NTM4Mjk3Nw==&mid=2247565096&idx=1&sn=6dc9ffd9649b74d8c80ae2444a66c602&chksm=fd8602c649417d044d31bd2fb5886fdf9eb62a93d69263c6a4e289ce51d36137d8fd177765fa#rd': '定州市公安局 定州市生态环境局关于加强摩托车城市通行管理的通告',
    'https://xy.xinji.gov.cn/article-details/zxzl/bcc26ad5-6aa9-4fd5-a36c-ff30629a033f': '辛集市公安局治安大队开展整治“炸街摩托车”专项行动',
}


def _sources_html(sources):
    """渲染资料来源。

    - 补充来源若指向政府官方公告/通知，用官方标题替换。
    - 其余（非官方）补充来源依次标为 补充来源 / 补充来源2 / 补充来源3 …。
    """
    n = 0
    parts = []
    for t, u in sources:
        label = t
        if t == '补充来源':
            official = OFFICIAL_SOURCE_TITLES.get(u)
            if official:
                label = official
            else:
                n += 1
                if n > 1:
                    label = '补充来源%d' % n
        parts.append('<a href="%s" rel="noopener" target="_blank">%s</a>'
                     % (html.escape(u, quote=True), html.escape(label)))
    return '\n    '.join(parts)


def render(data, out_path):
    d = data
    subs = {
        '__TMAP_KEY__': TMAP_KEY,
        '__TITLE__': html.escape(d.get('title', d['city'] + '城区禁摩区域')),
        '__H1__': html.escape(d.get('h1', d.get('title', d['city'] + '城区禁摩区域'))),
        '__CITY__': html.escape(d['city']),
        '__TOGGLE_ROAD__': html.escape(d.get('toggle_road', '边界道路')),
        '__ROADS_HEADING__': html.escape(d.get('roads_heading', '通告中的边界道路 / 区域')),
        '__BADGE_HOT__': html.escape(d.get('badge_hot', '中心城区禁摩')),
        '__NOTICE_NO__': html.escape(d.get('notice_no', '以官方通告为准')),
        '__BOUNDARY_BADGE__': html.escape(d.get('boundary_badge', '路口直连 · 无行车实测')),
        '__LEGEND__': d.get('legend', '紫红色线为禁摩区域边界，闭合形成禁摩合围面，含边界道路。'),
        '__LEGEND_SUB__': html.escape(d.get('legend_sub', '警用摩托车等例外情形以官方通告为准。')),
        '__ROADS__': d.get('roads_text', '、'.join(s.get('name', '') for s in d['ring_data'].get('segments', []))),
        '__DISCLAIMER__': d.get('disclaimer', '本图为技术性重建，不具法定效力；具体以现场标志与警方最新通告为准。'),
        '__SOURCES__': _sources_html(d.get('sources', [])),
        '__CREDIT__': html.escape(d.get('credit', '底图：腾讯地图 · GCJ-02 · 边界按通告/官方资料绘制')),
        '__RING_DATA__': json.dumps(d['ring_data'], ensure_ascii=False, separators=(',', ':')),
        '__LANDMARKS__': json.dumps(d.get('landmarks', []), ensure_ascii=False, separators=(',', ':')),
        '__CENTER__': json.dumps(d['center'], ensure_ascii=False),
        '__ZOOM__': str(d.get('zoom', 11)),
        '__STATUS_TEXT__': json.dumps(d.get('status_text', '已加载边界几何 · OpenStreetMap 真实路网 / 官方通告，仅供参考'), ensure_ascii=False),
        '__PROBE_TEXT__': ('本页仅绘制禁摩/限行路段，不做面状范围判定。'
                           if d['ring_data'].get('meta', {}).get('mode') == 'line' else
                           ('点击任意位置，判断该点是否落在合围范围内。'
                            if d.get('has_ban', True) and d['ring_data'].get('ring')
                            else '本页不绘制禁摩范围，无需测点。')),
        '__SCHEMATIC__': 'true' if d['ring_data'].get('meta', {}).get('mode') == 'schematic' else 'false',
        '__HAS_BAN__': 'true' if d.get('has_ban', True) else 'false',
        '__BODY_CLASS__': (
            'lineonly' if d['ring_data'].get('meta', {}).get('mode') == 'line' else
            ('nogeo' if d.get('has_ban', True) else 'noban')
            if d['ring_data'].get('meta', {}).get('mode') == 'none' else
            ('schematic' if d['ring_data'].get('meta', {}).get('mode') == 'schematic' else '')),
        '__WATERMARK__': ('<div class="wm">示意范围 · 非真实边界</div>'
                          if d.get('has_ban', True) and d['ring_data'].get('meta', {}).get('mode') == 'schematic' else ''),
        '__GEOM_SOURCE__': (
            ('<a href="https://datav.aliyun.com/portal/school/atlas/area_selector" rel="noopener" target="_blank">%s：阿里云 DataV GeoAtlas / 高德地图行政区划（GCJ-02）</a>'
             % ('路段几何' if d['ring_data'].get('meta', {}).get('mode') == 'line' else '边界几何'))
            if d['ring_data'].get('meta', {}).get('source', '').startswith('阿里云 DataV')
               and d['ring_data'].get('meta', {}).get('mode') in ('road', 'admin', 'line') else
            ('<a href="https://www.openstreetmap.org/copyright" rel="noopener" target="_blank">%s：OpenStreetMap 贡献者（ODbL，经 GCJ-02 转换）</a>'
             % ('路段几何' if d['ring_data'].get('meta', {}).get('mode') == 'line' else '边界几何'))
            if d['ring_data'].get('meta', {}).get('mode') in ('road', 'admin', 'line') else
            ('<span style="display:block;font-size:11px;color:#0f766e;margin-top:5px">边界几何：本页不绘制禁摩范围（该市市区不禁摩）</span>'
             if d['ring_data'].get('meta', {}).get('mode') == 'none' and not d.get('has_ban', True) else
             '<span style="display:block;font-size:11px;color:#92400e;margin-top:5px">边界几何：本页不绘制禁摩范围（有禁摩规定，但暂无可绘制几何）</span>'
             if d['ring_data'].get('meta', {}).get('mode') == 'none' else
             '<span style="display:block;font-size:11px;color:#92400e;margin-top:5px">边界几何：暂缺（示意范围由城市中心点生成，非路网数据）</span>')
        ),
    }
    out = TPL
    for k, v in subs.items():
        out = out.replace(k, v)
    with open(out_path, 'wb') as f:
        f.write(out.encode('utf-8'))
    return len(out.encode('utf-8'))


if __name__ == '__main__':
    data_path, out_path = sys.argv[1], sys.argv[2]
    with open(data_path, encoding='utf-8') as f:
        data = json.load(f)
    n = render(data, out_path)
    print('written', out_path, n, 'bytes')
