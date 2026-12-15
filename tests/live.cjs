// Opt-in integration check. Uses only synthetic fixtures and an isolated browser.
const assert = require("node:assert/strict");
const path = require("node:path");
const { Client } = require("@modelcontextprotocol/sdk/client/index.js");
const {
  StdioClientTransport,
} = require("@modelcontextprotocol/sdk/client/stdio.js");
const puppeteer = require("puppeteer-core");
const config = require("../plugins/kepler-gl-live/mcp.json").mcpServers[
  "kepler-gl-live"
];
const client = new Client({ name: "kepler-smoke", version: "1.0.0" });
async function call(name, args = {}) {
  const r = await client.callTool({ name, arguments: args });
  const text = r.content.map((x) => x.text).join("\n");
  assert(!r.isError, text.slice(0, 300));
  return text;
}
async function main() {
  let browser;
  try {
    await client.connect(
      new StdioClientTransport({
        ...config,
        cwd: path.resolve(__dirname, "../plugins/kepler-gl-live"),
        stderr: "inherit",
      }),
      { timeout: 180000 }
    );
    const status = async () => JSON.parse(await call("map_get-status"));
    async function checkDiscovery() {
      const { tools } = await client.listTools();
      for (const name of [
        "map_load-data",
        "map_open-project",
        "map_open-browser",
      ]) {
        const tool = tools.find((t) => t.name === name);
        assert(tool);
        assert.equal(tool.inputSchema.oneOf, undefined);
      }
    }
    await checkDiscovery();
    for (const name of ["map_load-data", "map_open-project"]) {
      for (const args of [
        {},
        { url: "https://example.org", filePath: "/ignored" },
      ]) {
        await assert.rejects(call(name, args), /exactly one/);
      }
    }
    const initial = await status();
    assert.equal(initial.state, "disconnected");
    const launch = initial.launcherUrl;
    assert.match(launch, /^http:\/\/127\.0\.0\.1:\d+\/$/);
    browser = await puppeteer.launch({
      executablePath: process.env.CHROME,
      headless: true,
    });
    const page = await browser.newPage();
    // Equivalent to the user's local network prompt, in this temporary profile only.
    const cdp = await page.createCDPSession();
    for (const name of [
      "local-network-access",
      "loopback-network",
      "local-network",
    ])
      await cdp.send("Browser.setPermission", {
        permission: { name },
        setting: "granted",
        origin: "https://kepler.gl",
      });
    await page.goto(launch, { waitUntil: "domcontentloaded", timeout: 90000 });
    assert.equal(new URL(page.url()).origin, "https://kepler.gl");
    let ready = await status();
    for (let i = 0; !ready.toolsNegotiated && i < 45; i++) {
      await new Promise((resolve) => setTimeout(resolve, 1000));
      ready = await status();
    }
    await checkDiscovery();
    const reused = JSON.parse(await call("map_open-browser"));
    assert(reused.toolsNegotiated);
    assert.equal(reused.launcherUrl, launch);
    assert(ready.capabilities.localFileImport);
    assert(ready.capabilities.tools.includes("kepler_get-map-skill"));
    assert.match(await call("kepler_get-map-skill"), /map\.add-layer/);
    const filePath = path.resolve(__dirname, "../examples/stops.csv");
    await call("map_load-data", { filePath, datasetName: "stops" });
    const context = async () =>
      JSON.parse(await call("map_get-dataset-context")).datasets;
    const before = await context();
    assert.equal(before.length, 1);
    assert.equal(before[0].layers.length, 0);
    const added = JSON.parse(
      await call("map_add-layer", {
        datasetName: "stops",
        layerType: "point",
        colorBy: "visits",
      })
    );
    const [dataset] = await context();
    assert.equal(dataset.datasetName, "stops");
    assert.equal(dataset.layers.length, 1);
    assert.equal(dataset.layers[0].id, added.layerId);
    assert.equal(dataset.layers[0].type, "point");
    const saved = JSON.parse(
      await call("map_save-project", {
        dataMode: "embedded",
        includeCredentials: false,
      })
    );
    const resource = await client.readResource({ uri: saved.artifact.uri });
    const project = JSON.parse(resource.contents[0].text);
    const layer = project.config.config.visState.layers[0];
    assert.equal(layer.visualChannels.colorField.name, "visits");
    assert.equal(project.datasets[0].data.allData.length, 6);
    console.log("Live import and layer readback passed", ready.app);
  } finally {
    await browser?.close();
    await client.close();
  }
}
main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error.message);
    process.exit(1);
  });
