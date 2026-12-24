# China Motorcycle Ban Map

Interactive maps of motorcycle restriction zones in **318 Chinese cities**, grouped by
provincial-level administrative region (34 provincial-level regions covered, incl. Hong Kong SAR, Macao SAR and Taiwan Province). Each city is a standalone HTML page
(English file name, Chinese interface), openable directly or via GitHub Pages.

**Live site**: https://kwuaint.github.io/china-motorcycle-ban-map/

- Index: `index.html`
- City pages: `cities/beijing.html`, `cities/shanghai.html`, `cities/changsha.html`, …

## Current release status: all 318 cities verified

| Item | Status |
| --- | --- |
| Notices, regulations, road lists, official source links | Verified city by city against official sources |
| Real, geometry-derived boundary polygons | **54 cities** (see table below) |
| Schematic / pending-verification pages | **0 cities** — none remain |
| 50 cities with linear restrictions only | Notice pages with **drawn ban road segments**, no polygon and no point-in-area test |
| 214 notice-only pages | 212 cities with no city-level motorcycle ban (incl. Lhasa/Yinchuan: expressway-only; Hong Kong, Macau and the six Taiwan cities: expressway / bridge / elevated-road only, no city-wide ban) + 2 with a night-time or displacement-based restriction that has no drawable geometry (Korla, Mianyang); **no polygon and no point-in-area test** |

Cities whose boundary is now traced on the real OpenStreetMap road network:

