# utils

Diagnostic, plotting, and maintenance helpers used during development and quality checks.

- `fix_noban.py` — Post-processing for cities with no ban: ensures no boundary polygon is drawn and the boundary toggle is hidden.
- `plot_area.py` — Plots a generated area polygon for visual inspection.
- `plot_chain.py` — Plots road chains to inspect stitching and endpoints.
- `plot_gz.py` — Plots Guangzhou's chain segments for the step-by-step check.
- `plot_zoom.py` — Plots a zoomed-in view of a boundary for close inspection.
- `preview_real.py` — Renders a quick preview image of a city's real boundary.
- `rebuild_real.py` — Rebuilds city pages from the accepted results in `real_results.json`.
- `rebuild_report.py` — Regenerates the quality report from existing page/result data.
