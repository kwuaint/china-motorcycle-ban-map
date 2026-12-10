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