| Province / 省级行政区 | City | Page | Area | Method |
| --- | --- | --- | --- | --- |
| 上海市 | Shanghai | `cities/shanghai.html` | 288 km² | Central 7 districts (the 沪C restriction area), district borders |
| 天津市 | Tianjin | `cities/tianjin.html` | 430 km² | Outer Ring Road taken from its OSM route relation; interior enclosed |
| 河北省 | Shijiazhuang | `cities/shijiazhuang.html` | 96 km² | Flood-fill enclosure, boundary snapped to the 3rd Ring Road |
| 河北省 | Qinhuangdao | `cities/qinhuangdao.html` | 6.7 km² | Seasonal Beidaihe scenic-zone ban (area south of Lianfeng Rd — Dongpo Rd), enclosed by roads + coastline |
| 河北省 | Handan | `cities/handan.html` | 101 km² | Two closed restriction zones: inner ring roads (East/South/West/North Ring) + eastern extension (East Ring — Renmin — Qinhuang — Qihan/Hanlin Rd) |
| 河北省 | Baoding | `cities/baoding.html` | 123 km² | Inner area of the 2nd Ring Road traced from OSM, for the 21:00–06:00 ban on motorcycles ≥400 cc; two additional restricted road segments drawn |
| 山西省 | Datong | `cities/datong.html` | 2.9 km² | Old-city wall enclosure (the four gate inner streets 武定街/清远门内街/和阳门内街/永泰门内街), for the 24h ban on three-wheel motorcycles inside the walled city |
| 辽宁省 | Shenyang | `cities/shenyang.html` | 453 km² | G1501 outer ring taken from its OSM route relation, one carriageway traced |
| 辽宁省 | Dalian | `cities/dalian.html` | 559 km² | Union of Zhongshan, Xigang, Shahekou and Ganjingzi districts, clipped to land by the coastline; applies to non-local plates |
| 辽宁省 | Jinzhou | `cities/jinzhou.html` | 47 km² | Main-city ban zone for two-/three-wheel motorcycles, enclosed by 松坡路 / 南广路+锦南路 / 凌西大街 / 百股大桥+中环东路 (~48 km² per official notice) |
| 吉林省 | Changchun | `cities/changchun.html` | 18 km² | Six-road enclosure (Anda–Liaoning–Changbai–Yatai–Ziyou–Gongnong) traced road by road; the city is not banned city-wide |
| 黑龙江省 | Harbin | `cities/haerbin.html` | 240 km² | 3rd Ring Road enclosure incl. Yangmingtan Bridge and Binbei Bridge crossing the Songhua River; applies to local (黑A) plates |
| 江苏省 | Changzhou | `cities/changzhou.html` | 85 km² | Flood-fill enclosure, boundary snapped to the ring roads |
| 江苏省 | Yangzhou | `cities/yangzhou.html` | 26 km² | 14 notice roads traced and checked one by one (万福西路 = former 五台山路) |
| 江苏省 | Nanjing | `cities/nanjing.html` | 627 km² | South side of the G2503 ring expressway traced from OSM, closed by the Yangtze main channel; applies to non-local plates (incl. Jiangning/Pukou/Luhe/Lishui/Gaochun plates) |
| 江苏省 | Suzhou | `cities/suzhou.html` | 339 km² | 18-road central-city enclosure (苏府通〔2007〕40号) rebuilt from present-day OSM arterials; flood-fill enclosure with internal through-roads removed |
| 江苏省 | Wuxi | `cities/wuxi.html` | 81 km² | Seven-road central-city enclosure (35.9 km) routed junction to junction on OSM; only 0.9 km of interchange node links, all disclosed |
| 江西省 | Nanchang | `cities/nanchang.html` | 270 km² | 28-leg notice chain (99.3 km) routed in notice order on OSM: 南昌大道—生米大桥—赣江南大道—九龙大道—…—昌东大道; 0.8 km of junction links |
| 江苏省 | Nantong | `cities/nantong.html` | 160 km² | Main-city enclosure from notice roads plus the Yangtze shoreline (relation 27303398) and Kuzi Port river; applies all day to all two-/three-wheelers |
| 江苏省 | Xuzhou | `cities/xuzhou.html` | 108 km² | 3rd Ring Road enclosure (four elevated expressways), stitched by opposite-carriageway chain slicing at interchanges; applies to non-local plates |
| 浙江省 | Hangzhou | `cities/hangzhou.html` | 597 km² | Union of Shangcheng, Gongshu, Xihu and Binjiang districts (the post-2021 four districts corresponding to the notice's original six), administrative borders |
| 浙江省 | Ningbo | `cities/ningbo.html` | 211 km² | Eight-road central-city enclosure traced road by road; interchange gaps bridged along the real network, northern edge follows the continuous elevated ring |
| 浙江省 | Wenzhou | `cities/wenzhou.html` | 70 km² | Ten notice roads plus the Oujiang river centreline; junctions from pairwise intersection, gaps filled along the real road network |
| 浙江省 | Jiaxing | `cities/jiaxing.html` | 101 km² | 3rd Ring Road enclosure; south/east/north-west sides from OSM roads, the two gaps closed along the real road network |
| 浙江省 | Shaoxing | `cities/shaoxing.html` | 7.4 km² | Old town inside the ring road / moat (环城河); four named ring roads stitched, north-east gap filled along the real network |
| 安徽省 | Hefei | `cities/hefei.html` | 19.4 km² | 1st Ring Road enclosure (2014 notice, 24h ban); south/west sides from named OSM roads, north/east sides filled along the ring's real-network alignment |
| 安徽省 | Bozhou | `cities/bozhou.html` | 2.0 km² | Enclosure of 紫苑路/药都路/希夷大道/汤王大道 traced from OSM, 20:00–08:00 night ban (1-class acoustic zone) |
| 福建省 | Fuzhou | `cities/fuzhou.html` | 46 km² | 2nd Ring Road enclosure (2013 notice, incl. main and service roads); four named sides (南二环/北二环/西二环/连江路 east side), corner gaps filled along the real network |
| 福建省 | Xiamen | `cities/xiamen.html` | 161.8 km² | Siming + Huli districts (Xiamen Island + Gulangyu), official district boundaries from Aliyun DataV / AMap (GCJ-02), land only without sea fill; island-wide ban under the special-zone traffic regulation |
| 福建省 | Quanzhou | `cities/quanzhou.html` | 16 km² | Central-city enclosure (Pingshan/ Jiangbinbei / Chengxi roads), boundary roads excluded |
| 山东省 | Qingdao | `cities/qingdao.html` | 1.2 km² | Southern coastal enclosure (Huiquan/Nanhai/Wengdeng/Hong Kong W. roads + coastline), 24h ban |
| 山东省 | Zaozhuang | `cities/zaozhuang.html` | 8.0 km² | Xuecheng district four-boundary closure (祁连山路/黑龙江路/武夷山路/黄河路) traced from OSM, junction-to-junction ring, 4 road segments, 0 gaps; 24h ban for ≥300 cc and modified motorcycles |
| 河南省 | Zhengzhou | `cities/zhengzhou.html` | 1037 km² | Five central districts union, approximating the statutory "built-up area" ban |
| 河南省 | Anyang | `cities/anyang.html` | 20.1 km² | Four-boundary closure (人民大道/东风路/文昌大道/光明路) traced from OSM, junction-to-junction ring, 4 road segments, 0 gaps; 20:00–06:00 ban for ≥150 cc motorcycles |
| 湖北省 | Wuhan | `cities/wuhan.html` | 522 km² | 3rd Ring Road taken from its OSM route relation, one carriageway traced; river-crossing bridges included |
| 湖南省 | Shaoyang | `cities/shaoyang.html` | 59.7 km² | Whole-day fuel-motorcycle restriction inside the ring of boundary roads (北路 variants in OSM: 塔北西路/雪峰北路+南路/西湖路 etc.), outer hull of matched boundary roads; several official road names (双坡路/佘湖桥/邵洲路/资兴路/红星路/西湖北路) are absent from OSM |
| 湖南省 | Changsha | `cities/changsha.html` | 241 km² | Early flood-fill enclosure from notice boundary roads (rolled back at user request) |
| 广东省 | Shenzhen | `cities/shenzhen.html` | 1935 km² | Union of 9 districts + Dapeng New Area, clipped to land by the coastline |
| 广东省 | Guangzhou | `cities/guangzhou.html` | 519 km² | 18 northern boundary roads checked segment by segment; east/south/west sides are district borders (Huangpu–Zengcheng, Haizhu/Huangpu–Panyu, Liwan/Baiyun–Foshan) |
| 广东省 | Zhuhai | `cities/zhuhai.html` | 535 km² | Xiangzhou district administrative border (islands clipped); no motorcycle registration and non-local entry ban |
| 广东省 | Zhongshan | `cities/zhongshan.html` | 1893 km² | Whole-city administrative border; non-local motorcycles banned except national/provincial through-routes |
| 广东省 | Huizhou | `cities/huizhou.html` | 78 km² | 3rd Ring / Huixin Ave enclosure traced from OSM, including the跨东江 river crossing |
| 广东省 | Dongguan | `cities/dongguan.html` | 223 km² | Union of the four urban subdistricts (莞城/东城/南城/万江), approximating the ring-road city area ban |
| 广东省 | Foshan | `cities/foshan.html` | 642 km² | Four disjoint ban zones (Chancheng+Guicheng, Daliang, Hecheng, Xinan) drawn as separate polygons |
| 广东省 | Zhanjiang | `cities/zhanjiang.html` | 182.9 km² | Union of Chikan + Xiashan districts (official Aliyun DataV district borders, GCJ-02), offshore islands clipped; non-local plates banned, registration frozen since 2002 |
| 广西壮族自治区 | Nanning | `cities/nanning.html` | 314 km² | Flood-fill enclosure, boundary snapped to the ring expressway |
| 广西壮族自治区 | Guilin | `cities/guilin.html` | 2.25 km² | Inner ring (滨江路–凤北路–翊武路–丽泽桥–信义路–南环路) sliced from real road centrelines; 4 junction gaps routed through real streets, 0 gaps |
| 广西壮族自治区 | Liuzhou | `cities/liuzhou.html` | 50.4 km² | Ring notice roads (东环路–燎原路–柳石路–银山隧道–航银路北段–城站路–龙屯立交桥–柳太路–潭中西路–双冲大桥–胜利路–河东大桥–河东路) sliced from real centrelines; gaps routed along real streets |
| 四川省 | Chengdu | `cities/chengdu.html` | 191 km² | Flood-fill enclosure, boundary snapped to the 3rd Ring Road |
| 贵州省 | Guiyang | `cities/guiyang.html` | 8.6 km² | 1st Ring Road enclosure (Beijing/Baoshan/Jiefang/Huaxi roads), non-local plate ban |
| 云南省 | Kunming | `cities/kunming.html` | 3198 km² | Union of Wuhua/Panlong/Guandu/Xishan/Chenggong districts; ban on newly registered and out-of-area motorcycles |
| 云南省 | Shangri-La | `cities/xianggelila.html` | 1.33 km² | Dukezong old-town core area (OSM area way 763318050, tourism=attraction) for the timed fuel-motorcycle/non-motor restriction, effective 2026-10-01; reference extent, not an official red line |
| 新疆维吾尔自治区 | Kashgar | `cities/kashi.html` | 3.7 km² | Inner 1st Ring enclosed by 帕依纳普路–吐曼路–亚瓦格路–色满路–尤木拉克协海尔路–克孜勒都维路–健康路 (boundary roads included), sliced from OSM centrelines and stitched at their real junction; 亚瓦格路 missing in OSM so that link follows old-town streets; 24h fuel-motorcycle ban, electric motorcycles exempt |

Several cities need a note on representation:

- **Source refresh (all polygon cities)**: each page's primary source was replaced with the newest available
  government / police / judicial source where one could be confirmed (government portals, public-security
  bureaus, transport departments, 12345 answers and administrative-review decisions). A few cities still
  cite a police WeChat account or a local government media report when no web page from the issuing
  department is publicly available; those are marked as such on the page.
- **Datum audit (2026-12-18)**: every drawn layer was checked against OSM road geometry.
  Twelve older polygon layers (Fuzhou, Quanzhou, Ningbo, Jiaxing, Huizhou, Nantong, Wenzhou,
  Yangzhou, Hefei, Guiyang, Shaoxing, Qingdao) were still stored in raw WGS-84, so they rendered
  about 500 m south-west of the Tencent (GCJ-02) basemap roads; all were converted to GCJ-02.
  All 54 polygon pages and 50 line pages now share the GCJ-02 datum; the remaining high-latitude
  layers were verified aligned to OSM roads / administrative borders.
- **Beijing, Xi'an, Jinan, Xining, Urumqi, Chongqing, Jinhua, Taizhou, Weifang, Tangshan,
  Zhangjiakou, Chengde, Langfang and Dingzhou** have no single closed ban polygon: their latest
  official rules are plate-, road-, time-, vehicle- or displacement-based. Their pages are line pages,
  drawing the restricted roads / expressways / tunnels as magenta line segments from the real
  OpenStreetMap network. No closed area is drawn and no point-in-area test is offered.
  Cities with no city-level motorcycle ban — Taiyuan, Hohhot, Lanzhou, Xingtai, Cangzhou, Hengshui,
  Xinji, **Lhasa and Yinchuan** — are notice-only pages. Lhasa and Yinchuan have no city ban: the
  expressway-only ban is a province/region-wide rule, so no highway lines are drawn on their pages.
- **Shanxi province (10 cities verified from official sources)**: **Datong** has a closed old-city
  wall enclosure (three-wheel motorcycles banned 24h inside the walled city, drawn from the four gate
  inner streets); **Xinzhou, Yangquan and Yuncheng** have drawable line restrictions from real OSM
  roads, shown as non-closed magenta line segments:
  Xinzhou (24h fuel-motorcycle ban inside the four-boundary city zone — Xulai St, Nanhuan St, G108/G208
  outer rings), Yangquan (three-wheel motorcycles banned on four "civilized demonstration streets"),
  Yuncheng (three-wheelers restricted in the central-city enclosure 07:00–20/22:00). Datong additionally
  bans fuel two-/three-wheelers on the Tongmei elevated expressway and fuel three-wheelers on the
  Yungang scenic road (S339), but these lack OSM matches so only text is shown.
  Where a named road has no OSM match (e.g. G108/G208 outer rings, the Tongmei expressway, S339), only
  the verifiable segments are drawn and the rest are described in text. **Changzhi, Jincheng, Shuozhou,
  Jinzhong, Linfen and Lvliang** have no permanent city-wide motorcycle ban (Changzhi's 2022 Binhu Ave
  ban was a temporary measure that has expired; Jincheng exempts two-/three-wheelers from plate-based
  limits; the others rely on temporary controls or violation enforcement only), so they stay notice-only.
- **Inner Mongolia (8 cities verified from official sources; Hohhot was already verified as de-banned)**: 
  **Baotou, Hulunbuir and Tongliao** have drawable line restrictions from real OSM roads, shown as
  non-closed magenta line segments. **Baotou** restricts motorcycles 24h on the Fuxing Street
  expressway mainline (民族东路—210国道段, the former 110 national highway city section) — its earlier
  multi-road ban notice was repealed in May 2025, leaving the expressway as the only standing ban.
  **Hulunbuir** bans motorcycles and e-bikes 24h on two Hailar riverside road segments (滨河东路
  呼伦桥—安达大桥 and 滨河西路 新港二路—海拉尔桥). **Tongliao** restricts motorcycles ≥250cc to
  22:00–06:00 inside the development-zone ring (北兴路—北绕城线—创业大道—霍林河大街—柳荫路); the four
  drawable ring roads are shown, but 北兴路 lacks an OSM match so the ring is not closed. **Wuhai,
  Chifeng, Bayannur, Ulanqab and Hinggan League** have no permanent motorcycle ban (they only run
  plate/helmet/street-racing enforcement, or ban unlicensed e-tricycles), so they stay notice-only.
- **Liaoning (12 cities verified from official sources; Shenyang and Dalian were already done)**:
  **Jinzhou** has a closed main-city ban polygon (~48 km²) for two-/three-wheel motorcycles, enclosed
  by 松坡路 / 南广路+锦南路 / 凌西大街 / 百股大桥+中环东路 (2024-06 notice). The other 11 have no
  permanent city-wide two-wheel motorcycle ban: **Benxi** fully lifted its ban in Feb 2025 (police
  reply); **Dandong** stopped issuing urban motorcycle plates in 1992 (registration restriction, no
  drawn ban area); **Anshan, Fushun, Yingkou, Fuxin and Panjin** only ban three-/four-wheelers or
  unlicensed vehicles; **Liaoyang** limits by emission standard (not motorcycles); **Tieling,
  Chaoyang and Huludao** only run helmet/street-racing enforcement, festival-time controls or
  pedestrian-street bans. All stay notice-only.
- **Jilin province (8 cities verified from official sources; Changchun was already done)**:
  **Liaoyuan** bans motorcycles (except two-wheel e-motorcycles) 24h on two central roads around the
  大什街 business district — 人民大街 (辽河大路—泰安大路段) and 西宁大路 (康宁大街—长寿街段) — with
  camera enforcement, drawn as non-closed OSM line segments. **Yanbian (Yanji)** bans motorcycles on
  the whole length of 光明街 (友谊路—爱丹路): time-limited 08:00–16:00 from 2018, tightened to a
  full-day ban in Jul 2019 (200 yuan fine + 3 points), drawn as an OSM line. The other 6 have no
  standing two-wheel motorcycle ban: **Jilin City** police confirmed in Dec 2024 that all past ban
  notices had lapsed under the 5-year validity rule and compliant motorcycles can be registered;
  **Siping** bans only three-wheel motorcycles on listed roads plus the 南湖立交桥 flyover; **Tonghua**
  and **Baicheng** only run helmet/plate/street-racing enforcement (no official ban notice found);
  **Baishan** bans fuel/electric three- and four-wheelers (not two-wheelers) in a 浑江区 enclosure
  24h; **Songyuan** bans three-wheel motorcycles and non-standard vehicles city-wide, not compliant
  two-wheel motorcycles. All stay notice-only.
- **Heilongjiang (11 cities verified from official sources; Harbin was already done)**:
  **Qiqihar, Jiamusi and Shuangyashan** have drawable line restrictions from real OSM roads: Qiqihar
  bans motorcycles 06:00–20:00 on 龙华路/卜奎大街/站前大街/青云街/新明大街 etc.; Jiamusi bans two-/
  three-wheelers 06:00–21:00 on ten named roads (长安路/西林路/光复路 etc.); Shuangyashan bans
  motorcycles on a section of 新兴大街. **Daqing** police confirmed in Apr 2026 that "motorcycles
  are not restricted in Daqing" (only three-wheelers are banned on some roads); **Mudanjiang, Jixi,
  Hegang, Yichun, Qitaihe, Heihe and Suihua** only run enforcement/"strict road" measures or ban
  three-wheelers — no standing two-wheel ban. All stay notice-only.
- **Jiangsu, Zhejiang, Anhui and Fujian (31 cities verified from official sources)**:
  Drawable restrictions: **Bozhou** is drawn as a **closed 2.0 km² polygon** (紫苑路/药都路/希夷大道/汤王大道
  enclosure, 20:00–08:00 night ban, point-in-area test passes); the rest are line segments / four-boundary
  approach roads from OSM: **Huaian** (2003 plate-managed old-city enclosure — north 长江路, east 翔宇大道,
  south 里运河/canal bank, west 西安路), **Yancheng** (traffic-management core zone ban on all motorcycles —
  north 新洋港, east 通榆河 river, south 盐渎路, west 西环路), **Huzhou** (three enclosed no-motorcycle
  blocks in the center city, 2018 notice), **Zhoushan** (海天大道 etc. motorcycle ban + fuel-moto limits),
  **Bengbu** (seven roads 21:00–06:00 fuel-moto limit), **Chuzhou** (five roads 22:00–06:00 ban on ≥300cc
  motorcycles, effective Nov 2026) and **Zhangzhou** (center-city 24h ban: 九龙大道 west, 江滨路 north,
  西洋坪路 east, 漳华路 south; plate issuance frozen in 芗城/龙文). The other 23 cities have no standing
  two-wheel motorcycle ban: several police departments explicitly confirmed this (Ma'anshan "no ban policy",
  Huangshan "no ban zone", Fuyang "no ban measure", Daqing "not restricted"), while others only ban
  three-wheelers/non-standard vehicles, restrict on flyovers/tunnels/expressways, or run helmet/noise
  enforcement. Third-party aggregator ratings for this region were frequently wrong and were not relied
  upon. All stay notice-only.
- **Tangshan** (`cities/tangshan.html`, 说明页) restricts motorcycles only on three trunk roads at set
  times: 建设路 (大庆道—南湖大道) and 北新道 (站前路—龙泽路) 07:00–19:00, and 新华道 (站前路—龙泽路)
  07:00–21:00; all other roads allow legal motorcycles. Source: Tangshan municipal government notice
  (2026-04-30) and the 2026-11-18 official reply on the 问政唐山 platform. The six all-day bans in the
  2025-12-31 draft were not adopted. The three roads are drawn from the real OSM network; no closed area.
- **Chongqing** (`cities/chongqing.html`, 说明页) has no city-wide enclosed ban zone: motorcycles are
  banned from expressways and the Inner Ring Expressway, plus a few road/time-specific restrictions.
  Drawing a closed polygon would be misleading, so the page lists the restricted roads instead.
- **Jinhua** (`cities/jinhua.html`, 说明页) likewise has no *active* enclosed ban zone. Its effective
  rules are all line-based: motorcycles are barred from the 1st Ring Expressway (环城东/南/西/北路),
  and ≥250 CC bikes are banned 20:00–06:00 on four Shuanglong scenic-area roads (罗电线, 新朝线, 金九线,
  赤黄公路). A draft rule for the area inside the 2nd Ring Road (≥240 mL, 22:00–06:00) had completed
  public consultation but, as of 2026-01, had no formally published commencement notice, so no polygon
  is drawn from it. Drawing a closed polygon for line-based rules would be misleading.
- **Taizhou** (`cities/taizhou.html`, 说明页) is also line-based only: ≥300 mL two-wheelers are banned
  at set times on a handful of roads in Jiaojiang (白云山中路, 市府大道, 枫南路), Huangyan (县前街) and
  Luqiao (文化路, 南官大道, 双水路), and motorcycles are barred from the 内环快速路主线 and
  一江山大道主线. These are separate road segments, not a closed zone, so no polygon is drawn.
- **Qinhuangdao** (`cities/qinhuangdao.html`) has layered controls, not one citywide ban. The drawn
  polygon is the Beidaihe tourism-season ban zone (2026-07-01～08-31): motorcycles and e-trikes are
  barred all day from the area south of 联峰路 — 东坡路 (exclusive), traced from the real Lianfeng Rd,
  Dongpo Rd and the coastline. Additional rules are text-only: a 22:00–06:00 ban on ≥250 CC bikes in
  the noise-control zone (the Binhai Ave section is drawn as a reference line), a ban on out-of-district
  plates in the Haigang/Shanhaiguan/Beidaihe urban roads, and weekday plate-number restrictions that
  include non-electric motorcycles. Source: Qinhuangdao public-security notice 2026-06-18 and the
  Hebei provincial police 2026 proposal reply. The polygon applies only in the tourism season.
- **Handan** (`cities/handan.html`) has two closed all-day motorcycle restriction zones under the
  municipal notice 邯政规〔2025〕5号 (2025-12-27, valid for two years): the inner ring enclosed by
  东环路—南环路—西环路—北环路, and the eastern extension enclosed by 东环路—人民路—秦皇大街—
  齐邯线 (mapped to the current OSM name 邯临公路/邯临路). Both polygons are traced from the real
  road network. Riders needing access must carry a police-issued permit; electric tricycles follow a
  separate stock-reduction rule on named roads, which is described in text rather than drawn.
- **Hebei province** was completed against the Hebei provincial public-security reply of 2026, which
  confirms Shijiazhuang and Handan as all-day core-city bans, Chengde as a time-window area ban,
  Tangshan/Langfang/Zhangjiakou as time-window road bans, Qinhuangdao as a seasonal scenic-zone ban,
  Baoding and Dingzhou as night-time bans on motorcycles ≥400 cc, and no motorcycle restriction in
  Cangzhou, Xingtai or Hengshui. Baoding's inner 2nd-Ring area is drawn as a polygon; Tangshan,
  Zhangjiakou, Chengde, Langfang and Dingzhou are drawn as the official road segments only (with
  Chengde/Dingzhou boundary roads that exist in OSM), without forced closure. Xingtai, Cangzhou,
  Hengshui and Xinji are text-only notice pages.
- **Guangzhou**'s notice also names two detached zones, the Guangzhou Higher Education Mega Center
  (大学城) and the Guangzhou South Railway Station area (广州南站). Neither is drawn on the page; the
  polygon covers the central-urban area only. On the northern boundary, two short links (about 1.4 km
  in total) are straight connectors because OSM has 中成路 as a dead-end spur and no 元岗路–天源路 link.
- **Shanghai** restricts by plate class. The polygon shown is the **沪C plate area** (central 7 districts);
  the 三纵三横 main-road ban for 沪A/沪B and the wider non-local plate area differ and are described in text.
- **Nanjing** restricts by plate origin: the polygon is the area south of the Yangtze inside the ring
  expressway, where non-local plates (including Jiangning, Pukou, Luhe, Lishui and Gaochun district
  plates) are banned. The northern edge follows the Yangtze **main channel centreline** (not the
  riverbank); the ring-expressway bridge ends are joined to the channel by short straight links
  (about 3.5 km each, around the Nanjing Yangtze River Bridge). Local urban plates are not restricted
  by this area.
- **Suzhou**'s enclosure comes from a 2007 notice (苏府通〔2007〕40号, confirmed still in force by
  苏府通〔2023〕1号 and cited in a 2025 administrative review). Several listed names — 阳澄路, 双阳路,
  新机场路, 227省道分流线 — no longer exist under those names in OSM, so the polygon was rebuilt from
  present-day equivalents (阳澄湖大道, 苏虹路, 吴中大道, 苏虞张公路连接线, 中环北线 / 中环西线 and others)
  using flood-fill enclosure, with roads crossing the interior removed. The southern edge near
  吴东路–东吴南路 indents with the current network and may differ from the notice's original intent.
  The notice also excludes the 312国道 segment *inside* the zone.
