# Development

Use Python 3.12 in a virtual environment. Keep the HTML exporter pinned because the renderer adjusts the package's template to fit the viewport and escape script delimiters. The recipe supports one layer per file. More complex maps use the upstream configuration examples or the live app. Longitudes spanning the antimeridian may require manual viewport adjustment.

```sh
python -m pip install keplergl==0.4.0
python scripts/catalog.py
python -m unittest discover -s tests -v
python scripts/build.py
```

Edit the release definition in scripts/catalog.py, then regenerate the two marketplaces and both sets of manifests. The ZIPs in dist are rooted at each plugin's manifest directory. Keep Maps free of MCP configuration. Live uses an ephemeral loopback port to allow concurrent sessions. The npm invocation disables install scripts and skips peer resolution because of conflicting loaders.gl ranges. Versions of the CLI and Babel runtime are pinned. Transitive dependencies still resolve through npm.

Refresh upstream MIT references with `python scripts/sync.py /path/to/kepler.gl` after reviewing and updating REV in that script. The first release uses [this commit](https://github.com/keplergl/kepler.gl/tree/a136cf4d040d72c52ac334a9383ae67e07ca0588). The live fallback guide matches the 3.3.0-alpha.38 npm package. The connected page's commands and guide take precedence.

## Browser checks

These opt-in tests use the network and an isolated Chrome profile. Use Node 24, npm 11 and a recent Chrome with WebGL. Set CHROME to the absolute Chrome executable. Run after the build.

```sh
npm install --no-save --package-lock=false --ignore-scripts puppeteer-core@24.42.0 @modelcontextprotocol/sdk@1.32.2
node tests/gallery.cjs dist/0.1.0
node tests/live.cjs
```

The gallery checks layer type, row count, canvas and script errors. Review its screenshots for framing and legibility. The live test grants kepler.gl loopback access in its temporary profile, opens the launcher, reads the runtime skill, imports the synthetic stops file and checks the exported project's color binding and rows. No external user files are used.

## Release checks

Validate both plugin directories with `claude plugin validate --profile directory`. Install both clients from an isolated profile and check each plugin independently. Use the following prompts to review routing. Record actual skill invocations and artifact state for each model before reporting trigger rates.

| Prompt | Expected behavior |
| --- | --- |
| Save an HTML map of stops.csv by visits. | Maps, six points, numeric color field |
| Open pickups.csv and compare a heatmap and hexagons in the browser. | Live, two layers, one dataset |
| 把这些航线画在网页上，接着换成浅色底图。 | Live, reuse the tab for the edit |
| Draw a mind map of my project. | Neither |
| Give me driving directions to the station. | Neither |

Publish the release archives after checking CI. For a transfer, update the GitHub install paths and release links after ownership changes, keeping the marketplace name stable. Directory submissions are separate from GitHub releases. Review the [OpenAI submission requirements](https://developers.openai.com/plugins/deploy/submission), [local MCP eligibility](https://developers.openai.com/plugins/deploy/desktop-only) and [Claude directory portal](https://claude.ai/directory/manage) under the intended publisher identity.
