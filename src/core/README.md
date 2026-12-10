# core

The main build and publishing pipeline. These scripts turn the raw city data into the final HTML pages, generate the index, and push changes to GitHub and the library.

- `render.py` — HTML page template and renderer. Fills city data, boundary geometry, and status text into the page template and writes a city page.
- `build_all.py` — Batch builder for all 55 city pages. Loads raw data, draws a schematic boundary when no real one exists, and renders each page. Also exposes `render_city()` used to rebuild a single city.
- `apply_real.py` — Central table (`PLAN`) mapping each city to its real boundary result file and page wording. Rebuilds cities that have a verified real boundary and updates the quality report.
- `make_index.py` — Generates the local `index.html`, grouping cities by province-level division and labelling each as real boundary / schematic / note page from the quality report.
- `make_index_library.py` — Rewrites `index.html` links to absolute library node URLs for the library-hosted copy of the index.
- `push_api.py` — Commits files to the GitHub repository through the Git Data API (avoids push conflicts). Controlled by `GH_FILES`, `GH_DELETE`, and `GH_MESSAGE` environment variables.
- `update_library.py` — Overwrites an existing city page node in the library with the latest local HTML (`python update_library.py <slug>`).
- `boot.py` (at `src/` root) — Shared path bootstrap imported by every script; locates the project root, data, output, site, and cache directories regardless of where `src/` is placed.
