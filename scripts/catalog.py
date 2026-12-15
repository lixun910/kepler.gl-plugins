"""Generate both clients' catalogs from a single release definition."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.1"
BRIDGE = "3.3.0-alpha.38"
RELAY = {
    "command": "npx",
    "args": ["-y", "--legacy-peer-deps", "--ignore-scripts",
             f"--package=@kepler.gl/mcp@{BRIDGE}", "--package=@babel/runtime@7.28.4",
             "--", "node", "./bridge.cjs", BRIDGE],
}
PLUGINS = {
    "maps": ("Interactive Maps", "Create interactive HTML maps from CSV, GeoJSON and location data. Plot points, draw routes, animate trips and map density without a live browser connection.",
             ["Map these stores by sales and save an interactive HTML file",
              "Turn this GPS track into an animated map", "Show pickup density as a heatmap"]),
    "live": ("Live Maps", "Open and edit a live map in your browser. Load local data, visualize flows, animate trips and compare maps side by side through a local bridge.",
             ["Show my customers on a live map", "Compare the two years side by side",
              "Animate these deliveries in the browser"]),
}

def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf8")

def generate():
    owner = {"name": "kepler.gl plugin contributors"}
    index = {"name": "kepler-gl-plugins"}
    codex, claude = [], []
    for slug, (title, description, prompts) in PLUGINS.items():
        name = "kepler-gl-" + slug
        path = ROOT / "plugins" / name
        common = dict(name=name, version=VERSION, description=description, author=owner,
                      license="MIT", keywords=["maps", "geospatial", "heatmap", "GIS", "GeoJSON", slug])
        ui = dict(displayName="kepler.gl " + title, shortDescription=description.split(". ")[0],
                  longDescription=description, developerName=owner["name"], category="Data Visualization",
                  capabilities=["Read", "Write"], defaultPrompt=prompts, brandColor="#1FBAD6",
                  composerIcon="./assets/icon-small.svg", logo="./assets/icon-large.svg")
        manifest = dict(common, skills="./skills/", interface=ui)
        if slug == "live":
            manifest["mcpServers"] = "./mcp.json"
            write(path / "mcp.json", {"mcpServers": {name: dict(RELAY, cwd=".", startup_timeout_sec=180, tool_timeout_sec=300)}})
            claude_args = ["${CLAUDE_PLUGIN_ROOT}/bridge.cjs" if arg == "./bridge.cjs" else arg for arg in RELAY["args"]]
            write(path / ".mcp.json", {"mcpServers": {name: dict(RELAY, args=claude_args)}})
        write(path / ".codex-plugin/plugin.json", manifest)
        write(path / ".claude-plugin/plugin.json", common)
        source = "./plugins/" + name
        entry = dict(name=name, description=description)
        claude.append(dict(entry, source=source))
        codex.append(dict(entry, source=dict(source="local", path=source), category=ui["category"],
                          policy=dict(installation="AVAILABLE", authentication="ON_INSTALL")))
    write(ROOT / ".agents/plugins/marketplace.json", dict(index, interface=dict(displayName="kepler.gl Maps"), plugins=codex))
    write(ROOT / ".claude-plugin/marketplace.json", dict(index, owner=owner, metadata=dict(description="Interactive HTML and live browser maps for geographic data."), plugins=claude))

if __name__ == "__main__":
    generate()
