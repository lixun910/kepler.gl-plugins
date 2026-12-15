"""Build distributable ZIPs and checked example HTML files from a clean checkout."""
import json
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from catalog import ROOT, VERSION, PLUGINS

sys.path.insert(0, str(ROOT / "plugins/kepler-gl-maps/skills/interactive-maps/scripts"))
from render import render

out = ROOT / "dist" / VERSION
out.mkdir(parents=True, exist_ok=True)
for slug in PLUGINS:
    folder = ROOT / "plugins" / ("kepler-gl-" + slug)
    with ZipFile(out / (folder.name + ".zip"), "w", compression=ZIP_DEFLATED) as archive:
        for file in sorted(folder.rglob("*")):
            if file.is_file() and (file.suffix in {".json", ".md", ".png", ".svg", ".py", ".cjs", ".html"} or file.name == "LICENSE"):
                archive.write(file, file.relative_to(folder))
        assert ".claude-plugin/plugin.json" in archive.namelist()
        assert ".codex-plugin/plugin.json" in archive.namelist()
        assert (".mcp.json" in archive.namelist()) == (slug == "live")
        assert ("bridge.cjs" if slug == "live" else "skills/interactive-maps/scripts/map.html") in archive.namelist()

examples = ROOT / "examples"
with ZipFile(out / "example-maps.zip", "w", compression=ZIP_DEFLATED) as archive:
    for name, source in json.loads((examples / "index.json").read_text()).items():
        recipe = json.loads((examples / (name + ".json")).read_text())
        dest = out / (name + ".html")
        if dest.is_file():
            dest.unlink()
        print(render(recipe, examples / source, dest))
        archive.write(dest, dest.name)
