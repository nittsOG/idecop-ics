// Browser check of AI suggestions for plants (D56; docs/04-ai-suggestions-proposal.md).
//
//   node scripts/ai_suggest_browser_check.cjs
//
// Needs the API on http://127.0.0.1:8000 (uvicorn src.api.main:app --port 8000), the
// frontend on http://localhost:5173 (npm run dev in src/frontend), and Playwright for
// Node. Override the page with IDECOP_UI=<url>. It starts its own stand-in model server
// (scripts/ai_standin_server.py) on port 8765, so no model, key or network is needed.
//
// It adds a profile on the AI profiles screen, tests it, makes it active, then on a copy
// of example-90001 presses Generate on the Plausibility Review and sees every card name
// the profile, model, time and run of its suggestion. On a plant whose name does not
// start with example- it sees Generate wait for the off-site tick. On the example copy it
// presses Accept AI answer on one card and sees the card, the count and the Dashboard say
// it was accepted from the AI, not checked by an expert (D57). The testbed refuses
// Generate. At the end it puts the profile list back exactly as it was, switches back to
// the testbed and removes its plants. The Save key box is checked only when the backend
// was started with IDECOP_SECRETS_FILE in the temporary folder, so your own secrets
// file is never written.

const fs = require("fs");
const os = require("os");
const path = require("path");
const { spawn } = require("child_process");
const { chromium } = require("playwright");

const ROOT = path.resolve(__dirname, "..");
const UI = process.env.IDECOP_UI || "http://localhost:5173";
const API = "http://127.0.0.1:8000";
const STANDIN_PORT = 8765;
const DUMMY = "example-browser-ai";
const REAL = "browser-ai-real";
const PID = "browser-check-standin";
const LABEL = "Browser check stand-in";

const passed = [];
const skipped = [];
function ok(cond, what) {
  if (!cond) throw new Error(`FAIL  ${what}`);
  passed.push(what);
  console.log(`ok  ${what}`);
}

async function api(route, opts = {}) {
  const res = await fetch(API + route, { headers: { "Content-Type": "application/json" }, ...opts });
  return { status: res.status, body: await res.json().catch(() => null) };
}

function plantDir(name) {
  return path.join(ROOT, "data", "plants", name);
}

function removePlants() {
  for (const p of [DUMMY, REAL]) fs.rmSync(plantDir(p), { recursive: true, force: true });
}

function copyExample(to) {
  const src = plantDir("example-90001");
  fs.mkdirSync(plantDir(to), { recursive: true });
  for (const f of fs.readdirSync(src)) {
    if (f.endsWith(".csv")) fs.copyFileSync(path.join(src, f), path.join(plantDir(to), f));
  }
}

async function waitFor(fn, ms, what) {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    if (await fn()) return true;
    await new Promise((r) => setTimeout(r, 200));
  }
  throw new Error(`FAIL  timed out: ${what}`);
}

async function openScreen(page, label) {
  await page.goto(UI);
  await page.getByRole("button", { name: label, exact: true }).click();
}

