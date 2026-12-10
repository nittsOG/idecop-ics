// Browser check of the Plant input screen (D55; docs/04-plant-data-input.md §8 item 4).
//
//   node scripts/plant_input_browser_check.cjs
//
// Needs the API on http://127.0.0.1:8000 (uvicorn src.api.main:app --port 8000)
// and the frontend on http://localhost:5173 (npm run dev in src/frontend), and
// Playwright for Node (require("playwright") must load). Override the page with
// IDECOP_UI=<url>.
//
// It copies the testbed's workbook to a temporary plant, adds an asset in the
// Supervisory zone, sees the checks react, connects it, drafts its profile,
// builds, switches the other screens to the result, and opens the Dashboard on
// it. At the end it switches back to the testbed and removes the temporary
// plant. It writes nothing else and changes no frozen file.

const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const ROOT = path.resolve(__dirname, "..");
const UI = process.env.IDECOP_UI || "http://localhost:5173";
const API = "http://127.0.0.1:8000";
const PLANT = "browser-check";
const NEW = "Asset-11"; // the name the screen gives the eleventh asset

const passed = [];
function ok(cond, what) {
  if (!cond) throw new Error(`FAIL  ${what}`);
  passed.push(what);
  console.log(`ok  ${what}`);
}

async function api(route, opts = {}) {
  const res = await fetch(API + route, { headers: { "Content-Type": "application/json" }, ...opts });
  return { status: res.status, body: await res.json().catch(() => null) };
}

function removePlant() {
  fs.rmSync(path.join(ROOT, "data", "plants", PLANT), { recursive: true, force: true });
}

async function checksText(page) {
  return (await page.locator(".pi-issues").innerText()).replace(/\s+/g, " ");
}

async function waitChecks(page, re, what) {
  await page.waitForFunction(
    (src) => new RegExp(src).test(document.querySelector(".pi-issues")?.innerText ?? ""),
    re.source, { timeout: 10000 },
  ).catch(() => {});
  ok(re.test(await checksText(page)), what);
}

(async () => {
  const health = await api("/health").catch(() => null);
  if (!health || health.status !== 200) {
    console.error(`The API is not answering on ${API}. Start it first.`);
    process.exit(2);
  }
  await api("/database", { method: "POST", body: JSON.stringify({ plant: null }) });
  removePlant();

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1400, height: 1000 } });
  const consoleErrors = [];
  page.on("console", (m) => { if (m.type() === "error") consoleErrors.push(m.text()); });
  page.on("pageerror", (e) => consoleErrors.push(String(e)));
  page.on("dialog", (d) => (d.type() === "prompt" ? d.accept(PLANT) : d.accept()));

  try {
    await page.goto(UI);
    await page.waitForSelector('[data-asset="PLC-01"]', { timeout: 15000 });
    ok(await page.locator(".db-note").count() === 0, "the Dashboard opens on the testbed, with no plant note");

    await page.getByRole("button", { name: "Plant input" }).click();
    await page.getByLabel("Plant").selectOption("testbed");
    await page.waitForSelector('[data-zone="Supervisory"]');
    ok(await page.getByText("Read-only: use Copy to edit.").count() === 1, "the testbed's workbook opens read-only");

    await page.getByRole("button", { name: "Copy", exact: true }).click();
    await page.waitForFunction((n) => document.querySelector('select[aria-label="Plant"]')?.value === n, PLANT);
    await waitChecks(page, /0 errors, 0 warnings/, "a copy of the testbed opens and checks clean");

    await page.locator('[data-zone="Supervisory"] text').click();
    await page.getByRole("button", { name: "Add asset", exact: true }).click();
    await page.waitForSelector(`[data-asset="${NEW}"]`);
    ok(await page.locator(".pi-side label", { hasText: /^Zone/ }).locator("select").inputValue() === "Supervisory",
       `${NEW} is added to the selected zone`);
    await page.locator(".pi-side label", { hasText: /^Type/ }).locator("select").selectOption("HMI");
    await waitChecks(page, new RegExp(`'${NEW}' has no connection`), "the checks warn that the new asset has no connection");
    ok(/'Asset-11' has no profile/.test(await checksText(page)), "the checks refuse the new asset without a profile");
    ok(await page.getByRole("button", { name: "Build" }).isDisabled(), "Build is disabled while a check fails");

    await page.getByRole("button", { name: "Connect", exact: true }).click();
    await page.locator(`[data-asset="${NEW}"]`).click();
    await page.locator('[data-asset="PLC-01"]').click();
    await page.waitForSelector(`[data-edge="${NEW}→PLC-01"]`);
    ok(true, "connect mode draws the connection from the new asset to PLC-01");
    await page.waitForFunction(
      (n) => !(document.querySelector(".pi-issues")?.innerText ?? "").includes(`'${n}' has no connection`), NEW,
      { timeout: 10000 },
    ).catch(() => {});
    ok(!/has no connection/.test(await checksText(page)), "the no-connection warning goes once the asset is connected");

    await page.getByRole("button", { name: "Asset profiles" }).click();
    await page.getByRole("button", { name: "Draft empty profiles" }).click();
    await waitChecks(page, /0 errors/, "the drafted profile clears the last error");
    ok(/describe the testbed's products/.test(await page.locator(".pi-message").innerText()),
       "the screen says the drafts must be replaced with the plant's own text");

    await page.getByRole("button", { name: "Build" }).click();
    await page.waitForSelector(".pi-build", { timeout: 20000 });
    const built = (await page.locator(".pi-build").innerText()).replace(/\s+/g, " ");
    ok(/Built .*browser-check[\\/]plant\.db/.test(built), "Build writes data/plants/browser-check/plant.db");
    ok(/11 assets, 19 connections, 5 paths, 11 decoy candidates/.test(built),
       "the build counts the new asset, its connection and its decoy card");
    ok(/\d+ profiles are word for word the drafts/.test(built), "the build says how many profiles are still the drafts");

    await page.locator(".pi-build").getByRole("button", { name: "Use this plant in the other screens" }).click();
    await page.waitForSelector(".pi-db strong");
    ok((await page.locator(".pi-db strong").innerText()) === PLANT, "the other screens now use the new plant");

    await page.getByRole("button", { name: "Dashboard" }).click();
    await page.waitForSelector(`[data-asset="${NEW}"]`, { timeout: 15000 });
    ok((await page.locator(".db-note").innerText()).includes(PLANT), "the Dashboard opens on the plant and names it");
    ok(await page.locator(`[data-edge="${NEW}→PLC-01"]`).count() === 1, "the Dashboard's graph shows the new asset and its connection");

    await page.getByRole("button", { name: "Plausibility Review" }).click();
    await page.waitForFunction(() => /Asset-11/.test(document.body.innerText), null, { timeout: 15000 }).catch(() => {});
    ok(/Asset-11/.test(await page.locator("body").innerText()), "the Plausibility Review lists the new asset's card for review");

    ok(consoleErrors.length === 0, `no error in the browser's console${consoleErrors.length ? ": " + consoleErrors.join(" | ") : ""}`);
  } finally {
    await browser.close();
    await api("/database", { method: "POST", body: JSON.stringify({ plant: null }) });
    removePlant();
  }
  const db = await api("/health");
  ok(db.body?.database?.testbed === true, "the API is back on the testbed and the temporary plant is removed");
  console.log(`\nALL ${passed.length} BROWSER CHECKS PASSED`);
})().catch(async (e) => {
  console.error(e.message || e);
  await api("/database", { method: "POST", body: JSON.stringify({ plant: null }) }).catch(() => {});
  removePlant();
  process.exit(1);
});
