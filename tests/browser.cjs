const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    const p = await browser.newPage({
      viewport: { width: 1440, height: 1000 },
    });
    p.setDefaultTimeout(3500);
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    p.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text());
    });
    p.on("requestfailed", (r) => errors.push(r.url()));
    p.on("response", (r) => {
      if (r.status() >= 400) errors.push(r.url());
    });
    const click = (name) =>
      p.getByRole("button", { name, exact: true }).click();
    const shot = (name) =>
      p.screenshot({ path: "screenshots/" + name + ".png", fullPage: true });
    await p.goto("http://127.0.0.1:5173/", { waitUntil: "networkidle" });
    await p.locator("h1").waitFor();
    await shot("overview");
    await click("View all traces");
    await p.getByLabel("Outcome").selectOption("Failed");
    await p.getByLabel("Category").selectOption("duplicate_effect");
    await p.getByLabel("Source").selectOption("fixture");
    await p.getByLabel("Search").fill("AV-012");
    assert.equal(await p.locator("tbody tr").count(), 1);
    await p.locator("tbody button").click();
    await click("Replay trace");
    await click("Next step →");
    await click("Next step →");
    await shot("trace");
    await click("Experiments");
    await click("Failure Intelligence");
    await click("Regression Cases");
    await p.locator("tbody button").first().click();
    const download = p.waitForEvent("download");
    await click("Export case");
    const obj = JSON.parse(fs.readFileSync(await (await download).path()));
    assert.equal(obj.regression.expected_pass, false);
    await click("Methodology");
    await click("Overview");
    await p.setViewportSize({ width: 390, height: 844 });
    await shot("mobile");
    assert(
      await p.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await click("Trace Explorer");
    await p.getByLabel("Source").selectOption("live");
    await click("Clear filters");
    assert.equal(await p.locator("tbody tr").count(), 18);
    assert.deepEqual(errors, []);
    console.log("Chrome checks passed, no console or network errors");
  } finally {
    await browser.close();
  }
})();
