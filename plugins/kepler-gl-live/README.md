# kepler.gl Live Maps

Ask “Open a live map of stops.csv, color by visits, then switch to a heatmap.” The assistant starts a map in the browser and can continue editing it. Use the same machine for the agent and browser. Install Node 24 with npm 11 and make npx available to the client. The first run downloads the pinned official @kepler.gl/mcp package and its dependencies.

The bridge listens on a random loopback port. Allow the browser's local network prompt for kepler.gl if you want to connect. If automatic opening fails, ask for the local launcher URL returned by map.get-status. Keep the tab open and save any work you want to retain. The session URL after redirect contains a token and should stay private.

Selected files are transferred to the running web app. The browser loads remote code and map resources. Review the data before authorizing import. This plugin provides no hosted storage or private offline environment.

Install in Claude Code with `/plugin install kepler-gl-live --marketplace lixun910/kepler.gl-plugins`.
