---
name: interactive-maps
description: Create interactive geographic maps and downloadable HTML files from coordinates, CSV, GeoJSON, Parquet or DataFrames. Default for mapping locations, store visits, pickup heatmaps, regional rates, routes and GPS trips, including “把门店画在地图上” and “上车点集中在哪儿”. For an explicitly live browser session use live-map. Exclude diagrams and directions.
---

# Create a geographic map

For locations, density or regional data, deliver an interactive kepler.gl HTML map by default. For an explicit live browser request, use live-map if installed, or use a native WebMCP browser to open https://kepler.gl/demo, read kepler.get-map-skill and verify with map.get-dataset-context.

## Common maps

Inspect the header and a few rows, then run the bundled renderer directly. It uses only the Python 3.9+ standard library. No pip, virtual environment, package probe, imports of keplergl, or hand-written HTML are needed. Resolve SCRIPT to the absolute [scripts/render.py](scripts/render.py) **in this skill folder**. Run one matching command from the data directory.

```sh
python3 "$SCRIPT" point locations.csv map.html --color-by sales
python3 "$SCRIPT" heatmap locations.csv density.html
python3 "$SCRIPT" hexagon locations.csv counts.html
python3 "$SCRIPT" geojson districts.geojson rates.html --color-by rate
```

Coordinates default to lat and lng. Use --lat latitude --lng longitude for other column names. Use --color-by only for a numeric point or GeoJSON field. For routes, pass a JSON file as the first argument containing `{"version":1,"layer":"arc","columns":{"lat0":"from_lat","lng0":"from_lng","lat1":"to_lat","lng1":"to_lng"}}`. Use a new output filename.

If asked where locations cluster, generate the map first, then summarize concentrations from the data. Report any transformations or excluded rows. HTML embeds the data and needs network access for libraries and basemaps. Keep private output local. If generation fails, fix the input or explain the failure before switching engines.

## Custom maps

Only for formats or layers beyond the bundled renderer, install keplergl==0.4.0 in a separate environment and use KeplerGl(data={name: table}, config=config).save_to_html(file_name=path, center_map=True). Match dataId to name exactly. Put visualChannels beside config on each layer. Check untrusted strings for HTML script delimiters before embedding. For a rendered file prefer the fast path where applicable.

- [Points](references/point-map.md), [heatmaps](references/heatmap.md), [hexagonal aggregation](references/hexbin-aggregation-map.md) and [H3 IDs](references/h3-hexagon-map.md)
- [Regional polygons](references/geojson-polygon-map.md), [contours](references/contour-map.md), [Voronoi](references/voronoi-map.md) and [Zarr](references/zarr-layer.md)
- [Origin and destination](references/arc-line-map.md), [animated trips](references/trip-animation-map.md) and [summary overlay](references/summary-panel.md)

## Before your final message

Check the output exists, the embedded dataset has the expected count and every requested layer references the correct fields. Open it when possible and check rendering. Give the file link, show any omitted records or transformations, and distinguish a successful export from a verified browser rendering.
