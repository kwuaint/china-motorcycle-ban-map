# geo

Geometry and OpenStreetMap helpers used to reconstruct real motorcycle-ban boundaries. Boundaries are derived from road networks or administrative areas, converted from WGS-84 to GCJ-02, and validated before being accepted.

- `realgeo.py` — Core OSM toolkit: Overpass queries with retries, road-name matching, way stitching by node id, chain utilities, coordinate conversion, distance, and simplification. Caches network data under `network_cache/real/`.
- `floodgeo.py` — Grid-based flood fill: draws roads as walls, floods from a seed point, traces and snaps the resulting contour back onto real road segments, and closes small gaps. Used to enclose an area from surrounding roads.
- `admingeo.py` — Administrative-area toolkit: fetches boundary relations from Overpass, assembles multipolygon rings, and supports point-in-ring tests. Used for bans defined by administrative districts.
- `areageo.py` — Builds an area from a set of administrative polygons (and optional road walls) with the same raster flood-fill approach; handles district unions.
- `ringgeo.py` — Ring utilities: greedy/graph-based ring assembly from road chains, area calculation, and local path walking between two points.
- `geometry.py` — Shared geometry primitives: WGS-84 → GCJ-02 conversion, point distance, Ramer–Douglas–Peucker simplification, and basic ring building.
- `gz_chain2.py` — Anchor-based segment intersection for Guangzhou: picks the correct junction among many candidates, slices chain segments between anchors, and locks each road to its intended crossing.
- `cc_ring.py` — Builds Changchun's boundary from six named roads using a fixed sequence of corner anchors.
- `roadline.py` — Extracts a single centerline from the dual carriageways of one road (PCA-based orientation and binning), avoiding the wrong turns caused by mixing both directions.
- `batch_real.py` — Batch evaluator: fetches road data for candidate cities, checks whether the stitched ring reasonably encloses the city center, and writes accepted results to `real_results.json`.
- `fetch_polys.py` — Fetches administrative polygons for a city from Overpass by name.
- `cities_geo.py` — Lookup table of city centers and bounding boxes used by the fetchers.
