# data

Raw source data for the 55 cities: the ban rules transcribed from each city's official notice (city name, plate scope, covered roads/areas, effective dates, source URL, etc.).

- `g1.json` – `g5.json` — City records split into five groups for manageability. Each JSON file is an array of city objects consumed by `core/build_all.py` via `load_cities()`.