- **Dalian** restricts by plate origin: the polygon is the four central districts where **non-local plates**
  are banned all day. Local-plate motorcycles may ride freely except on the listed roads, tunnels and
  elevated sections, so the polygon does not apply to them. A draft core-area restriction planned for
  2027 is not yet in force and is not shown.
- **Xuzhou** restricts by plate origin: the polygon is the area inside the 3rd Ring Road, where **non-local
  plates** (including Tongshan and Jiawang district plates) are banned all day on interior roads; local
  plates are not subject to this area. A separate 2025 rule bans motorcycles from all main-city elevated
  expressways — a linear ban, not drawn here. The notice's second enclosed area (新城区, bounded by
  Yingbin Avenue / Hanyuan Avenue / the Old Yellow River) and 40 named banned roads are likewise not drawn.
- **Wuxi**'s enclosure is the seven-road central-city area (江海路 / 金城路 / 环湖路 / 梁湖路 / 钱荣路 /
  惠钱路 / 钱皋路), 35.9 km routed road by road on OSM. The boundary roads meet at elevated interchanges
  where carriageways split; only ~0.9 km in total (凤翔路立交 ~0.5 km, 江海南路—江海东路 0.2 km,
  钱皋路北延 0.1 km, 金城路 0.1 km) is linked at junction nodes and is disclosed on the page.
