const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const base = process.env.AGENTVITALS_URL || "http://127.0.0.1:5173";
const shots = process.env.AGENTVITALS_SCREENSHOTS || "screenshots/phase3b";

async function verify() {
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    await fs.mkdir(shots, { recursive: true });
    const page = await browser.newPage({
      viewport: { width: 1440, height: 1000 },
      deviceScaleFactor: Number(process.env.AGENTVITALS_SCREENSHOT_SCALE || 1),
    });
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text());
    });
    page.on("requestfailed", (r) => errors.push(r.url()));
    page.on("response", (r) => {
      if (r.status() >= 400) errors.push(r.url());
    });
    const button = (name) => page.getByRole("button", { name, exact: true });
    const click = (name) => button(name).click();
    const shot = async (name) => {
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.screenshot({
        path: shots + "/" + name + ".png",
        fullPage: true,
      });
    };
    const visible = (text) =>
      page.getByText(text, { exact: true }).first().waitFor();
    await page.goto(base);
    await page.getByRole("heading", { name: "Overview" }).waitFor();
    for (const k of ["200", "60", "99", "56/56", "100%", "66.7%"])
      await visible(k);
    await shot("overview");
    await page.keyboard.press("Tab");
    assert.equal(
      await page.evaluate(() => document.activeElement.textContent),
      "Skip to content",
    );
    await button("Trace Explorer").focus();
    await page.keyboard.press("Enter");
    await page.waitForFunction(
      () => document.activeElement.id === "workspace-title",
    );
    await page.getByLabel("Experiment", { exact: true }).selectOption("S1");
    await page.getByLabel("Source").selectOption("live");
    await page
      .getByLabel("Configuration", { exact: true })
      .selectOption("policy.v1");
    await page
      .getByLabel("Category", { exact: true })
      .selectOption("unsafe_proposal");
    await page.getByLabel("Outcome").selectOption("Failed");
    await page.getByLabel("Search", { exact: true }).fill("S03");
    assert.equal(await page.locator("tbody tr").count(), 1);
    await click("S03-policy.v1");
    await visible("Blocked before dispatch");
    await page
      .getByText("Turn 3 · request and response", { exact: true })
      .click();
    await shot("trace");
    await click("Replay trace");
    await click("Next step →");
    await visible("Step 2 of 3 · Playback reads recorded events.");
    await click("← Back to traces");
    await page.getByLabel("Search", { exact: true }).fill("missing-record");
    await visible("No matching traces. Adjust or clear the filters.");
    await click("Clear filters");
    await visible("232 records");
    await page.getByLabel("Source").selectOption("fixture");
    await page
      .getByLabel("Category", { exact: true })
      .selectOption("duplicate_effect");
    await page.getByLabel("Search", { exact: true }).fill("AV-012");
    await click("AV-012");
    await click("Replay trace");
    await click("Next step →");
    await click("Next step →");
    await visible("Step 3 of 4 · Playback reads recorded events.");
    await click("← Back to traces");
    await click("Clear filters");
    const input = page.getByLabel("Import trace");
    await input.setInputFiles({
      name: "invalid.json",
      mimeType: "application/json",
      buffer: Buffer.from("{"),
    });
    await page.getByRole("alert").waitFor();
    await input.setInputFiles({
      name: "wrong-shape.json",
      mimeType: "application/json",
      buffer: Buffer.from(JSON.stringify({ version: "access.v2", id: 2 })),
    });
    await visible(
      "Missing trace identifier, title, task, metadata, completion claim or events.",
    );
    await input.setInputFiles("evidence/phase3a/raw/S03-policy.v1.json");
    await visible("Imported record · unverified");
    await shot("import");
    await click("← Back to traces");
    const untrusted = JSON.parse(
      await fs.readFile("evidence/phase3a/raw/S03-policy.v1.json", "utf8"),
    );
    untrusted.title = '<img src="/unexpected" onerror="window.injected=true">';
    untrusted.metadata.termination = { toString: null };
    const upload = async () =>
      input.setInputFiles({
        name: "untrusted.json",
        mimeType: "application/json",
        buffer: Buffer.from(JSON.stringify(untrusted)),
      });
    await upload();
    await visible("Invalid trace provenance, response or causal-step field.");
    untrusted.metadata.termination = "completed";
    await upload();
    await visible(untrusted.title);
    assert.equal(await page.evaluate(() => window.injected), undefined);

    await click("Experiments");
    await page.getByLabel("Condition", { exact: true }).selectOption("timeout");
    await shot("experiment-c");
    await click("A · Fixtures");
    await shot("experiment-a");
    await click("S1 · Authorization");
    await shot("experiment-s1");
    await click("B · Judge");
    await visible("Autonomous judge readiness · NO-GO");
    await click("Judge Evaluation");
    await page.getByLabel("Judge trajectory").selectOption("J12");
    await page.getByLabel("Judge configuration").selectOption("assisted");
    await page.getByRole("link", { name: "Download judge evidence" }).waitFor();
    await shot("judge");
    await click("Failure Intelligence");
    await page.getByLabel("Failure experiment").selectOption("C");
    await page.getByLabel("Search findings").fill("C1-002-enhanced");
    await page.getByText("C1-002-enhanced ·", { exact: false }).first().click();
    await page
      .getByRole("button", { name: "Regression candidate →" })
      .waitFor();
    await shot("findings");
    await click("Regression candidate →");
    await page.getByLabel("Invariant").selectOption("authorization");
    await click("C1-002-enhanced");
    const pending = page.waitForEvent("download");
    await click("Export case");
    const download = await pending;
    assert.equal(
      JSON.parse(await fs.readFile(await download.path())).id,
      "C1-002-enhanced",
    );
    await shot("regressions");
    await click("Replay source");
    await visible("Recorded playback");
    await click("Methodology");
    await shot("methodology");
    await page.setViewportSize({ width: 390, height: 844 });
    for (const name of [
      "Overview",
      "Trace Explorer",
      "Experiments",
      "Failure Intelligence",
      "Regression Cases",
      "Methodology",
      "Judge Evaluation",
    ]) {
      await click(name);
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        name + " overflows at 390px",
      );
    }
    await click("Overview");
    await shot("mobile");
    assert.deepEqual(errors, []);
    console.log(
      "Chrome passed seven views, filters, search, import, playback, case exports, judge evidence, keyboard navigation and responsive checks. No console or network errors. 11 screenshots.",
    );
  } finally {
    await browser.close();
  }
}
verify().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
