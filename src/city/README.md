# city

One-off scripts that reconstruct the real boundary for a specific city. Each city needed a different strategy because the notice wording, road naming, and OSM data quality differed; these are kept for reproducibility.

- `nj_build3.py` — Nanjing: stitches the south side of the G2503 ring expressway and closes it with the Yangtze main channel. Chain-level path search avoids broken node-id links.
- `gz_area.py` — Guangzhou: builds the final area from the verified chain segments.
- `gz_build.py` — Guangzhou: assembles the boundary chain from per-road segments.
- `gz_check.py` — Guangzhou: visual checks and verification of the traced segments.
- `_suzhou_diag.py` — Suzhou: diagnoses each ring road's chains, lengths, and endpoints.
- `_suzhou_fetch.py` — Suzhou: first-pass fetch of the arterial road network in tiles.
- `_suzhou_fetch2.py` — Suzhou: second-pass fetch for tiles that timed out, using stricter road classes and split boxes.
- `_suzhou_flood.py` — Suzhou: first flood-fill enclosure attempt.
- `_suzhou_flood2.py` — Suzhou: refined flood fill after adjusting the wall road set.
- `_suzhou_wallfix.py` — Suzhou: separates inner walls from outer walls (with WGS-84/GCJ-02 alignment) before re-flooding.
- `_suzhou_final.py` — Suzhou: raster cleanup (opening + hole fill + contour retrace) to produce the final single outer ring and boundary segments.
- `wx_build.py` — Wuxi: first-pass assembly of the seven-road central-city enclosure.
- `wx_build2.py` — Wuxi: refined road-chain stitching, fixing interchange crossings.
- `wx_build3.py` — Wuxi: corner anchoring and gap check before the final build.
- `wx_final.py` — Wuxi: final seven-road enclosure (81 km²); corrects the 惠钱路 cutoff and the 江海路 direction, bridges the 金城 elevated-road gap, and validates landmarks.
- `nt_final.py` — Nantong: main-city enclosure from notice roads plus the Yangtze relation (27303398) and the Kuzi Port river (160 km²); validates 濠河 / city hall / station inside and 狼山 outside.
- `xz_final.py` — Xuzhou: 3rd Ring Road enclosure (108 km²); the four elevated expressways split into opposing carriageways at interchanges, so corners are stitched by slicing opposite-direction chains and joining with short real-road links.
- `yz_final.py` — Yangzhou: 14-notice-road enclosure (26 km²); corners from pairwise junction search, multi-chain stitching with shortest-path gap walks; skips the isolated west segment of 平山堂西路 and the 运河北路 fork at the 竹西路 interchange.
- `nb_final.py` — Ningbo: eight-road central-city enclosure (211 km²); follows one continuous elevated layer for the north boundary, fills interchange gaps by shortest paths on the real network, and bridges the disconnected north-east interchange with a short straight link.
- `wz_final.py` — Wenzhou: ten notice roads plus the Oujiang river centreline (70 km²); corner intersections by pairwise search, real-network shortest-path gap fills, and short straight links along road direction at river banks and the south-east junction. Hangzhou's four-district union uses `geo/admingeo.py` directly and has no dedicated city script.
- `jx_final.py` — Jiaxing: 3rd Ring Road enclosure (101 km²); east/south/north-west sides from the named OSM roads, with the two gaps (OSM has no 三环西路) closed by real-network shortest paths along lon 120.70 and lat 30.805; north-east turn uses a short straight link along the ring's direction.
- `sx_final.py` — Shaoxing: old town inside the ring road / moat (7.4 km²); east, north and west sides each take one continuous OSM chain, the south side joins two opposing-carriageway chains, and the ~260 m north-east gap is filled by a real-network shortest path. 解放路 / 胜利路 are internal roads, not boundaries.
- `hf_final.py` — Hefei: 1st Ring Road enclosure (19.4 km²); south/west sides from named OSM chains (west takes one carriageway of the folded ring chain), north/east sides filled along the real network in the ring's direction (lat 31.88 / lon 117.30) because grade separation scattered the OSM names, with a short straight link at the south-east seam.
- `draw_lines.py` — line-only cities (Beijing, Xi'an, Jinan, Xining, Urumqi, Chongqing, Jinhua, Taizhou, Weifang, Lhasa, Yinchuan): fetches the OSM chains for roads named in the official notices and writes `_lines_*.json` with `ring: []` plus drawn segments. These pages stay notice pages with no closed polygon and no point-in-area test.
- `bj_rings.py` — Beijing: rebuilds the 2nd/3rd/4th/5th Ring mainlines from cached OSM ways. Filters by highway class (`trunk` / `motorway`, excluding service roads and ramps) and keeps every stitched chain ≥0.5 km, so all four rings are drawn in full instead of only the longest chain. Rewrites `_lines_bj.json`; run after `draw_lines.py`.
- `fz_final.py` — Fuzhou: 2nd Ring Road enclosure (46 km²); four named sides (南二环路 / 北二环 / 西二环 / 连江路 as the east side) traced from OSM chains, corner gaps filled by real-network shortest paths. Validates 三坊七巷 / 五一广场 inside and 福州南站 / 鼓山 outside.
- `xm_admin.py` — Xiamen: union of Siming and Huli districts (Xiamen Island, ~255 km²) from OSM administrative relations via mask-flood; coastline closes the polygon. Also handles retries for flaky Overpass responses.
- `zh_admin.py` — Zhuhai: Xiangzhou district (535 km²) from its OSM relation, clipped by a rectangle to exclude the Wanshan archipelago / sea area.
- `km_admin.py` — Kunming: union of Wuhua/Panlong/Guandu/Xishan/Chenggong districts (~3198 km²) via mask-flood; retries flaky Overpass responses.
- `zs_admin.py` — Zhongshan: whole-city administrative border (1893 km²) for the non-local motorcycle entry ban.
- `hz_final.py` — Huizhou: 3rd Ring enclosure (78 km²); named sides traced from OSM, river/interchange gaps closed along the road alignment.
- `dg_admin.py` — Dongguan: union of four urban subdistricts (223 km²) approximating the ring-road city ban; OSM names use 街道 not 区.
- `qz_final.py` — Quanzhou: central-city enclosure (16 km²); east/south sides from real OSM chains, north/west sides along the notice road alignment.
- `gy_final.py` — Guiyang: 1st Ring enclosure (8.6 km²); Beijing/Baoshan/Jiefang/Huaxi road chains stitched by corner direction with alignment gaps.
- `qd_final.py` — Qingdao: southern coastal enclosure (1.2 km²); Huiquan/Nanhai/Wengdeng/Hong Kong W. road chains plus coastline alignment.
- `zz_admin.py` — Zhengzhou: union of five central districts (1037 km²) approximating the statutory "built-up area" ban.