(async () => {
  const health = await api("/health").catch(() => null);
  if (!health || health.status !== 200) {
    console.error(`The API is not answering on ${API}. Start it first.`);
    process.exit(2);
  }
  const start = (await api("/ai/profiles")).body;
  const profilesFile = start.profiles_file;
  const backup = fs.existsSync(profilesFile) ? fs.readFileSync(profilesFile) : null;
  const tmpSecrets = path.resolve(start.secrets_file).startsWith(path.resolve(os.tmpdir()));

  const python = fs.existsSync(path.join(ROOT, ".venv", "bin", "python"))
    ? path.join(ROOT, ".venv", "bin", "python") : "python3";
  const standin = spawn(python, [path.join(ROOT, "scripts", "ai_standin_server.py"), "--port", String(STANDIN_PORT)],
                        { stdio: "ignore" });
  await waitFor(async () => (await fetch(`http://127.0.0.1:${STANDIN_PORT}/v1/models`).catch(() => null))?.ok,
                10000, "the stand-in model server starts");
  // A short pause per card, so the progress line can be seen.
  await fetch(`http://127.0.0.1:${STANDIN_PORT}/control`, {
    method: "POST", body: JSON.stringify({ queue: [], delay: 0.15, key: null }),
  });

  removePlants();
  copyExample(DUMMY);
  copyExample(REAL);
  for (const p of [DUMMY, REAL]) {
    const b = await api(`/plants/${p}/build`, { method: "POST" });
    if (b.status !== 200) throw new Error(`could not build ${p}: ${JSON.stringify(b.body)}`);
  }

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1300, height: 1000 } });
  const consoleErrors = [];
  page.on("console", (m) => { if (m.type() === "error") consoleErrors.push(m.text()); });
  page.on("pageerror", (e) => consoleErrors.push(String(e)));
  const dialogs = [];
  page.on("dialog", (d) => { dialogs.push(d.message()); return d.accept(); });

  try {
    // ---- the AI profiles screen
    await openScreen(page, "AI profiles");
    await page.getByRole("heading", { name: "AI profiles" }).waitFor();
    const caution = await page.locator(".aip-caution").innerText();
    ok(/real plant's data/.test(caution), "the screen carries the caution for real plants");
    await page.locator(".aip-caution summary").click().catch(() => {});

    await page.getByRole("button", { name: "Add profile" }).click();
    const form = page.locator(".aip-form");
    await form.getByLabel("Name shown on screens").fill(LABEL);
    await form.getByLabel("Short name").fill(PID);
    await form.getByLabel("Server address").fill(`http://127.0.0.1:${STANDIN_PORT}/v1`);
    await form.getByLabel("Model name").fill("standin-model");
    await form.getByLabel("Where it runs").selectOption("no");
    await form.getByRole("button", { name: "Save profile" }).click();
    const card = page.locator(`[data-profile="${PID}"]`);
    await card.waitFor();
    ok(/sends data to 127\.0\.0\.1/.test(await card.innerText()) && /off this computer/.test(await card.innerText()),
       "a new profile set as off-site says that it sends data off this computer");
    ok(/No key needed/.test(await card.innerText()), "a profile without a key's name needs no key");

    const seen = consoleErrors.length;   // the refusal below is expected: the browser logs its 422
    await page.getByRole("button", { name: "Add profile" }).click();
    await form.getByLabel("Short name").fill("bad");
    await form.getByLabel("Server address").fill("ftp://x");
    await form.getByLabel("Model name").fill("m");
    await form.getByRole("button", { name: "Save profile" }).click();
    await page.locator(".aip-form .error").waitFor();
    ok(/must start with http/.test(await page.locator(".aip-form .error").innerText()),
       "a bad server address is refused in plain words");
    await form.getByRole("button", { name: "Cancel" }).click();
    consoleErrors.push(...consoleErrors.splice(seen).filter((m) => !/status of 422/.test(m)));

    // review finding A2: a public server marked on-premises says it still counts as off-site
    await api("/ai/profiles", { method: "POST", body: JSON.stringify({ profile: {
      id: `${PID}-onprem`, label: "Marked on-premises", base_url: "https://8.8.8.8/v1", model: "m", on_premises: true } }) });
    await openScreen(page, "AI profiles");
    const marked = page.locator(`[data-profile="${PID}-onprem"]`);
    await marked.waitFor();
    ok(/counts as off-site/.test(await marked.locator("[data-onprem-note]").innerText())
       && /off this computer, to 8\.8\.8\.8/.test(await marked.innerText()),
       "a public server marked on-premises is shown as off-site, with the reason");
    await api(`/ai/profiles/${PID}-onprem`, { method: "DELETE" });
    await openScreen(page, "AI profiles");
    await card.waitFor();

    // The user's report of 12 December 2026: Make active must check that the model works.
    ok((await card.locator("[data-last-test='none']").count()) === 1, "a new profile says it has not been tested");
    const seenRefusal = consoleErrors.length;   // the refused Make active below is expected: the browser logs its 409
    await fetch(`http://127.0.0.1:${STANDIN_PORT}/control`, {   // the check passes, the sample card fails twice
      method: "POST", body: JSON.stringify({ queue: ["ok", "badjson", "badjson"], delay: 0.15, key: null }),
    });
    await card.getByRole("button", { name: "Make active" }).click();
    await card.locator("[data-test-result='failed']").waitFor({ timeout: 15000 });
    const refusedText = await card.locator(".aip-test").innerText();
    ok(/Not made active/.test(refusedText) && /sample card/.test(refusedText) && (await card.locator(".chip.ok").count()) === 0,
       "Make active tests the model first and refuses one that cannot answer a real card, showing each step");
    await card.locator("[data-last-test='failed']").waitFor({ timeout: 5000 });
    ok(true, "the failed test stays on the profile with its time and reason");
    consoleErrors.push(...consoleErrors.splice(seenRefusal).filter((m) => !/status of 409/.test(m)));
    await fetch(`http://127.0.0.1:${STANDIN_PORT}/control`, {
      method: "POST", body: JSON.stringify({ queue: ["ok", "badjson", "badjson"], delay: 0.15, key: null }),
    });
    await card.getByRole("button", { name: "Make active anyway" }).click();
    await card.locator(".chip.ok").waitFor({ timeout: 15000 });
    ok((await card.locator("[data-last-test='failed']").count()) === 1, "Make active anyway works, and the card still says its test failed");
    await fetch(`http://127.0.0.1:${STANDIN_PORT}/control`, {
      method: "POST", body: JSON.stringify({ queue: [], delay: 0.15, key: null }),
    });

    await card.getByRole("button", { name: "Test" }).click();
    await card.locator(".aip-test-title").waitFor({ timeout: 15000 });
    ok(/Works: the model answered a real card/.test(await card.locator(".aip-test").innerText()),
       "Test reaches the model, has it answer one real card, and reports that it works");
    await card.locator("[data-last-test='ok']").waitFor({ timeout: 5000 });
    ok(/Last test passed .+ s a card/.test(await card.locator("[data-last-test]").innerText()),
       "the profile then shows its last test passed, with the time a card took");
    ok((await card.locator(".chip.ok").innerText()) === "Active", "the profile is active");

    await card.getByRole("button", { name: "Duplicate" }).click();
    ok((await form.getByLabel("Name shown on screens").inputValue()) === `${LABEL} (copy)`
       && (await form.getByLabel("Short name").inputValue()) === `${PID}-copy`, "Duplicate opens a copy under a new name");
    await form.getByRole("button", { name: "Cancel" }).click();

    if (tmpSecrets) {
      await page.getByLabel("Key's name", { exact: true }).last().fill("BROWSER_CHECK_KEY");
      await page.getByLabel("Key", { exact: true }).fill("bc-secret-value-123456");
      await page.locator(".aip-keybox").getByRole("button", { name: "Save key" }).click();
      await page.locator(".aip-keybox .aip-ok").waitFor();
      const text = await page.locator(".aip-keybox").innerText();
      ok(/Saved BROWSER_CHECK_KEY/.test(text) && !text.includes("bc-secret-value-123456")
         && (await page.getByLabel("Key", { exact: true }).inputValue()) === "",
         "Save key stores the key, clears the box and never shows it");
    } else {
      skipped.push("Save key (the backend uses your own secrets file, which this check never writes)");
    }

    // ---- Generate on an example plant: no question asked
    await api("/database", { method: "POST", body: JSON.stringify({ plant: DUMMY }) });
    await openScreen(page, "Plausibility Review");
    const panel = page.locator("[data-ai-panel]");
    await panel.waitFor();
    ok(new RegExp(`AI profile: ${LABEL}`).test(await panel.innerText()), "Screen 3 names the active profile");
    ok((await panel.locator("[data-panel-test='ok']").count()) === 1, "Screen 3 says the active profile passed its last test");
    ok((await page.locator("[data-warning]").count()) === 0, "an example plant needs no off-site tick");
    await panel.getByRole("button", { name: "Generate suggestions" }).click();
    await page.locator(".aip-progress").waitFor({ timeout: 5000 });
    ok(/Asking the AI about card|Starting/.test(await page.locator(".aip-progress").innerText()),
       "a run shows its progress with Cancel");
    await page.locator("[data-last-run]").waitFor({ timeout: 60000 });
    ok(/finished\. 13 of 13 card\(s\) scored/.test(await page.locator("[data-last-run]").innerText()),
       "the run finishes and says how many cards it scored");
    await waitFor(async () => (await page.locator(".ai-source").count()) === 13, 10000, "the cards reload");
    const src = await page.locator(".ai-source").first().innerText();
    ok(new RegExp(`Suggested by ${LABEL} · model standin-model · .+ · run 1 · sent to 127\\.0\\.0\\.1`).test(src),
       "each card names the profile, model, time and run of its suggestion");
    ok((await page.locator(".chip.ai").count()) === 13, "every card now shows an AI suggestion to check");

    await panel.getByText("Run history (1)").click();
    await panel.locator("[data-run='1']").getByRole("button", { name: "Cards" }).click();
    await panel.locator(".aip-items li").first().waitFor();
    ok((await panel.locator(".aip-items li").count()) === 13, "the run history lists each card's outcome");

    await panel.getByRole("button", { name: "Generate fresh suggestions" }).click();
    await page.locator("[data-last-run='2']").waitFor({ timeout: 60000 });
    await waitFor(async () => /run 2/.test(await page.locator(".ai-source").first().innerText()), 10000,
                  "the cards show the second run");
    ok(true, "pressing Generate again makes a fresh run and the cards show it");

    // review finding A11: Cancel says it was pressed, and the run stops
    await fetch(`http://127.0.0.1:${STANDIN_PORT}/control`, {
      method: "POST", body: JSON.stringify({ queue: [], delay: 1.0, key: null }),
    });
    await panel.getByRole("button", { name: "Generate fresh suggestions" }).click();
    await page.locator(".aip-progress").waitFor({ timeout: 5000 });
    await page.locator(".aip-progress").getByRole("button", { name: "Cancel" }).click();
    await page.locator("[data-cancelling]").waitFor({ timeout: 5000 });
    await page.locator("[data-last-run='3']").waitFor({ timeout: 30000 });
    ok(/cancelled/.test(await page.locator("[data-last-run]").innerText()),
       "Cancel says it was pressed, and the run ends cancelled");
    await fetch(`http://127.0.0.1:${STANDIN_PORT}/control`, {
      method: "POST", body: JSON.stringify({ queue: [], delay: 0.15, key: null }),
    });

    // ---- Accept AI answer (D57, the user's choice of 12 December 2026)
    await openScreen(page, "Plausibility Review");
    await page.locator(".card").first().waitFor();
    ok(/press Accept AI answer on it/.test(await page.locator(".rules").last().innerText()),
       "the screen says what Accept AI answer does, for a card you can't judge yourself");
    const cardNamed = (n) => page.locator(".card").filter({ has: page.locator(".asset-name", { hasText: new RegExp(`^${n}$`) }) });
    const hmi = cardNamed("HMI");
    const other = cardNamed("Historian");
    await other.locator("select").first().selectOption("mostly_yes");
    ok(await other.getByRole("button", { name: "Accept AI answer" }).isDisabled(),
       "once you change an answer, Accept AI answer is off: the card is your own answer now");
    await hmi.getByRole("button", { name: "Accept AI answer" }).click();
    await hmi.locator(".chip.aiacc").waitFor({ timeout: 10000 });
    const accText = await hmi.locator(".accepted-label").innerText();
    ok(/Accepted from AI — on the shortlist/.test(await hmi.locator(".chips").innerText())
       && new RegExp(`Accepted from the AI, not checked by an expert · ${LABEL} · model standin-model · run \\d+ · accepted`).test(accText),
       "an accepted card says so, with the profile, model and run");
    ok(/\(1 accepted from AI, not checked by an expert\)/.test(await page.locator(".subtitle").innerText())
       && (await hmi.getByRole("button", { name: "Accept AI answer" }).count()) === 0
       && (await hmi.locator("textarea").inputValue()) === ""
       && /only if you check this card yourself/.test(await hmi.locator(".reason").innerText()),
       "the count says how many were accepted from the AI, and the card offers your own reason, not the AI's");
    await openScreen(page, "Dashboard");
    await page.getByLabel("Budget").selectOption("1");
    await page.getByRole("button", { name: "Run", exact: true }).click();
    await page.locator(".review-basis").waitFor({ timeout: 20000 });
    ok(/1 of the 1 decoy locations on the shortlist were accepted from the AI, not checked by an expert: HMI\./
         .test(await page.locator(".review-basis").innerText())
       && /Placed in this run from those: HMI\./.test(await page.locator(".review-basis").innerText()),
       "the Dashboard says which decoy locations were accepted from the AI, and which of them it placed");
    await openScreen(page, "Plausibility Review");
    const hmi2 = cardNamed("HMI");
    await hmi2.locator("textarea").fill("Checked myself: every path Mostly Yes, weakest path decides.");
    await hmi2.getByRole("button", { name: "Save change" }).click();
    await waitFor(async () => (await cardNamed("HMI").locator(".chip.aiacc").count()) === 0, 10000, "the mark goes");
    ok(/Confirmed — on the shortlist/.test(await cardNamed("HMI").locator(".chips").innerText())
       && !/accepted from AI/.test(await page.locator(".subtitle").innerText()),
       "writing your own reason makes the card yours: it is no longer marked accepted from the AI");

    // ---- a plant that is not an example: the off-site tick
    await api("/database", { method: "POST", body: JSON.stringify({ plant: REAL }) });
    await openScreen(page, "Plausibility Review");
    await page.locator("[data-warning='cloud']").waitFor();
    const gen = page.locator("[data-ai-panel]").getByRole("button", { name: "Generate suggestions" });
    ok(await gen.isDisabled(), "on a plant that is not an example, Generate waits for the off-site tick");
    ok(/sends each card's facts \(asset names and types/.test(await page.locator("[data-warning]").innerText()),
       "the warning says what would be sent and where");
    await page.locator("[data-warning] input[type=checkbox]").check();
    await gen.click();
    await page.locator("[data-last-run]").waitFor({ timeout: 60000 });
    const runs = (await api("/ai/runs")).body.runs;
    ok(runs.length === 1 && runs[0].cloud_warning_accepted === 1, "the run records that the warning was accepted");

    // ---- the testbed refuses
    await api("/database", { method: "POST", body: JSON.stringify({ plant: null }) });
    await openScreen(page, "Plausibility Review");
    await page.locator("[data-ai-panel='off']").waitFor();
    ok(/demo plant \(testbed\) keeps the AI suggestions/.test(await page.locator("[data-ai-panel]").innerText())
       && (await page.getByRole("button", { name: /Generate/ }).count()) === 0,
       "the demo plant (testbed) explains why it has no Generate button");
    const imported = page.locator(".ai-source[data-imported]");
    ok((await imported.count()) > 0
       && /Suggested by Qwen\/Qwen3-14B.*\(imported, before AI profiles\)/.test(await imported.first().innerText()),
       "the demo plant's cards say their suggestions were imported, before AI profiles (review finding A18)");

    // ---- the Files tab of the Plant input screen (the user's request of 12 December 2026)
    await openScreen(page, "Plant input");
    await page.getByLabel("Plant").selectOption(DUMMY);
    await page.getByRole("button", { name: "Files", exact: true }).click();
    const files = page.locator(`[data-files-tab="${DUMMY}"]`);
    await files.locator("[data-group='sheets']").waitFor();
    ok((await files.locator("[data-group='database'] [data-file='plant.db']").count()) === 1
       && (await files.locator("[data-run-row]").count()) >= 2
       && /plants[\\/]example-browser-ai/.test(await files.locator(".pi-path").innerText()),
       "Files: the plant's files are listed by kind with their folder, and its AI runs from the database");
    await files.getByRole("button", { name: "Export all runs to files" }).click();
    await files.locator("[data-group='ai-runs'] [data-file='ai-runs/run-1.jsonl']").waitFor({ timeout: 10000 });
    ok(/Wrote \d+ run files? to the ai-runs folder/.test(await files.locator("[data-files-message]").innerText())
       && /in ai-runs\/run-1\.jsonl/.test(await files.locator("[data-run-row='1']").innerText()),
       "Files: Export all runs writes them to the ai-runs folder, and they appear in the list");
    await files.getByLabel("Select zones.csv").check();
    await files.getByLabel("Select ai-runs/run-1.jsonl").check();
    const [zipDl] = await Promise.all([page.waitForEvent("download"),
      files.getByRole("button", { name: "Download selected (2)" }).click()]);
    ok(zipDl.suggestedFilename() === `${DUMMY}-files.zip`, "Files: the selected files download as one zip");
    const [oneDl] = await Promise.all([page.waitForEvent("download"),
      files.locator("[data-file='zones.csv']").getByRole("button", { name: "Download" }).click()]);
    ok(oneDl.suggestedFilename() === "zones.csv", "Files: one file downloads under its own name");
    await files.locator("[data-file='zones.csv']").getByRole("button", { name: "Show in folder" }).click();
    await page.waitForFunction(() => /file window|The file is at/.test(document.querySelector("[data-files-message]")?.innerText ?? ""));
    ok(true, "Files: Show in folder opens the file window, or says where the file is");

    // ---- delete the profile
    await openScreen(page, "AI profiles");
    await page.locator(`[data-profile="${PID}"]`).getByRole("button", { name: "Delete" }).click();
    await waitFor(async () => (await page.locator(`[data-profile="${PID}"]`).count()) === 0, 5000, "the profile goes");
    ok(dialogs.some((d) => /keep their own record/.test(d)), "Delete asks first and says that past runs keep their record");

    ok(consoleErrors.length === 0, `no errors in the browser console${consoleErrors.length ? ": " + consoleErrors.join(" | ") : ""}`);
  } finally {
    await browser.close();
    await api("/database", { method: "POST", body: JSON.stringify({ plant: null }) }).catch(() => {});
    if (backup) fs.writeFileSync(profilesFile, backup);
    else fs.rmSync(profilesFile, { force: true });
    removePlants();
    standin.kill();
  }
  for (const s of skipped) console.log(`skipped  ${s}`);
  console.log(`\nALL ${passed.length} AI SUGGESTION BROWSER CHECKS PASSED`);
})().catch((e) => {
  console.error(e.message);
  process.exit(1);
});
