"""Render a single-layer map from an explicit local dataset and a versioned recipe."""
import argparse
import json
import math
from pathlib import Path

import pandas as pd
from keplergl._html_export import export_map_html
from shapely.geometry import shape

ROLES = {"point": {"lat", "lng"}, "heatmap": {"lat", "lng"}, "hexagon": {"lat", "lng"},
         "arc": {"lat0", "lng0", "lat1", "lng1"}, "geojson": set()}
STYLES = {"arc": {"thickness": 5, "targetColor": [255, 139, 92]},
          "heatmap": {"radius": 28, "intensity": 0.18}, "point": {"radius": 36, "filled": True},
          "hexagon": {"worldUnitSize": 0.8, "coverage": 0.88},
          "geojson": {"filled": True, "stroked": True, "strokeColor": [239, 248, 255]}}


def prepare(recipe, source):
    if set(recipe) - {"version", "layer", "columns", "colorBy"} or recipe.get("version") != 1:
        raise ValueError("Expected a v1 recipe with layer, columns and optional colorBy")
    kind, columns = recipe.get("layer"), recipe.get("columns")
    if kind not in ROLES or not isinstance(columns, dict) or set(columns) != ROLES[kind]:
        raise ValueError(f"Required column roles for each layer: {ROLES}")
    if not all(isinstance(s, str) and s.strip() for s in columns.values()):
        raise ValueError("Column names must be nonempty strings")
    if len(set(columns.values())) != len(columns):
        raise ValueError("Coordinates must use distinct fields")
    if kind == "geojson":
        data = json.loads(source.read_text(encoding="utf-8-sig"))
        if data.get("type") != "FeatureCollection" or not data.get("features"):
            raise ValueError("Expected a nonempty GeoJSON FeatureCollection")
        features = data["features"]
        if any(f.get("type") != "Feature" or not f.get("geometry") for f in features):
            raise ValueError("Expected a geometry on every feature")
        frame = pd.DataFrame([f.get("properties") or {} for f in features], index=range(len(features)))
        columns = {"geojson": "_geojson"}
    else:
        data = frame = pd.read_csv(source, compression=None)
        if not len(frame):
            raise ValueError("Empty CSV")
        for role, field in columns.items():
            limit = 90 if role.startswith("lat") else 180
            if field not in frame or not pd.to_numeric(frame[field], errors="coerce").between(-limit, limit).all():
                raise ValueError(f"Missing or invalid {role} field: {field}")
    visual = {}
    style = {"opacity": 0.83, **STYLES[kind]}
    if "colorBy" in recipe:
        field = recipe["colorBy"]
        if kind not in ("point", "geojson") or field not in frame or frame[field].dtype.kind not in "iuf":
            raise ValueError("colorBy requires a numeric point or GeoJSON field")
        if not frame[field].map(math.isfinite).all():
            raise ValueError("Missing or nonfinite color value")
        dtype = "real" if frame[field].dtype.kind == "f" else "integer"
        visual = {"colorField": {"name": field, "type": dtype}, "colorScale": "quantile"}
        style["colorRange"] = {"name": "Lagoon", "type": "sequential", "category": "Custom",
                               "colors": ["#263C85", "#126BA5", "#00A5AB", "#55D8A1", "#FFDE74"]}
    layer = {"id": "primary", "type": kind, "visualChannels": visual,
             "config": {"dataId": "places", "label": source.stem, "columns": columns,
                        "color": [22, 200, 194], "isVisible": True, "visConfig": style}}
    return data, layer, len(frame)


def camera(data, layer):
    """Compute Web Mercator bounds, leaving space for the editor and arc curvature."""
    if isinstance(data, dict):
        boxes = [shape(f["geometry"]).bounds for f in data["features"]]
        west, south, east, north = zip(*boxes)
        left, bottom, right, top = min(west), min(south), max(east), max(north)
        if not (-180 <= left <= right <= 180 and -90 <= bottom <= top <= 90):
            raise ValueError("Expected WGS84 GeoJSON coordinates")
    else:
        fields = layer["config"]["columns"]
        lats = [data[v] for k, v in fields.items() if k.startswith("lat")]
        lngs = [data[v] for k, v in fields.items() if k.startswith("lng")]
        left, right = min(c.min() for c in lngs), max(c.max() for c in lngs)
        bottom, top = min(c.min() for c in lats), max(c.max() for c in lats)

    def mercator(y):
        return math.asinh(math.tan(math.radians(max(-85, min(y, 85)))))

    low, high = mercator(bottom), mercator(top)
    return {"latitude": math.degrees(math.atan(math.sinh((low + high) / 2))),
            "longitude": float(left) / 2 + float(right) / 2,
            "zoom": 1}, max((float(right) - float(left)) / 360, 1e-8), max((high - low) / math.tau, 1e-8)


def render(recipe, source, output):
    if output.suffix.lower() != ".html":
        raise ValueError("Choose an HTML output file")
    data, layer, rows = prepare(recipe, source)
    view, dx, dy = camera(data, layer)
    config = {"version": "v1", "config": {"visState": {"layers": [layer]}, "mapState": view}}
    # The upstream template embeds JSON in a script element. Escape HTML
    # delimiters in the serialized payload while preserving parsed values.
    html = export_map_html(data={"places": data}, config=config, center_map=False)
    # The pinned UMD package injects its own styles. Its separate CSS URL is absent.
    html = html.replace('<link href="https://unpkg.com/kepler.gl@3.3.0-alpha.18/umd/keplergl.min.css" rel="stylesheet">', '')
    start = html.index("  datasets.push(")
    end = html.rindex("window.setTimeout(")
    payload = html[start:end]
    if "var config = " not in payload or "process" not in payload:
        raise ValueError("Unrecognized export template")
    width = max(dx, 1e-8) * 512
    height = max(dy, dx * 0.65 if layer["type"] == "arc" else 0) * 512
    fit = f"""
        config.config.mapState.zoom = Math.max(0, Math.min(14, Math.log2(0.72 * Math.min(
          Math.max(240, window.innerWidth - 340) / {width}, window.innerHeight / {height}
        ))));
        """
    html = html[:start] + payload.replace("<", r"\u003c") + fit + html[end:]
    with output.open("x", encoding="utf8") as stream:
        stream.write(html)
    return {"path": str(output), "rows": rows, "layers": [layer["type"]],
            "colorBy": recipe.get("colorBy"), "bytes": output.stat().st_size}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("recipe", "source", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(render(json.loads(args.recipe.read_text(encoding="utf8")), args.source, args.output)))
