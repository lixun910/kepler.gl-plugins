# kepler.gl plugins for Codex and Claude Code

Ask for a map in your own words. Start with a CSV and a question like **“Where do most pickups happen? Show me the busiest areas on an interactive map.”**

[![A heatmap of 737 simulated pickups around San Francisco](examples/previews/density.png)](examples/density.json)

## Upgrading from 0.1.0

Refresh the marketplace in your client, update both plugins to 0.1.1 and start a new session. Check for `map_open-browser`, `map_load-data` and `map_open-project` in Live. If your client freezes tool discovery, reconnect after the update.

## Choose your workflow

| Plugin | Try asking | Setup |
| --- | --- | --- |
| [Interactive Maps](plugins/kepler-gl-maps) | “Color the stores by sales and give me an HTML map.” | Python 3.9+ standard library for CSV and GeoJSON recipes. Skills only. |
| [Live Maps](plugins/kepler-gl-live) | “Open a map of my deliveries. Now compare Monday and Friday side by side.” | Local desktop agent, Node 24 with npm 11, Chrome and network access. |

Install either or both. No kepler.gl account or hosted MCP service is required. This community marketplace uses the existing kepler.gl web app and open source packages.

## Install

**Codex** — run in your terminal.

```sh
codex plugin marketplace add lixun910/kepler.gl-plugins
codex plugin add kepler-gl-maps@kepler-gl-plugins
codex plugin add kepler-gl-live@kepler-gl-plugins
```

**Claude Code** — run in your terminal.

```sh
claude plugin marketplace add lixun910/kepler.gl-plugins
claude plugin install kepler-gl-maps@kepler-gl-plugins
claude plugin install kepler-gl-live@kepler-gl-plugins
```

Start a fresh session so the client loads the skills and tools. Try “Map [these six stops](examples/stops.csv) by visits.” Attach the file or give the agent its local path. For Live, the plugin opens the default browser on the machine running the client. Allow local network access for kepler.gl when prompted. If the page does not connect, check the browser's site permissions and retry while the session is running. A loopback link expires when the MCP process exits. With a headless client, use Interactive Maps or a local desktop session.

## Five examples

All data below is synthetic. Click a preview for the full screenshot. Each recipe is an editable JSON file for the bundled renderer.

| | |
| --- | --- |
| [![Stores](examples/previews/visits.png)](examples/previews/visits.png) | [![Routes](examples/previews/routes.png)](examples/previews/routes.png) |
| [Color stops by visits](examples/visits.json) · [CSV](examples/stops.csv) | [Draw six routes](examples/routes.json) · [CSV](examples/routes.csv) |
| [![Hexagons](examples/previews/hexagons.png)](examples/previews/hexagons.png) | [![Districts](examples/previews/districts.png)](examples/previews/districts.png) |
| [Bin pickups into hexagons](examples/hexagons.json) · [CSV](examples/pickups.csv) | [Compare district rates](examples/districts.json) · [GeoJSON](examples/districts.geojson) |

[Heatmap recipe](examples/density.json) · [Pickup data](examples/pickups.csv) · [Download the five HTML maps](https://github.com/lixun910/kepler.gl-plugins/releases/latest/download/example-maps.zip)

To reproduce a map from this checkout, run the following with Python 3.9 or newer. The five bundled presets and recipes use only the standard library.

```sh
python3 plugins/kepler-gl-maps/skills/interactive-maps/scripts/render.py heatmap examples/pickups.csv pickups.html
```

## What runs where

- **Interactive Maps** renders a file locally. The file includes the full dataset. Its scripts, styles and basemap require a network connection. A native WebMCP client can also use the page directly.
- **Live Maps** launches the upstream [kepler.gl MCP bridge](https://www.npmjs.com/package/@kepler.gl/mcp) over stdio on a random loopback port. The browser connects back and advertises the same map commands as WebMCP. The skill reads the page's current guide, imports the selected file and checks the resulting layer. Keep the map tab open. Save your project before ending the session.
- Only use data appropriate for your agent and a web application. The local bridge avoids a separate file hosting service. Your AI provider, browser, CDN and map provider still have their own network and privacy behavior. Keep tokenized URLs private.

## Contributing

See [development and verification](DEVELOPMENT.md). The upstream [kepler.gl](https://github.com/keplergl/kepler.gl) skills and artwork are included under the [MIT license](LICENSE). Basemaps in previews use CARTO and [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
