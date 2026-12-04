# China Motorcycle Ban Map

Interactive maps of motorcycle restriction zones in **55 major Chinese cities**, grouped by
provincial-level administrative region (31 regions covered). Each city is a standalone HTML page
(English file name, Chinese interface), openable directly or via GitHub Pages.

**Live site**: https://kwuaint.github.io/china-motorcycle-ban-map/

- Index: `index.html`
- City pages: `cities/beijing.html`, `cities/shanghai.html`, `cities/changsha.html`, …

## Current release status: schematic

| Item | Status |
| --- | --- |
| Notices, regulations, road lists, official source links | Verified city by city |
| Closed boundary polygons on the map | **Schematic: a city-sized ring, not the real ban boundary** |
| Changsha (`changsha.html`) | Real boundary: 19 boundary roads traced and checked one by one |
| 6 cities with no current ban | Notice-only pages, **no polygon and no point-in-area test** |

**Why schematic**: a real boundary requires "road names from the official notice → real road network
from OpenStreetMap → connect at intersections into a closed ring". While this set was produced, the
public Overpass API was globally failing (every mirror reported a missing `osm3s_osm_base` database),
so real road geometry could not be fetched in bulk. Every affected page is explicitly labelled
"schematic extent · not a real boundary" and must not be used for enforcement or navigation.

When the data source recovers, each city will be replaced with its real boundary using the same
pipeline (the generator lives outside this repo: `build_all.py`).

## Coverage by boundary type

| Boundary type | Count | Notes |
| --- | --- | --- |
| Road-list enclosure `road_list` | 24 | The notice names the enclosing roads, so they can be traced |
| Ring road / expressway `ring_road` | 17 | Defined by ring roads or expressways (e.g. Beijing rings, Tianjin outer ring) |
| Entire administrative area `admin_area` | 8 | Ban covers the whole district (e.g. Shenzhen, Hangzhou, Xiamen Island) |
| No ban / lifted `none` | 6 | No enclosing zone or already repealed (Taiyuan, Hohhot, Lhasa, Lanzhou, Yinchuan, Weifang) |

> Dalian (`dalian.html`) is classified as **restricted**, not lifted: under the 2025-04-21 notice local
> plates may use most roads except 32 expressways, tunnels and viaducts, while **non-local plates are
> banned around the clock in Zhongshan, Xigang, Shahekou and Ganjingzi (including the Hi-Tech Zone)**.
> The November 2026 draft core-area restriction notice has not taken effect.

## Page features

- Tencent Map GL JS basemap (GCJ-02), public key, no login required
- Ban polygon, boundary road lines, road-name labels, reference landmarks — each layer can be toggled
- Click anywhere on the map to test whether the point falls inside the enclosed zone
- Fit view, clear markers, copy boundary coordinates
- Panel shows the full notice title, boundary road list, exceptions and source links

## Disclaimer

This is a technical reconstruction, not an official publication. Automated matching has not been
checked intersection by intersection; same-name roads in other cities, missing segments and changes
to the notice over time are all possible. Nothing here has legal effect — always follow on-site signs
and the latest notice from the local traffic police.

Basemap: Tencent Maps (GCJ-02). Real boundary geometry: OpenStreetMap contributors (ODbL).

## Repository layout

```
index.html          Index grouped by provincial-level region
cities/             55 city pages, pinyin file names
  beijing.html
  changsha.html
  …
README.md
```