- **Nanchang**'s enclosure is the 2016 central-city notice chain, now rebuilt as 28 legs / 99.3 km /
  270 km² on real OSM roads, in notice order from 昌南大道 through 生米大桥 — 赣江南大道 — 九龙大道 —
  枫生快速路 (incl. 西一环路) — 昌西大道 — 庐山中大道 — 金山大道 (incl. elevated) — 英雄大桥 —
  沿江北大道 — 昌东大道 — 艾溪湖/天祥/紫阳/瑶湖 — back to 昌南大道. Only 0.8 km of junction/ramp
  links remain (each ≤60 m).
- **Yantai** is now a line page: the June 2022 notice bans motorcycles only on 滨海北路 / 滨海中路 /
  滨海东路 (36.5 km, drawn from OSM named road chains); the 2006 芝罘/莱山 area notice is superseded and
  is no longer drawn.
- **Nantong**'s enclosure follows notice roads on the west/north/east and closes along the **Yangtze
  shoreline** plus the Kuzi Port river on the south; interior roads named in the notice (江海大道, 通京大道)
  are not treated as boundaries. Historical breaks where roads no longer meet are joined by short straight links.
- **Hangzhou** restricts by administrative area: the polygon is the four districts Shangcheng, Gongshu,
  Xihu and Binjiang. The 2017 notice names six pre-2021 districts (上城, 下城, 江干, 拱墅, 西湖, 滨江);
  after the 2021 reorganisation 下城 merged into 拱墅 and 江干 into 上城, so the four current districts cover
  the same area. A 2026 police answer also includes 钱塘区下沙/白杨街道 (the former 江干区下沙片区) in the
  ban area; that sub-area is described in text but not yet drawn. Motorcycles registered in the six districts
  before the notice may ride on designated routes with police approval.
