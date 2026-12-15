import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples"
sys.path.insert(0, str(ROOT / "plugins/kepler-gl-maps/skills/interactive-maps/scripts"))
from render import render, prepare

CASES = {
    "visits": ("stops.csv", "point", 6),
    "density": ("pickups.csv", "heatmap", 737),
    "hexagons": ("pickups.csv", "hexagon", 737),
    "districts": ("districts.geojson", "geojson", 6),
    "routes": ("routes.csv", "arc", 6),
}


class Maps(unittest.TestCase):
    def test_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, (source, kind, rows) in CASES.items():
                with self.subTest(name=name):
                    out = Path(tmp) / (name + ".html")
                    recipe = json.loads((EX / (name + ".json")).read_text())
                    result = render(recipe, EX / source, out)
                    self.assertEqual(result["rows"], rows)
                    html = out.read_text()
                    self.assertEqual(html.count("datasets.push("), 1)
                    config = json.JSONDecoder().raw_decode(html.rsplit("var config = ", 1)[1])[0]
                    self.assertIn("config.config.mapState.zoom =", html)
                    self.assertIn("latitude", config["config"]["mapState"])
                    layer, = config["config"]["visState"]["layers"]
                    self.assertEqual(layer["type"], kind)
                    self.assertEqual(layer["config"]["dataId"], "places")
                    if "colorBy" in recipe:
                        self.assertEqual(layer["visualChannels"]["colorField"]["name"], recipe["colorBy"])
                    with self.assertRaises(FileExistsError):
                        render(recipe, EX / source, out)

    def test_invalid_bindings(self):
        valid = json.loads((EX / "visits.json").read_text())
        for change in [{"version": 2}, {"layer": "arc"}, {"columns": {"lat":"lng","lng":"lat"}},
                       {"columns":{"lat":"lat","lng":"lat"}}, {"colorBy":"name"}, {"path":"other.csv"}]:
            with self.assertRaises(ValueError):
                prepare({**valid, **change}, EX / "stops.csv")

    def test_untrusted_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, out = Path(tmp) / "data.csv", Path(tmp) / "map.html"
            source.write_text("lat,lng,visits,label\n30,-100,7,</ScRiPt><b>\n")
            render(json.loads((EX / "visits.json").read_text()), source, out)
            self.assertNotIn("</ScRiPt>", out.read_text())

    def test_catalogs(self):
        def read(name):
            return json.loads((ROOT / name).read_text())
        for host in [".agents/plugins", ".claude-plugin"]:
            catalog = read(host + "/marketplace.json")
            self.assertEqual([p["name"] for p in catalog["plugins"]], ["kepler-gl-maps","kepler-gl-live"])
            for p in catalog["plugins"]:
                folder = ROOT / "plugins" / p["name"]
                self.assertEqual(len(list(folder.glob("skills/*/SKILL.md"))), 1)
                self.assertEqual((folder / ".mcp.json").exists(), p["name"].endswith("live"))
                for client in ["codex", "claude"]:
                    self.assertEqual(read(folder / f".{client}-plugin/plugin.json")["name"], p["name"])
        for prefix in [".", ""]:
            args = read(f"plugins/kepler-gl-live/{prefix}mcp.json")["mcpServers"]["kepler-gl-live"]["args"]
            self.assertEqual(args[args.index("--host")+1], "127.0.0.1")
            self.assertEqual(args[args.index("--port")+1], "0")
