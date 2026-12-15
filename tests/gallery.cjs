const puppeteer = require("puppeteer-core");
const { resolve } = require("node:path");
const { pathToFileURL } = require("node:url");
const assert = require("node:assert/strict");
(async () => {
  const browser = await puppeteer.launch({
    executablePath: process.env.CHROME,
    headless: true,
  });
  const dir = process.argv[2] || "dist";
  try {
    for (const [name, type, rows] of [
      ["density", "Heatmap", 737],
      ["hexagons", "Hexagon", 737],
      ["routes", "Arc", 6],
      ["districts", "Geojson", 6],
      ["visits", "Point", 6],
    ]) {
      const page = await browser.newPage();
      await page.setViewport({ width: 1440, height: 900 });
      const errors = [];
      page.on("pageerror", (e) => errors.push(e.message));
      await page.goto(pathToFileURL(resolve(dir, name + ".html")).href, {
        waitUntil: "domcontentloaded",
      });
      await page.waitForFunction(
        (layer, count) =>
          document.querySelector("canvas") &&
          document.body.innerText.includes(layer) &&
          document.body.innerText.includes(count + " rows"),
        { timeout: 90000 },
        type,
        rows
      );
      await new Promise((resolve) => setTimeout(resolve, 4000));
      assert.deepEqual(errors, []);
      await page.screenshot({ path: resolve(dir, name + ".png") });
      console.log(name, type, rows);
      await page.close();
    }
  } finally {
    await browser.close();
  }
})();