- **Ningbo**'s enclosure follows the eight roads named in the 2012 notice (北环东路/西路, 机场北路/机场路,
  鄞州大道, 鄞县大道, 东环南路/北路); a 2026 administrative-review decision confirms it is still in force.
  Several roads exist as both ground level and elevated carriageways in OSM, so the boundary follows one
  continuous layer; gaps at interchanges are filled by shortest paths on the real network, with one short
  straight link at the north-east interchange. Some interior roads and the airport are exempt corridors.
- **Wenzhou**'s enclosure follows the ten roads listed in the 2025-04-11 notice plus the **Oujiang river
  centreline** on the north. The notice's 双南线 has moved and no longer meets the north-west corner, so the
  corner goes directly 翠微大道 → 泰力路; other gaps are filled by real-network shortest paths and short
  straight links along road direction. Three smaller time-limited zones and line-based bans elsewhere in
  the notice are not drawn.
- **Jiaxing** restricts by time window and vehicle type inside the 3rd Ring Road: 7:00–21:00 for
  three-wheelers (正三轮 / 电动三轮) and 22:00–06:00 for two-wheelers of 250 mL or more (excluding
  scooters without a manual clutch); other motorcycles are not restricted by this area. OSM labels the
  east (三环东路), south (三环南路) and north-west (三环北路) sides but has no 三环西路, so the south-west
  and north-east gaps were closed along the real road network (lon 120.70 and lat 30.805 respectively),
  not by straight shape-fitting. The all-day ban on the urban expressways (内环 / 机场 / 湘家荡 / 嘉平)
  is a line-based rule and is not drawn on this area map.
- **Shaoxing**'s ban covers the old town inside the 环城河 moat (including the 环城路), about 8.3 km² in
  the 2001 scheme; locally-plated (越城 / 柯桥) motorcycles may enter at night (19:00–07:00 in summer,
  18:00–07:00 otherwise; 解放路 and 胜利路 from 21:00), while non-local and high-emission bikes are
  barred around the clock. The polygon follows the four named OSM ring roads; 解放路 / 胜利路 are
  internal roads with special night hours and are not used as the boundary.
- **Hefei**'s 2014 notice bans motorcycles around the clock inside the 1st Ring Road (17.2 km, excluding
  the ring itself). The ring was elevated/grade-separated, so OSM only labels fragments of the four
  一环 roads; the south and west sides follow the named OSM ways, while the north (lat 31.88) and east
  (lon 117.30) sides are filled along the real network in the ring's direction. The 2nd Ring rule for
  non-local plates and the elevated-road/overpass bans are line- or plate-based and are not drawn.

**Label consistency (2026-12-18)**: pages and index cards now use one classification — **禁摩区域**
(polygon), **禁摩/限行路段** (line), **禁摩规定·说明页** (restriction exists but no drawable geometry),
and **不禁摩·通行说明** (no city-level ban). Lhasa, Yinchuan and Weifang were fixed: Lhasa and
Yinchuan are 市区不禁摩 (only the region-wide expressway ban applies) and stay notice-only without
drawn highway lines; Weifang has a real city restriction (宝通街高架) and is counted as a line page.
Ankang and Tianshui were reclassified the same way: their controls (a riverside path banning all
vehicles / station-front road management) are not standing two-wheeler bans, so they are no-ban
notice pages.

**Why many cities show no area**: a polygon needs the listed roads to form a *closed* loop in
OpenStreetMap. Many notices only name the roads where riding is banned (not a closed perimeter), several
listed roads do not exist under that name in OSM, and some ring roads change names at bridges and tunnels
which can leave kilometre-scale gaps. Closing those gaps with a straight line would be shape-fitting,
which this project explicitly avoids, so those cities show only the matched line segments (if any) or a
notice-only page. Line-, time-, plate- and displacement-based rules are never forced into a closed shape.

## Coverage by boundary type

| Page type | Count | Notes |
| --- | --- | --- |
| Enclosed area polygon | 54 | Traced from real OSM roads or official administrative borders (road-list / ring-road / admin-area bans; includes the Dukezong old-town scenic area) |
| Line-only restriction | 50 | Official restricted roads drawn as magenta segments; no closed area and no point-in-area test |
| Notice-only (no drawn geometry) | 214 | 212 cities with no standing city-level two-wheeler ban (incl. expressway-only Lhasa/Yinchuan; Hong Kong, Macau and Taiwan cities) + 2 with a restriction whose geometry cannot be built from real OSM roads (Korla, Mianyang) |

> Dalian (`dalian.html`) is classified as **restricted**, not lifted: under the 2025-04-21 notice local
> plates may use most roads except 32 expressways, tunnels and viaducts, while **non-local plates are
> banned around the clock in Zhongshan, Xigang, Shahekou and Ganjingzi (including the Hi-Tech Zone)**.
> The November 2026 draft core-area restriction notice has not taken effect.

## Verification of Shandong / Jiangxi / Henan / Hubei / Hunan (this release)

