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
// it. The review's checks (docs/04-plant-input-review.md) follow: a zone cannot
// be renamed to a name in use, every screen names its database, a new plant has
// an Attacker node, unsaved edits are not dropped silently, and a refused build
// lists its issues. At the end it switches back to the testbed and removes the
// temporary plants. It writes nothing else and changes no frozen file.

const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const ROOT = path.resolve(__dirname, "..");
const UI = process.env.IDECOP_UI || "http://localhost:5173";
const API = "http://127.0.0.1:8000";
const PLANT = "browser-check";
const NEW_PLANT = "browser-check-new";    // a copy of the template (review finding F4)
const MAP_ONLY = "browser-check-map";     // the example without profiles or paths (F5)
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
  for (const p of [PLANT, NEW_PLANT, MAP_ONLY]) {
    fs.rmSync(path.join(ROOT, "data", "plants", p), { recursive: true, force: true });
  }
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
  let promptName = PLANT;
  const confirms = [];
  page.on("dialog", (d) => {
    if (d.type() === "prompt") return d.accept(promptName);
    confirms.push(d.message());
    return d.accept();
  });

  try {
    await page.goto(UI);
    await page.waitForSelector('[data-asset="PLC-01"]', { timeout: 15000 });
    ok(await page.locator(".db-note").count() === 0, "the Dashboard opens on the testbed, with no plant note");
    ok(/Loaded: demo plant \(testbed\)/.test(await page.locator(".db-badge").innerText()),
       "every screen names what is loaded: the demo plant, the testbed (F7)");
    ok(/built-in demo plant/.test(await page.locator(".db-badge").getAttribute("title") ?? ""),
       "the top bar says what the testbed is, in its tooltip");

    await page.getByRole("button", { name: "Plant input" }).click();
    await page.getByLabel("Plant").selectOption("testbed");
    await page.waitForSelector('[data-zone="Supervisory"]');
    ok(await page.getByText("Read-only: use Copy to edit.").count() === 1, "the testbed's workbook opens read-only");

    await page.getByRole("button", { name: "Copy", exact: true }).click();
    await page.waitForFunction((n) => document.querySelector('select[aria-label="Plant"]')?.value === n, PLANT);
    await waitChecks(page, /0 errors, 0 warnings/, "a copy of the testbed opens and checks clean");

    await page.locator('[data-zone="Supervisory"] text').click();
    const zoneName = page.locator(".pi-side label", { hasText: /^Name/ }).locator("input");
    await zoneName.fill("Control");
    await zoneName.press("Enter");
    await page.waitForTimeout(400);
    const zonesNow = await page.$$eval("[data-zone]", (els) => els.map((e) => e.getAttribute("data-zone")));
    ok(zonesNow.filter((z) => z === "Control").length === 1 && zonesNow.includes("Supervisory")
       && /in use already/.test(await page.locator(".pi-side").innerText()),
       "renaming a zone to a name in use is refused, and no zone or asset moves (F1)");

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
    await page.waitForSelector(".pi-message");
    const drafted = await page.locator(".pi-message").innerText();
    ok(/describe the demo plant's \(testbed's\) equipment, so rewrite them for this plant/.test(drafted),
       "the screen says the drafts must be replaced with the plant's own text");
    // The new HMI forwards to no historian, so the template's 'what it runs' is left blank and
    // named, not written with a gap (review finding F2); the engineer writes it.
    ok(/mentions a machine this asset has no link to in this plant/.test(drafted) && /Asset-11 \(what it runs\)/.test(drafted),
       "a draft field whose template names a missing machine is left blank and named (F2)");
    await page.locator(".pi-profile", { hasText: NEW }).locator("label", { hasText: "What it runs" }).locator("textarea")
      .fill("The plant's own HMI software, written by the engineer.");
    await waitChecks(page, /0 errors/, "the drafted profile, completed by hand, clears the last error");

    await page.getByRole("button", { name: "Build" }).click();
    await page.waitForSelector(".pi-build", { timeout: 20000 });
    const built = (await page.locator(".pi-build").innerText()).replace(/\s+/g, " ");
    const dbTitle = await page.locator(".pi-build strong").getAttribute("title");
    ok(/browser-check is built \(data\/plants\/browser-check\/plant\.db\)/.test(built)
       && /browser-check[\\/]plant\.db$/.test(dbTitle ?? ""), "Build writes data/plants/browser-check/plant.db and says so plainly");
    ok(/It has 11 assets, 19 connections and 5 attack paths\. 11 of the assets are possible decoy locations/.test(built),
       "the build counts the new asset, its connection and its decoy card");
    ok(/\d+ asset descriptions are still the tool's sample text/.test(built), "the build says how many profiles are still the drafts");

    await page.locator(".pi-build").getByRole("button", { name: "Load this plant", exact: true }).click();
    await page.waitForFunction((n) => document.querySelector(".pi-db strong")?.innerText === n, PLANT, { timeout: 10000 })
      .catch(() => {});
    ok((await page.locator(".pi-db strong").innerText()) === PLANT, "the other screens now use the new plant");
    ok((await page.locator(".db-badge").innerText()).includes(`Loaded: ${PLANT}`),
       "the top bar names the plant at once, before another screen is opened");
    ok(await page.locator(".pi-db").getByRole("button", { name: "Load demo plant (testbed)" }).count() === 1,
       "once a plant is loaded, a button loads the demo plant (testbed) again");
    ok(await page.locator(".pi-build").getByRole("button", { name: "Open Plausibility Review" }).count() === 1,
       "once switched, the build's next step is a button to the Plausibility Review");

    await page.getByRole("button", { name: "Dashboard" }).click();
    await page.waitForSelector(`[data-asset="${NEW}"]`, { timeout: 15000 });
    ok((await page.locator(".db-note").innerText()).includes(PLANT), "the Dashboard opens on the plant and names it");
    ok(await page.locator(`[data-edge="${NEW}→PLC-01"]`).count() === 1, "the Dashboard's graph shows the new asset and its connection");

    // No card is confirmed yet, so Run is refused (D26). The refusal is worded for a person, the
    // graph stays on screen, the backend's own text is kept under Details, and a button opens the
    // review (user, 11 December 2026).
    const seenRun = consoleErrors.length;
    await page.locator(".toolbar").getByRole("button", { name: "Run", exact: true }).click();
    await page.waitForSelector(".problem", { timeout: 10000 });
    const refusal = (await page.locator(".problem").innerText()).replace(/\s+/g, " ");
    ok(/No decoy locations are confirmed yet/.test(refusal) && await page.locator(`[data-asset="${NEW}"]`).count() === 1,
       "Run with no confirmed decoy location says so plainly, and the Dashboard stays on screen");
    ok(/No candidate locations yet: L is empty/.test(await page.locator(".problem-details p").textContent()),
       "the backend's own refusal is kept under Details");
    consoleErrors.push(...consoleErrors.splice(seenRun).filter((m) => !/status of 400/.test(m)));
    await page.locator(".problem").getByRole("button", { name: "Open Plausibility Review" }).click();
    await page.waitForSelector(".asset-name", { timeout: 15000 }).catch(() => {});
    ok(await page.locator("h1", { hasText: "Plausibility review" }).count() === 1
       && (await page.locator(".asset-name").allInnerTexts()).includes(NEW),
       "the button opens the Plausibility Review, which lists the new asset's card for review");
    ok((await page.locator(".db-badge").innerText()).includes(`Loaded: ${PLANT}`), "the Plausibility Review names the plant's database (F7)");
    const reviewText = await page.locator(".app").innerText();
    ok(/No AI suggestion — needs your answer/.test(reviewText) && !/notebook|route [AB]/i.test(reviewText),
       "a card without an AI suggestion says plainly that it needs the reviewer's own answer");

    // Unsaved edits are not dropped silently (F6), and a new plant has an Attacker node (F4).
    await page.getByRole("button", { name: "Plant input" }).click();
    await page.locator('select[aria-label="Plant"]').selectOption(PLANT);
    await page.waitForSelector('[data-asset="PLC-01"]');
    await page.locator('[data-asset="PLC-01"]').click();
    await page.locator(".pi-side label", { hasText: /^Purdue/ }).locator("input").fill("1");
    promptName = NEW_PLANT;
    await page.getByRole("button", { name: "New plant" }).click();
    await page.waitForFunction((n) => document.querySelector('select[aria-label="Plant"]')?.value === n, NEW_PLANT);
    ok(confirms.some((m) => /unsaved changes/.test(m)), "leaving a plant with unsaved edits asks first (F6)");
    await page.waitForSelector('[data-asset="Attacker"]', { timeout: 5000 }).catch(() => {});
    ok(await page.locator('[data-asset="Attacker"]').count() === 1, "a new plant from the template shows the Attacker node to connect from (F4)");

    // A refused build lists its issues (F5).
    await api(`/plants/example-90001/copy?to=${MAP_ONLY}`, { method: "POST" });
    for (const f of ["paths.csv", "asset_profiles.csv"]) fs.rmSync(path.join(ROOT, "data", "plants", MAP_ONLY, f));
    await page.reload();
    await page.getByRole("button", { name: "Plant input" }).click();
    await page.locator('select[aria-label="Plant"]').selectOption(MAP_ONLY);
    await waitChecks(page, /0 errors/, "a plant with only its map checks clean at the map stage");
    const seen = consoleErrors.length;
    await page.getByRole("button", { name: "Build" }).click();
    await waitChecks(page, /asset_profiles\.csv is missing/, "a refused build lists its issues in the Checks (F5)");
    // The browser logs the refusal's 422 response itself; that one is expected.
    const after = consoleErrors.splice(seen);
    consoleErrors.push(...after.filter((m) => !/status of 422/.test(m)));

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
