---
name: interactive-maps
description: Create interactive geographic maps and downloadable HTML files from coordinates, CSV, GeoJSON, Parquet or DataFrames. Plot stores by sales, show pickup density, map regional rates, draw routes, animate GPS tracks or visualize H3 cells. Use for “map these locations” or “把这个表格做成交互式地图”. Prefer live-map for edits in an open tab. Exclude mind maps and route planning.
---

# Make an interactive map

Honor the requested output. For live editing, use the live-map skill if installed. With native WebMCP and no bridge, open https://kepler.gl/demo in the visible browser, discover the page tools, read kepler.get-map-skill and follow its schemas. Verify with map.get-dataset-context. If a live map is explicitly required and unavailable, explain the limitation before substituting a file.

For an HTML deliverable, use Python with keplergl 0.4.0. No local service is required. HTML embeds the selected data and loads libraries and basemaps over the network. Keep private output local. Inspect coordinate order, CRS, missing values, time units and column types. Project to WGS84 if needed. Name the intended layer type and expected feature count.

## Fast path

For one layer, write a small recipe and run the included [renderer](scripts/render.py) relative to this skill directory. Use an existing suitable environment or install keplergl==0.4.0 in a temporary virtual environment.

```json
{"version":1,"layer":"point","columns":{"lat":"latitude","lng":"longitude"},"colorBy":"sales"}
```

```sh
python scripts/render.py recipe.json locations.csv map.html
```

Use point, heatmap or hexagon with lat/lng. Arc takes lat0/lng0/lat1/lng1. For a GeoJSON FeatureCollection use geojson with empty columns. Optional numeric colorBy applies to point and geojson. Keep only the fields needed for the map in the input. Pass the authorized file separately from the recipe.

## Custom maps

For other formats and richer maps use KeplerGl(data={name: table}, config=config).save_to_html(file_name=path, center_map=True). Match dataId to name exactly. Put visualChannels beside config on each layer. Check untrusted strings for HTML script delimiters before embedding. For a rendered file prefer the fast path where applicable.

- [Points](references/point-map.md), [heatmaps](references/heatmap.md), [hexagonal aggregation](references/hexbin-aggregation-map.md) and [H3 IDs](references/h3-hexagon-map.md)
- [Regional polygons](references/geojson-polygon-map.md), [contours](references/contour-map.md), [Voronoi](references/voronoi-map.md) and [Zarr](references/zarr-layer.md)
- [Origin and destination](references/arc-line-map.md), [animated trips](references/trip-animation-map.md) and [summary overlay](references/summary-panel.md)

## Before your final message

Check the output exists, the embedded dataset has the expected count and every requested layer references the correct fields. Open it when possible and check rendering. Give the file link, show any omitted records or transformations, and distinguish a successful export from a verified browser rendering.