62 cities across these five provinces were checked city by city against official traffic-police
notices and government hotline replies. Most have **no standing two-wheeler ban**: restrictions are
limited to three-wheelers, urban expressways/viaducts, high-displacement motorcycles at night,
event-based temporary controls, or general law-enforcement campaigns — these are shown as
notice-only pages with no drawn boundary. Cities with a traceable restriction are:

- **Shaoyang (邵阳)** — real polygon (59.7 km²): whole-day fuel-motorcycle restriction inside the ring of boundary roads; electric motorcycles exempt. Outer hull of matched roads (several official names are missing from OSM).
- **Zaozhuang (枣庄·薛城区)** — real polygon (8.0 km²): four-boundary closure 祁连山路/黑龙江路/武夷山路/黄河路, ring built from actual junction intersections, 0 gaps.
- **Anyang (安阳)** — real polygon (20.1 km²): four-boundary closure 人民大道/东风路/文昌大道/光明路, ring built from actual junction intersections, 0 gaps.
- **Ganzhou (章贡区)**, **Ji'an (吉州区)**, **Jiujiang (长虹大道)**, **Hebi (鹤壁)**, **Yichang (宜昌 inner ring)**, **Hengyang (衡阳)** — line pages drawing the official boundary roads / restricted road sections from OSM, not closed polygons.

Refinement pass (this release): opposite carriageways are no longer stitched into out-and-back loops —
each named road is rebuilt as a single clean centreline, parallel duplicates are removed, and the
four-boundary cities use a junction-candidate DP to pick the real corner intersections. Jiujiang now
matches the notice length (长虹西大道 + 长虹大道 ≈ 9.0 km, notice says 8 km). Where a notice names a
boundary road that OSM does not carry (e.g. 双坡北路/佘湖桥/邵洲路/天竺山路/金螺大道/淇滨大道), that
road is intentionally omitted rather than approximated, and this is stated on the page.

The red line follows the real OSM road alignment; where a notice names only a rough four-sided area,
the line is a reference to the named boundary roads and is not a legal boundary. Requests to the map
data provider were throttled to avoid rate limiting.

## Verification of Guangdong / Guangxi / Hainan / Sichuan / Guizhou (this release)

53 cities across these five provinces (including autonomous regions) were checked city by city against
official traffic-police notices, government replies and hotline answers. 44 of them have **no standing
two-wheeler ban**: controls are limited to three-wheelers, expressways/viaducts, night-time
high-displacement restrictions, or **temporary enforcement campaigns** (e.g. 无牌无证/非法改装
专项整治) — shown as notice-only pages with no drawn boundary. Cities with a traceable restriction are:

- **Zhanjiang (湛江)** — real polygon (182.9 km²): the union of Chikan and Xiashan districts (the urban
  centre), official district borders from Aliyun DataV / OSM, GCJ-02; non-local plates banned and
  registration frozen since 2002. Mazhang, Potou and the offshore islands are outside.
- **Guilin (桂林)** — real polygon (2.25 km²): inner-ring roads (滨江路–凤北路–翊武路–丽泽桥–信义路–南环路)
  sliced from OSM centrelines; 4 junction gaps routed through real streets, 0 gaps, no self-intersections.
- **Liuzhou (柳州)** — real polygon (50.4 km²): the 2003/2005 ring of notice roads (东环路–燎原路–
  柳石路–南二环路西段/银山隧道–航银路北段–城站路–龙屯立交桥–柳太路–潭中西路–双冲大桥–胜利路–
  河东大桥–河东路), sliced from OSM centrelines; missing links routed along real streets, 0 gaps.
- **Shantou (汕头)**, **Zhaoqing (肇庆)**, **Beihai (北海)**, **Sanya (三亚)**, **Xichang (西昌)**,
  **Anshun (安顺)** — line pages drawing the official boundary roads / restricted road sections from OSM,
  not closed polygons (unclosed boundary roads, water/coastline edges or only one named segment).

Notes on quality: every boundary road is matched by name against OSM, opposite carriageways are reduced
to a single centreline, and junctions are connected only along real roads (never straight-line bridges).
Where a notice names a road OSM does not carry (e.g. 汕樟北路/泰山路 in Shantou, 御海路/鹿回头路 in Sanya,
廉州湾大道延长线 in Beihai), it is omitted and stated on the page. Overpass requests were serialised with
caching and back-off to avoid rate limiting.

## Verification of Yunnan / Shaanxi / Gansu / Qinghai / Ningxia / Xinjiang (+ Chongzuo)

45 remaining cities (33 in the Yunnan–Shaanxi–Gansu file, 12 in the Qinghai–Ningxia–Xinjiang file,
plus Chongzuo in Guangxi) were checked against official notices, government replies and traffic-police
answers. 37 have **no standing two-wheeler ban** (three-wheeler-only, low-speed EV, expressway, plate or
noise limits, or enforcement campaigns only) and are notice-only pages. Cities with a traceable
restriction:

- **Kashgar (喀什)** — real polygon (3.7 km²): 24h ban on fuel motorcycles (two- and three-wheel)
  inside the 1st Ring, bounded by 帕依纳普路–吐曼路–亚瓦格路–色满路–尤木拉克协海尔路–克孜勒都维路–健康路
  (boundary roads included); electric motorcycles exempt. Six named roads are matched from OSM
  centrelines and sliced at their real junction; 亚瓦格路 is absent from OSM, so that link follows
  old-town streets instead of a straight chord.
- **Aksu (阿克苏)** — line page: 22:00–08:00 ban for ordinary two-wheelers ≥245 cc on 30 named roads;
  14 are matched in OSM (including renamed/split roads 前进东路, 南昌东路, 新华街, 王三路, 迎宾路).
- **Yan'an (延安)** — line page: peak-hour (07:00–09:00, 17:00–20:00) ban on "five vehicle types"
  (incl. two-wheel motorcycles) on 北大街/二道街/大桥街/中心街/东大街, part of 南大街 and the new-district
  roads; 中心街、二道街、大桥街 are matched.
- **Pingliang (平凉)** — line page: motorcycles barred from 东西大街 (解放路—西城路段) and from
  east–west through-riding on 崆峒大道.
- **Mengzi (蒙自)** — line page: the current 2005 notice bans ≥200 cc two-wheelers all day
  on 人民路/南湖环路/天马路/凤凰路/明珠路/文萃路/银河路; the new 蒙政规〔2026〕3号 (from 2027-01-01)
  bans ≥300 cc 19:00–07:00 inside 贲古路—红河大道—北京路—龙树路—龙井路. Segments are drawn from OSM
  (龙树路 missing → not drawn; 龙井街 mapped to 龙井路).
- **Notice-only with an active restriction (no geometry)**: **Korla (库尔勒, page renamed from
  Bayingolin/巴音郭楞; `cities/kuerle.html`, old `bayinguoleng.html` redirects)** restricts ≥249 cc
  two-wheelers 23:00–08:00 only (daytime and sub-249 cc motorcycles are allowed) inside
  新城北路/石化路/复兴大道/天山路 — OSM only matches 新城北路 and 石化路/石化大道, so the area
  cannot be closed; **Mianyang (绵阳)** restricts ≥240 mL fuel two-wheelers
  (clutchless/automatic excluded) 22:00–06:00 inside the 2nd Ring Road (excluding the ring) from
  2026-11-01 — the ring is fragmented at interchanges in OSM (gaps ~0.6 km), so no polygon is drawn.
  Ankang (安康) and Tianshui (天水) are no-ban notice pages: their controls are a riverside path banning
  all vehicles and station-front road management, not standing two-wheeler bans.

Notes: 崇左 restricts only three-wheelers and low-speed EVs 07:00–22:00; 伊宁's ≥249 cc night ban is
still a draft; 石河子 restricts only heavy diesel trucks; several cities (曲靖, 楚雄, 咸阳, 渭南) have
explicit police/government replies confirming no motorcycle ban.

## Late additions (2026-12-22): Mianyang, Shangri-La, Hezuo

- **Mianyang (绵阳), Sichuan** — notice-only with an active restriction (no geometry). From 2026-11-01
  (5-year validity), inside the 2nd Ring Road (excluding the ring itself), fuel two-wheelers ≥240 mL
  (clutchless/automatic excluded) are banned 22:00–06:00; military/police/fire/emergency-repair vehicles
  are exempt. The 2010 built-up-area restriction had expired (confirmed by the municipal police reply of
  2025-03-21). Source: joint Mianyang PSB / Ecology Bureau notice, 2026-09-30.
- **Shangri-La / Xianggelila (香格里拉), Yunnan** — real polygon (1.33 km²). The Dukezong old-town core
  area bans fuel motorcycles and non-motor vehicles (e-bikes, shared bikes, animal carts, etc.) during
  set hours: summer (May 1–Nov 30) 09:00–23:30, winter (Dec 1–Apr 30) 10:00–23:00, Spring Festival
  09:00–23:30; outside those hours compliant vehicles may enter. Electric motorcycles are not listed.
  The polygon is OSM's "独克宗古城" area (way 763318050), converted to GCJ-02 and marked as a reference
  extent rather than an official red line. Source: Dukezong Old Town Management Committee, 2026-09-29.
- **Hezuo (合作), Gansu** — line page. 当周街 is closed to motorcycles (two-wheelers and
  ≥150 mL three-wheelers) 24 hours a day under the Hezuo PSB notice of 2019-07-02; the 2017-09-29 city
  notice also requires two-wheelers to follow the 当周街 restriction and bans large-displacement
  motorcycles there. The street is drawn from the OSM same-name road (~4.0 km) and not clipped to the
  notice endpoints. The 2019 notice was issued during the "一会一节" festival period and no repeal has
  been found; rely on on-site signs.

## Hainan precision pass (2026-12-22): Haikou and Sanya

- **Haikou (海口)** — real polygon, **119.9 km²** (was a 9.3 km² fragment before). The 2012-12-25 notice
  defines the zone as the closed area bounded by the line through 13 named junctions (白驹大道×琼山大道,
  椰海大道×滨江西路, 新大洲大道×椰海大道, S81×椰海大道, 龙昆南延长线×椰海大道, 椰海大道×学院路,
  椰海大道×丘海大道, 椰海大道×海榆中线, 海榆中线×南海大道, 南海大道×科技大道, 科技大道×海盛路,
  海盛路×长秀路, 长秀路×滨海大道 to the coast), the **north coast** (including 海甸岛 and 新埠岛) and
  the **Nandu River** on the east. The ring (804 points, 12 segments) is stitched from real OSM roads
  (椰海大道, 琼山大道, 白驹大道, 南海大道, 科技大道, 长秀路, 海榆中线/永万路), the coastline ways
  around Haikou Bay / Haidian Island / Xinbu Island, and the Nandu River centreline down to its mouth.
  滨江西路, 龙昆南延长线, S81公路 and 海盛路 have no same-name way in OSM; the junction chain therefore
  follows the full 椰海大道 and neighbouring main roads for those links. Two short straight joins remain:
  the 白驹大道 river-mouth end (~0.6 km) and 长秀路 north end to the coast (~0.13 km).
- **Sanya (三亚)** — line page, re-cut to the notice: every boundary road is now **trimmed at the
  junctions named in the 2022-07-20 notice** instead of drawing whole roads. 凤凰路 9.24 km
  (海虹路口→下洋田), 榆亚路 5.32 km (解放路口→狗岭路口, was 11.34 km), 迎宾路 6.27 km
  (学院路口→海月广场, was 10.31 km), 学院路 0.54 km (迎宾路口→荔枝沟路口, was 3.93 km),
  荔枝沟路 4.45 km (凤凰路口→学院路口), 育新路 0.79 km (凤凰路口→育秀路口, was 4.09 km),
  海润路 2.65 km (凤凰路口→高架桥), 建港路 0.27 km (胜利路口→解放路口, added); 新城路/新城东路,
  三亚湾路, 光明街, 胜利路, 解放路, 狗岭路, 育秀路 stay full-length. Routes are computed on a
  vertex-level graph of the same-name OSM ways (shared OSM nodes plus ≤30 m end connections for dual
  carriageways); where 榆亚路 crosses the Sanya River (two bridge gaps, 153 m and 241 m) and where
  迎宾路 crosses 凤凰路 (193 m gap) the road is carried across by a straight join. 御海路, 海螺一路 and
  鹿回头路 are still absent from OSM.

## Tier-1/2 precision pass (2026-12-24): Quanzhou, Qingdao, Hefei, Guiyang

These four cities previously relied on hand-drawn alignment lines / whole-ring approximations. Their
boundaries are now routed along the real OSM road geometry (or OSM coastline) road by road, with no
straight-line substitutes. All coordinates are GCJ-02.

- **Quanzhou (泉州)** — **15.9 km²**, 7 segments, 121 points. The three former alignment lines (9.2 km
  total) are replaced by real roads: east 坪山路 (4.49 km) → 东湖街 (1.98 km) → 少林路 (2.03 km) →
  城北路 (0.87 km) → west 城西路 (2.12 km) → 临漳门 link (0.30 km) → south 江滨北路 (5.68 km, 临漳门
  to the 坪山路/刺桐大桥 crossing). Boundary length 17.5 km, every metre on a named road.
- **Qingdao (青岛)** — **1.9 km²** (was 1.2 km² with a straight 3 km chord for the "coastline").
  汇泉路 0.66 km, 南海路 0.86 km, 文登路 1.18 km, 香港西路 1.70 km, 太平角六路 0.16 km and the real
  OSM coastline (6.57 km, 太平角–八大关–汇泉湾–第一海水浴场) enclosing the 八大关/太平角 area; only
  two ≤75 m joins from 太平角六路 and 汇泉路 south ends down to the waterline.
- **Hefei (合肥)** — **17.4 km²** (was 19.4 km² with ~9 km of filler). The whole 1st Ring Road
  (北一环路—东一环路—南一环路—西一环路, 17.0 km) is routed on OSM trunk roads including the elevated
  sections (四里河高架, 裕溪路高架, 胜利路立交桥, 南薰门桥, 马鞍山路桥, 宁国路桥); 0 straight joins.
- **Guiyang (贵阳)** — **9.6 km²** (was 8.6 km² with four ~1.5 km straight "seams"; 花溪大道 had
  been wrongly used as the west side). The 1st Ring is now 北京路 2.36 km — 宝山北路 2.24 km —
  宝山南路 2.17 km — 解放路 3.68 km — 浣纱路 1.81 km — 枣山路 0.71 km (via 市南路/团坡桥/解放桥/
  北京西路 junction links), 13.0 km, all on real roads.

Resolved on 2026-12-24 from the same audit: **Nanchang** rebuilt as the 28-leg / 99.3 km / 270 km² ring
(OSM: 昌南大道 = 南昌大道中/东, 祥云大道 = 南昌大道西, 志敏大道 = 方志敏大道 + 志敏隧道, 富大有路 =
沿江北大道, 枫生快速路 linked by 西一环路); **Wuxi** re-routed on its seven roads (35.9 km, 0.9 km of
junction links); **Yantai** reclassified from a polygon to a 3-road line page (36.5 km) — the 2022 notice
only restricts 滨海北路/滨海中路/滨海东路 and the 2006 area notice is no longer enforced.

## Late additions (2026-12-24): Hong Kong, Macau, Taiwan Province; Korla rename; Nanchang / Yantai / Wuxi rework

- **Hong Kong (`cities/xianggang.html`)** — no city-level motorcycle ban (notice-only, no-ban). The only
  restrictions are (a) expressway vehicle spec: petrol motorcycles ≥125 cc or electric motorcycles
  ≥3 kW (from 2025-03-01), sub-spec vehicles need a Transport Department expressway permit; (b) Lantau
  closed roads: 东涌道 south of 石门甲 and all South Lantau roads need a Lantau Closed Road Permit, and
  东涌道 (石门甲—䃟石湾) is a daytime restricted zone 08:00–18:00. Probationary (P-plate) riders may use
  expressways with the P-plate restrictions (max 70 km/h, no passenger, no rightmost lane of 3+ lanes).
- **Macau (`cities/aomen.html`)** — no city-level motorcycle ban (notice-only, no-ban). 嘉乐庇总督大桥
  is a 24-hour bus/taxi/concessionaire bridge (motorcycles are an everyday commuter vehicle in Macau;
  on this bridge they must use 友谊大桥 or 西湾大桥). The 妈阁—林茂塘 bus-only lane (07:30–09:00 and
  16:30–19:00) excludes motorcycles; the lower deck of 西湾大桥 is emergency-only and closed to
  motorcycles; 西湾大桥 upper deck and 澳门大桥 have dedicated motorcycle lanes.
- **Taiwan Province — Taipei, New Taipei, Taoyuan, Taichung, Tainan, Kaohsiung** (`taibei.html`,
  `xinbei.html`, `taoyuan.html`, `taizhong.html`, `tainan.html`, `gaoxiong.html`) — none of them has a
  city-wide motorcycle ban. National freeways ban motorcycles except 国道3甲 (Taipei–Shenkeng, open to
  ≥550 cc heavy motorcycles). Provincial expressways are open to ≥250 cc heavy motorcycles and closed to
  white-plate motorcycles; exceptions banning ≥550 cc heavy motorcycles: 台65 土城一—土城, 台74
  大里二—雾峰, 台76 林厝—中兴系统, 台78 古坑—古坑系统, 台82 嘉义—水上系统, 台88 五甲系统—凤山,
  环东大道 经贸一路出口—南港连络道, 建国高架 民权东路出口—国道1号. Taipei's 10 city expressways/viaducts
  (堤顶、环东、水源、环河南北、信义、洲美、新生、建国、市民、基隆) ban white-plate motorcycles; from
  2025-02-22 the outermost lane of 堤顶大道 is open to motorcycles entering 彩虹河滨公园. New Taipei's
  新北环河快速道路 龙门路端—光环路匝道 is limited to cars and ≥250 cc heavy motorcycles. Inner-lane
  "禁行机车" markings, two-stage left turns and the 3-lane inner-lane restriction in Kaohsiung are street-level
  controls, not a closed ban area.
- **Korla (库尔勒)** — the city formerly listed as 巴音郭楞 (Bayingolin) is renamed on its page, the index,
  data and library (new slug `kuerle`, old `bayinguoleng.html` kept as a redirect). The page states clearly
  that it is not a daytime ban: only ≥249 cc two-wheelers are restricted 23:00–08:00 inside
  新城北路/石化路/复兴大道/天山路; only two of the four boundary roads exist in OSM, so no geometry is drawn.


## Naming update (2026-12-25): prefecture / league pages renamed to their main cities

Autonomous-region prefecture names are no longer used as page titles — each page is now titled by its
main city, and the old slug is kept as a redirect:

| Old title | Old slug | New title | New slug |
|---|---|---|---|
| 伊犁 (Ili) | `yili.html` | 伊宁 (Yining) | `yining.html` |
| 兴安盟 (Hinggan League) | `xinganmeng.html` | 乌兰浩特 (Ulanhot) | `wulanhaote.html` |
| 延边 (Yanbian) | `yanbian.html` | 延吉 (Yanji) | `yanji.html` |
| 湘西 (Xiangxi) | `xiangxi.html` | 吉首 (Jishou) | `jishou.html` |
| 凉山 (Liangshan) | `liangshan.html` | 西昌 (Xichang) | `xichang.html` |
| 黔西南 (Qianxinan) | `qianxinan.html` | 兴义 (Xingyi) | `xingyi.html` |
| 黔东南 (Qiandongnan) | `qiandongnan.html` | 凯里 (Kaili) | `kaili.html` |
| 黔南 (Qiannan) | `qiannan.html` | 都匀 (Duyun) | `duyun.html` |
| 红河 (Honghe) | `honghe.html` | 蒙自 (Mengzi) | `mengzi.html` |
| 西双版纳 (Xishuangbanna) | `xishuangbanna.html` | 景洪 (Jinghong) | `jinghong.html` |
| 迪庆 (Diqing) | `diqing.html` | 香格里拉 (Shangri-La / Xianggelila) | `xianggelila.html` |
| 甘南 (Gannan) | `gannan.html` | 合作 (Hezuo) | `hezuo.html` |

Only the page titles, slugs and index entries changed; the drawn geometry, status and source notices are
unchanged. Cities whose prefecture name equals the city name (昌吉, 阿克苏, 喀什, 和田, 恩施, 临夏, 楚雄,
文山, 大理) keep their names. Old URLs redirect to the new pages.


## Page features

- Tencent Map GL JS basemap (GCJ-02), public key, no login required
- Ban polygon, boundary road lines, road-name labels, reference landmarks — each layer can be toggled
- Click anywhere on the map to test whether the point falls inside the enclosed zone
- Fit view, clear markers, copy boundary coordinates
- Panel shows the full notice title, boundary road list, exceptions and source links

## Schematic / pending-verification pages (none remaining)

The 45 cities that previously carried a schematic city-location circle (Yunnan 10, Shaanxi 10, Gansu 11,
Qinghai 1, Ningxia 4, Xinjiang 7, plus Chongzuo in Guangxi) were verified one by one in the final pass
and are now real-polygon, line or notice-only pages. No schematic page remains in the repository; every
city page is backed by an official notice or a government/police reply.

## Disclaimer

This is a technical reconstruction, not an official publication. Automated matching has not been
checked intersection by intersection; same-name roads in other cities, missing segments and changes
to the notice over time are all possible. Nothing here has legal effect — always follow on-site signs
and the latest notice from the local traffic police.

Basemap: Tencent Maps (GCJ-02). Real boundary geometry: OpenStreetMap contributors (ODbL).

## Repository layout

```
index.html          Index grouped by provincial-level region
cities/             318 city pages, pinyin file names (old bayinguoleng.html kept as a redirect)
  beijing.html
  changsha.html
  …
README.md
```
