# Setup Guide — running the prototype on your own computer

This guide takes a fresh clone to a working prototype: the database, the backend, and the browser screens you need for the A32 review. It also lets the evaluation scripts run.

The environment is pinned (D29), and one script sets everything up. You install Git and uv, then run `uv run scripts/setup.py` once. It builds `.venv` with:
- Python 3.14;
- every Python package, at the exact version recorded in `requirements.lock`;
- Node.js.

It then builds the database, installs the frontend's packages, and checks the result. The commands are the same on Windows, Linux (including Kali) and macOS. `README.md`'s *Running it* section is the short form of this guide.

**How this was checked.** On 14 October 2026, from a fresh clone of commit `d490df7` with this guide's batch applied, using uv 0.13.1 on Linux:
- **The setup script** was run first on the fresh clone, then again, and then in its check mode.
- **Recovery cases:** a `.venv` made with Python 3.12, a package removed by hand, a database built from an older seed, a database read in the wrong encoding, and a run with uv missing.
- **The other routes:** the setup by hand, the fallback without uv, and steps 4 to 6 were run as written too.
- **Not run here:** the uv installers in step 1 (uv was installed from PyPI instead), and anything on Windows or macOS, because neither system was available. A dry run confirmed that every locked package has a ready-made build for Windows (64-bit), macOS (Intel and Apple silicon) and Linux.
- **Re-checked on 18–19 October 2026, after D30 changed the database and the cards:**
  - the setup script on a fresh copy;
  - its warning on a database built before D30;
  - step 6, in Chromium.
- **On Kali.** Between 14 and 17 October 2026 the user ran the prototype on Kali Linux, the first run outside Claude's environment.

---

## What you are setting up

| Part | What it is | Where it lives |
|---|---|---|
| uv | One program that builds the environment and runs commands inside it | Installed once per computer (step 1) |
| Setup script | Builds the environment, the database and the frontend's packages, then checks them | `scripts/setup.py`, run once per clone (step 3) |
| Environment | Python 3.14, every package at its locked version, and Node.js 24 | `.venv/` in the repository, not tracked by git |
| Database | One SQLite file. It holds the network, the five attack paths, the ten candidate cards and your confirmations | `data/deception_placement.db`, not tracked by git |
| Backend | The FastAPI server. The screens read and write the database only through it | `http://127.0.0.1:8000`, terminal 1 |
| Frontend | The screens you use in the browser: Dashboard (Screen 1), Plausibility Review (Screen 3), and since D46, D55 and D56 the Sensitivity Sweep, Plant input and AI profiles | `http://localhost:5173`, terminal 2 |
| Scripts | Command-line checks, the comparison runs, and the review's export and import | `scripts/` |

**Three tracked files define the environment.**
- `.python-version` says `3.14`.
- `requirements.txt` lists the direct dependencies, with minimum versions.
- `requirements.lock` is generated from `requirements.txt`. It records the exact version and checksums of every package, Node included.

The `.venv` folder itself is never committed. It is built on each computer, because it holds paths and programs specific to that computer and operating system.

The backend and the frontend are two separate programs that keep running, so they need a terminal each. Both listen only on your own computer and are not reachable from your network.

**Not part of this setup:**
- The scoring notebook runs in Google Colab, on Google's GPU, in your browser. It uses Colab's own environment, with the pins D26 gave it, and you install nothing for it. Its steps are in A20 (`00-action-items.md`) and come at A32 step 3.
- Ollama is needed only by the explanation layer, which is not built yet (A6). *(D42: built; §7 sets Ollama up.)*
- The VM testbed (A21) is a separate build.

---

## 1. Install Git and uv (once per computer)

You do not need to install Python or Node.js yourself. uv downloads Python 3.14 if your computer lacks it, and Node comes inside the environment.

*On Windows (D50):* the freeze check hashes exact bytes, so Git must not convert line endings. Since 2 December 2026 the repository's `.gitattributes` (`* -text`) stops that on every machine, whatever `core.autocrlf` says; for a commit before then, clone with `git clone -c core.autocrlf=false <address>`. If Smart App Control is on, it blocks the Python that uv downloads: install Python 3.14 from python.org instead, run `[Environment]::SetEnvironmentVariable("UV_PYTHON_PREFERENCE","only-system","User")` once and open a new PowerShell, so that uv uses it. Confirmed on Windows 11 on 30 November 2026: Phase D reproduced exactly. Smart App Control blocked one compiled package file (OR-Tools' `cp_model_helper`) the first time it loaded, and later runs loaded it. If setup stops with "An Application Control policy has blocked this file", run it again, and report the block if it persists. The environment's Node.js launcher (`.venv\Scripts\node.exe`) stayed blocked, so on Windows with Smart App Control on, the frontend needs a later fix (D50); until then, run the frontend from the Kali VM.

**Git.** Check it with `git --version`. If it is missing, install Git for Windows, or run `sudo apt install git` on Kali, Debian or Ubuntu.

**uv.** These are uv's own instructions (#392):
- **Windows (PowerShell):**
  ```
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```
- **Linux, Kali or macOS:**
  ```
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```
- **With a Python you already have:** `pip install uv` or `pipx install uv`.

The first two download a script and run it, like any installer. The pip route avoids that.

Then **open a new terminal**, so that it finds uv, and check it with `uv --version`.

---

## 2. Bring the clone up to date

```
cd path/to/idecop-ics
git pull
git log -1 --oneline
```

The last line should show the newest commit on GitHub.

Run every command in this guide from the repository root, the folder that holds `README.md`, unless a step says otherwise.

---

## 3. Run the setup script (once per clone)

```
uv run scripts/setup.py
```

It works through four steps and prints `ok` after each check.
1. **Environment.** It creates `.venv` with Python 3.14, downloading Python first if needed. Then it installs exactly the locked packages, Node included, and checks every file's checksum. A `.venv` with another Python version, such as one made with the earlier instructions, is replaced.
2. **Database.** It builds `data/deception_placement.db` if it does not exist.
   - **It never changes an existing database,** because that holds your confirmations.
   - If the existing one no longer matches the current schema and seed, it prints a `WARNING` and leaves it alone. *Your review data* says what to do.
3. **Frontend.** It installs the exact JavaScript packages recorded in `src/frontend/package-lock.json`, using the Node inside `.venv`.
4. **Checks.** It checks the Python and Node versions, that the backend and its libraries import, the database's contents, and that the frontend builds.

It ends with `Setup complete.` and the commands that start the app. *D49:* when no card is confirmed yet, it also prints the command that restores the committed review, `uv run python scripts/review_io.py restore data/review/plausibility_review.csv`. Run it to work with the review Phase D used, the frozen Filter 1 input. Skip it only to score the cards afresh.
- **How long it takes.** The first run takes a minute or two, mostly downloading about 130 MB. Later runs take seconds.
- **If it stops,** it prints `SETUP STOPPED:` and what to do.

**Re-running is safe.** Run it again after a pull that changes `requirements.lock` or `src/frontend/package-lock.json`.

**To check without changing anything,** run `uv run scripts/setup.py --check`. The only thing it writes is the frontend's build output, which git ignores. Use it whenever something seems wrong.

*Setup by hand*, below, lists the same steps as separate commands, if you would rather run them one at a time.

---

## 4. Start the backend (terminal 1)

From the repository root:

```
uv run python -m uvicorn src.api.main:app --reload
```

- **Started:** you see `Uvicorn running on http://127.0.0.1:8000` and `Application startup complete.` Leave it running.
- **Check it:** open `http://127.0.0.1:8000/health`. It should show `{"status":"ok","db_exists":true}`.
- **Endpoints:** `http://127.0.0.1:8000/docs` lists every endpoint.
- **Reloading:** `--reload` restarts the server whenever a Python file changes.
- **Stopping:** press Ctrl+C.

`uv run` runs a command inside `.venv` without activating it. It finds `.venv` from the repository root or any folder below it. On Windows it also avoids PowerShell's "running scripts is disabled" block, because no activation script is involved.

---

## 5. Start the frontend (terminal 2)

Open a second terminal at the repository root:

```
cd src/frontend
uv run npm run dev
```

It prints `Local: http://localhost:5173/`. Open exactly that address. `uv run` puts the environment first, so this uses the Node inside `.venv`, whatever else is installed on your computer.

**Use `localhost`, not `127.0.0.1`.** The backend accepts requests only from a page served at `http://localhost:5173`. At `http://127.0.0.1:5173` the page loads, but Screen 3 says "Can't reach the backend at http://127.0.0.1:8000", even though the backend is running.

---

## 6. Check that it is right

1. Click **Plausibility Review**. The header reads `0 of 10 confirmed · 0 on the shortlist · 0 of 3 blind cards done`. *(D49: after the restore, it reads `10 of 10 confirmed · 9 on the shortlist · 3 of 3 blind cards done`, and the cards show the committed answers.)*
2. The section *Blind cards — score these first* holds DMZ Jump Host, Historian and PLC-03 (RTU).
3. Above the cards, *This plant* lists three facts about the plant (D30).
4. Each card shows the asset's role, what it runs, the routine activity that reaches it, its connections, and every step of each path through it, with the asset's own steps in bold.
   - The DMZ Jump Host card shows two paths, P2 and P5. Its own step in each is the first, `T0822 External Remote Services`.
   - On the HMI card, P1's last step reads `HMI · Impact · T0832 Manipulation of View ← this asset`.
5. On the **Dashboard**, choosing a method and pressing Run shows **No decoy locations are confirmed yet**, with a button that opens the Plausibility Review; the graph stays on screen. The backend's own text, `No candidate locations yet: L is empty until the A32 review ...`, is under **Details**. That is expected until the review confirms an asset that passes Filter 1.

**The scripts behave the same way.** `uv run python scripts/run_comparison.py` prints `No candidate set yet. L is empty until the A32 review ...` and exits. `sweep.py` and `structure_check.py` do the same. This is expected until A32 is done.

You are ready to score the three blind cards. That is A32 step 2, and step 1 of *The Filter 1 review* in `README.md`.

---

## 7. The explanation layer: Ollama on Windows, used from the Kali VM (A6, D42, D43)

The Dashboard's *Explain this placement* button asks a small language model, `qwen3:4b-q4_K_M` (the original Qwen3-4B, D43), to explain the proposed placement in plain words. The model runs in Ollama. On your laptop it runs best on Windows, where it can use the RTX 2050; the backend in the Kali VM reaches it over VMware's virtual network.

**Not tested by Claude.** Claude's environment has no Windows, VMware or GPU. Step 7.5's `check` tells you whether the route works before anything counts.

**The order matters (D39 item 8).** The four counted explanations come first, made once with `scripts/explain_counted.py run`. Until they exist, the button shows the template and does not call the model.

**7.1 Install Ollama on Windows.** Ollama needs Windows 10 22H2 or newer and, for the RTX 2050, NVIDIA driver 551.61 or newer (`sources.md` #1057); `nvidia-smi` prints your driver's version. Download the Windows installer from ollama.com and run it; it needs no administrator rights. To install on another drive, run it as `OllamaSetup.exe /DIR="D:\Ollama"`. To keep the models on that drive too, set the user variable `OLLAMA_MODELS`, for example to `D:\ollama-models` (a folder outside the install folder), and restart Ollama before the first pull. Then, in PowerShell:
```
ollama --version
ollama pull qwen3:4b-q4_K_M
```
The pull is about 2.6 GB (#1059). If it stops with `unexpected EOF`, run it again. Pull exactly this tag: plain `qwen3:4b` is a thinking-only model, which cannot switch thinking off (D43).

**7.2 Find the address the VM can reach.** In PowerShell, run `ipconfig`. Under *Ethernet adapter VMware Network Adapter VMnet8*, note the IPv4 address, for example `192.168.80.1`. VMnet8 is VMware's NAT network, which a VM uses by default. If your Kali VM is set to bridged networking instead, use the laptop's own Wi-Fi or Ethernet address.

**7.3 Let Ollama listen on that address.** Ollama listens only on `127.0.0.1` unless told otherwise.
1. Open *Settings → System → About → Advanced system settings → Environment Variables*.
2. Under *User variables*, choose *New*. Name: `OLLAMA_HOST`. Value: your address from 7.2 with the port, for example `192.168.80.1:11434`.
3. Quit Ollama from the system tray, and start it again.

Binding to the VMnet8 address keeps Ollama off your Wi-Fi. The value `0.0.0.0` would also work, but it opens Ollama to every network the laptop joins, and Ollama has no password. Ollama's FAQ shows only `0.0.0.0` (#1054); binding to the VMnet8 address worked on the user's laptop (D43 item 6). Once it is set, Ollama no longer answers on `127.0.0.1`. `ollama` commands in a new PowerShell window reach it through the same variable.

**7.4 Allow it through Windows Firewall.** In PowerShell opened as Administrator:
```
New-NetFirewallRule -DisplayName "Ollama for the Kali VM" -Direction Inbound -Protocol TCP -LocalPort 11434 -Action Allow -InterfaceAlias "VMware Network Adapter VMnet8"
```
If Windows asks whether to allow Ollama through the firewall, click **Allow access**. Do not click Cancel: cancelling creates block rules for Ollama, and block rules override the rule above (#1058). To list any rule that names Ollama, with its action: `Get-NetFirewallApplicationFilter | Where-Object Program -like '*ollama*' | Get-NetFirewallRule`.

**7.5 Point the backend at it, from Kali.** In each Kali terminal that runs the backend or the scripts:
```bash
export IDECOP_OLLAMA_URL=http://192.168.80.1:11434     # your address from 7.2
curl $IDECOP_OLLAMA_URL/api/version                    # prints {"version":"..."}
uv run python scripts/explain_counted.py check
```
`check` prints Ollama's version, the model's quantization (it must be Q4_K_M), whether thinking can be switched off, and a one-word warm-up reply, then READY. It generates no explanation. To keep the address in every new terminal, add the `export` line to `~/.zshrc`, the start-up file of Kali's default shell.

**7.6 The counted run, once.** Push the batch that contains `src/explain/` first, so the prompt and the checks are committed. Then:
```bash
uv run python scripts/explain_counted.py run     # prints how long each explanation took
uv run python scripts/explain_counted.py rate    # clear, partly clear or unclear, for each text
```
Straight after `run`, run `ollama ps` on Windows: its PROCESSOR column shows how the model was split between the graphics card and the processor. Then commit `data/results/explanations.json`, push, and tell Claude, with the `ollama ps` line; D44 records the counts (D43 changed the model first). `run` refuses a second run, and refuses while the explanation code has uncommitted changes. Rate the model's own text, as a reader new to the project would read it, whether or not it passed the checks. *[D44: the counted run was made once, on 25 November 2026. `ollama ps` came too late: each request keeps the model loaded for only 10 minutes, so run `ollama ps` within 10 minutes of `run`. D44 item 6 records the split, seen on a reload by `check`.]*

**7.7 After the counted run.** Start the backend with `IDECOP_OLLAMA_URL` set (terminal 1), run the proposed method on the Dashboard, and click *Explain this placement*. A text the model wrote is marked as checked. Otherwise the panel says why it shows the template.

**Settings.** `IDECOP_EXPLAIN_TIMEOUT` sets the seconds allowed per request (default 300). `IDECOP_EXPLAIN_MODEL` changes the model the backend asks (default `qwen3:4b-q4_K_M`); the counted run always uses `qwen3:4b-q4_K_M`.

**Without the Windows route.** Ollama can also be installed inside the Kali VM (`curl -fsSL https://ollama.com/install.sh | sh`), with no `IDECOP_OLLAMA_URL` needed. The VM has no access to the graphics card, so it runs on the processor and is slower. The counted run records whatever time it takes.

**Checked.** `uv run python scripts/explain_selftest.py` runs the layer's own tests against a stand-in model. It needs no Ollama, and it does not use up the counted run.

---

## 8. Screen 2: the sensitivity sweep (D46)

With the backend and the frontend running (§4, §5), click **Sensitivity Sweep**.
1. Pick a budget. For each of the five declared weightings, the screen shows the latest stored run of each method at that budget.
2. Click **Run the sweep at B = …** once per budget. It asks the backend for 20 runs, the four deterministic methods under the five weightings, as the Dashboard's Run button does, and stores them. Running it again stores new runs, and the screen shows the latest.
3. Read the six charts and the table under them. Random is the mean of its 30 placements (seed 42), computed when the screen asks: a stored random run is a single trial (D17), so the screen never reads one.

**Checked.** `uv run python scripts/screen2_selftest.py` tests the comparison route on a copy of your database, with that copy's runs removed first, so your own runs are untouched.

---

## 9. Plant input: a plant's own data (D55)

With the backend and the frontend running (§4, §5), click **Plant input**. The full rules are in `docs/04-plant-data-input.md`, and the operator's steps in `data/plants/README.md`.
1. Choose a plant, or click **New plant** to copy the template (or **Copy** to copy the open plant). The testbed and the template are read-only.
2. Enter the plant on the **Map**: **Add zone**, select a zone and **Add asset**, then **Connect** and click two assets. The side panel edits whatever you click. The **Checks** list under the graph updates after every change; click a line to go to the problem.
3. Fill in **Plant facts**, then **Draft empty profiles** and **Generate paths**, and edit both.
4. **Build**, then **Load this plant**. The Dashboard, the Sensitivity Sweep and the Plausibility Review now use the plant's database; **Load demo plant (testbed)** returns them to the testbed, the project's built-in demo plant. The build's box then offers **Open Plausibility Review**, the next step. The top bar of every screen says which plant is loaded ("Loaded: …"). Restarting the backend returns it to the testbed, so check that line before scoring a card.
5. The **Files** tab lists every file of the open plant by kind, with where it is on your disk. Tick some or all and **Download selected** (several come as one zip), or use **Show in folder** to open File Explorer at a file, and **Copy path**. Its last part lists the plant's AI runs and can write all or chosen ones to files in the plant's `ai-runs` folder (D56).
6. Review every card in the Plausibility Review, then export it with `uv run python scripts/review_io.py export --db data/plants/<plant>/plant.db --out data/plants/<plant>/review.csv`. A plant's review is never exported into `data/review/`.

**Checked.** `uv run python scripts/plant_input_selftest.py` (96 checks; it needs the testbed's database). `node scripts/plant_input_browser_check.cjs` (35 checks) drives the screen in a browser with both servers running; it needs Playwright for Node, which the setup script does not install.

---

## 10. AI suggestions for a plant: AI profiles (D56)

**What it does.** On the Plausibility Review, **Generate suggestions** asks an AI model to pre-fill every open card of the loaded plant with suggested answers and a reasoning. Every card still needs your action: a suggestion never reaches the optimiser on its own (D26). Either you check it and **Confirm**, or, on a card you can't judge yourself, you press **Accept AI answer**, and the card is then marked as accepted from the AI, not checked by an expert (D57). The model is whatever the active **AI profile** names: a free or paid cloud service, or a model on your own computer. The full design is in `docs/04-ai-suggestions-proposal.md`.

**Read this first if the plant is real.** Generate sends each card's facts (asset names and types, zones, connections, attack paths, the plant facts) to the model's server. On an example plant (a folder whose name starts with `example-`) that needs no care. On any other plant, read the caution in `data/plants/README.md` (*AI suggestions*) before you choose a model; the screen asks you to tick a box on every such run.

**Set up the free recommended model (Groq, `openai/gpt-oss-120b`), once:**
1. Make a free account at `console.groq.com` (no card needed) and create an API key under **API Keys**. Copy it.
2. In the Groq console, open **Settings → Data Controls** and switch on **Zero Data Retention**, so that Groq keeps nothing you send.
3. With the backend and the frontend running (§4, §5), click **AI profiles**. On *GPT-OSS 120B on Groq (free)*, click **Save key**, paste the key into the box at the bottom (its name, `GROQ_API_KEY`, is filled in) and click **Save key**. The key goes into `~/.idecop/secrets.env` (on Windows `C:\Users\<you>\.idecop\secrets.env`), outside the project folder; it is never shown again. *Or* set the environment variable `GROQ_API_KEY` in terminal 1 before starting the backend; the environment is read first.
4. Click **Test**. It first sends a small check with no plant data, then asks the model to answer one sample card from the demo plant (the testbed, which is public in the repository), exactly as Generate would. It should say **Works: the model answered a real card**, and how long the card took. If it says the server refused the answer format, click **Use that format**.
5. Click **Make active**. It runs the same test first (a passing test of the same settings from the last 15 minutes counts), and a profile whose model fails is **not** made active: the card shows each step and what failed. **Make active anyway** is there for a server you know is only down for now. Each profile shows its last test ("Last test passed …: about 4 s a card", or why it failed), and so does the Plausibility Review for the active one.

**Use it:**
1. Load an example plant: **Plant input** → choose `example-90001` → **Build** → **Load this plant**.
2. Open **Plausibility Review**. The AI panel at the top names the active profile. Click **Generate suggestions** and watch the progress line; each card takes a few seconds. **Cancel** stops before the next request (a request already sent is let finish) and keeps what was scored.
3. When the run finishes, each open card shows the AI's answers and a line such as "Suggested by GPT-OSS 120B on Groq (free) · model openai/gpt-oss-120b · 12 Dec 2026, 15:42 IST · run 1". For each card, do one of two things:
   - **You can judge it:** change what you disagree with, write a reason where asked, and **Confirm**. The card counts as confirmed by you.
   - **You can't judge it** (you are not a plant expert, for example): press **Accept AI answer**. The card is confirmed with the AI's four answers, and the AI's reasoning, which names each attack path's Interaction level, is kept as its reason. You need to write nothing. The card then says **Accepted from AI** and **Not checked by an expert**, with the profile, model and run, and the count at the top says how many cards were accepted this way. It works one card at a time; there is no "accept all". The button is off once you change an answer or write a reason, because the card is then your own answer.
   - **Later, to check an accepted card yourself:** change any answer or write your own reason in its box and press **Save change**. The mark goes, and the card counts as confirmed by you. Your reason has to be your own: the AI's text is refused there.
   - The **Dashboard** says, after each run, how many decoy locations on the shortlist were accepted from the AI and which of them the run placed. `scripts/review_io.py export --db … --out …` writes `accepted_from_ai` ("yes") and `accepted_at` for each such card in the plant's `review.csv`.
4. Click **Generate fresh suggestions** at any time for a new run: open cards get the new answers, confirmed cards keep the one they were confirmed against. **Retry cards without a suggestion** asks again only about cards whose answer failed. **Run history** lists every run, and Every run and its answers are saved in the plant's database as each card is answered, so nothing is lost if you close the page. **Export to file** is optional: it writes one run, with the model's raw answers, to `data/plants/<plant>/ai-runs/` (ignored by git), for example to keep with the thesis.

**Good to know.**
- **Free-tier limits.** Groq's free tier limits requests and tokens per minute and per day. When a limit is reached, the backend waits as Groq asks and carries on; a card that still fails shows no suggestion, so press **Retry cards without a suggestion** later. *Likely, not measured:* one run on example-90001's 13 cards uses some tens of thousands of tokens.
- **Other models.** **Add profile** takes any OpenAI-compatible server: its address, the model's name and the *name* of its key. A local server such as Ollama (`http://127.0.0.1:11434/v1`) needs no key and sends nothing off your computer. **Test** tells you, step by step, what works.
- **The testbed** (the demo plant) keeps the suggestions it already has, which are part of the study's record; Generate is switched off there. To try Generate on the testbed's network, copy its workbook under a name that starts with `example-`.
- **On-premises only.** Start the backend with `IDECOP_AI_ONPREM_ONLY=1` and it refuses every profile that is not on-premises. On-premises means this computer, a server you mark on-premises whose address is private (for example `192.168.80.1` or a name that resolves to one), or a host listed in `IDECOP_AI_ONPREM_HOSTS` (comma-separated) where the backend starts. A cloud service marked on-premises by mistake still counts as off-site, and the screen says so.
- **Only this computer's screens.** The backend answers requests addressed to `127.0.0.1` or `localhost` only, and accepts changes only from the app's own page (`http://localhost:5173`), so another web page cannot use it to reach your keys. Scripts and curl are unaffected.
- **Where things are kept.** Profiles: `data/ai/profiles.json` (ignored by git; `IDECOP_AI_PROFILES` names another file). Keys: the environment, then `~/.idecop/secrets.env` (`IDECOP_SECRETS_FILE` names another file). Runs: in the plant's own `plant.db`; a rebuild keeps them.

**Checked.** `uv run python scripts/ai_suggest_selftest.py` (154 checks, the Files tab's and Accept AI answer's included) and `node scripts/ai_suggest_browser_check.cjs` (42 checks, both servers running) use a stand-in model server, so they need no key, no network and no GPU. The browser check puts your profile list back as it was and never writes your own secrets file (it checks the key box only when the backend was started with `IDECOP_SECRETS_FILE` in the temporary folder).

---

## Every session after this

The commands are the same on every operating system.

**Terminal 1:**
```
cd path/to/idecop-ics
uv run python -m uvicorn src.api.main:app --reload
```

**Terminal 2:**
```
cd path/to/idecop-ics/src/frontend
uv run npm run dev
```

Then open `http://localhost:5173`. To stop, press Ctrl+C in each terminal.

---

## Your review data — read this before deleting anything

- **Where your confirmations live.** They live only in `data/deception_placement.db`, which git does not track. Nothing you score reaches GitHub until you export it.
- **Export after every sitting.** `uv run python scripts/review_io.py export` writes `data/review/plausibility_review.csv`. This is a recommendation, not a rule from D26.
  - A mid-review export is safe. On a blind card that is still open, the script leaves the AI's fields blank.
  - `--require-complete` is for the final export only (A32 step 5).
- **Blind answers cannot be redone.** A blind card's first answers are written once and cannot be re-scored blind (D26). If the database is lost before an export, they are gone for good. *D30 restarted the review once, before any AI output existed. It is recorded there, and the first answers are those given on the fresh database.*
- **After pulling D30: delete, don't restore.** A database built before D30 holds answers that D30 discarded. Stop the backend, delete `data/deception_placement.db` and run `uv run scripts/setup.py`. Do not export or restore it. The setup script, the backend, the export and the restore all refuse to carry anything over.
- **When the database must be rebuilt.** That happens when a pull changes `data/schema.sql` or `data/seed.sql`, or when the setup script warns that the database does not match. Do this in order:
  1. Export.
  2. Check that the record will restore: `uv run python scripts/review_io.py check data/review/plausibility_review.csv`. It changes nothing. If it names cards whose facts have changed, stop: D28's rule applies, and a decisions-log entry decides what happens to them.
  3. Stop the backend.
  4. Delete `data/deception_placement.db`.
  5. Run `uv run scripts/setup.py`. It builds a fresh database.
  6. Run `uv run python scripts/review_io.py restore data/review/plausibility_review.csv`. It runs only on a freshly built database.
  7. If you had imported the notebook's suggestions, import them again: `uv run python scripts/import_plausibility_scores.py ai_suggestions.csv`.

---

## Setup by hand

These are the setup script's steps as separate commands, from the repository root.

```
uv venv
uv pip sync requirements.lock
uv run python -c "import sqlite3; c = sqlite3.connect('data/deception_placement.db'); c.executescript(open('data/schema.sql', encoding='utf-8').read()); c.executescript(open('data/seed.sql', encoding='utf-8').read()); c.commit(); print('Database built')"
cd src/frontend
uv run npm ci
```

- **`uv venv`** reads `.python-version` and creates `.venv` with Python 3.14. If a `.venv` already exists, it stops with `A virtual environment already exists at: .venv`; use `uv venv --clear` to replace it.
- **`uv pip sync requirements.lock`** installs exactly the locked packages, checks every checksum, and removes anything else.
- **The database line** prints `Database built`. Run a second time, it stops with `table zones already exists` and changes nothing. `encoding='utf-8'` is needed on Windows; *Notes* explains why.
- **`npm ci`** installs the exact versions in `package-lock.json`.
- **Watch out:** if no `.venv` exists, `uv run` quietly uses your computer's own Python instead.

---

## Without uv

Use this only if uv cannot be installed. First install Python 3.14 yourself from python.org, or with `sudo apt install python3.14` where your system offers it. Then, from the repository root:

**Windows (PowerShell):**
```
py -3.14 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.lock
.venv\Scripts\Activate.ps1
```

**Linux and macOS:**
```
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
source .venv/bin/activate
```

- pip checks the same checksums as uv.
- After activating, build the database and install the frontend's packages as in *Setup by hand*, and use every command in this guide without the `uv run` prefix. Each new terminal needs the activation line again.
- If PowerShell says `running scripts is disabled on this system`, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, answering `Y` if asked, and reopen PowerShell.

---

## Troubleshooting

| What you see | Why | Fix |
|---|---|---|
| `uv` is not recognised, or `SETUP STOPPED: uv was not found` | uv is not installed, or the terminal was opened before the install | Install uv (step 1), then open a new terminal |
| `WARNING  The database does not match the current data/schema.sql and data/seed.sql` | The database was built from older files, or read in the wrong encoding | Follow *Your review data*: export, rebuild, restore |
| `SETUP STOPPED: The packages in .venv do not match requirements.lock` (in `--check` mode) | Something changed `.venv`, or a pull changed the lock | Run `uv run scripts/setup.py` without `--check` |
| `uv` cannot download Python | No internet, or a network that blocks the download | Install Python 3.14 yourself; uv then uses it |
| `Hash mismatch` from uv or pip | A download does not match the checksum recorded in the lock | Do not work around it. Delete `.venv` and run the setup script again. If it repeats, stop and report it: the check exists to catch corrupted or substituted packages |
| `uv run python --version` is not 3.14, or `No module named uvicorn` | `uv run` found no `.venv` and used your computer's own Python | Run the setup script from the repository root |
| Screen 3: "Can't reach the backend at http://127.0.0.1:8000" | Either the backend is not running, or the page is open at `127.0.0.1:5173` or on a port other than 5173 | Start the backend (step 4). Open `http://localhost:5173` |
| `Port 5173 is in use, trying another one...`, then `Local: http://localhost:5174/` | A dev server is already running. The backend accepts only port 5173 | Stop the other one with Ctrl+C in its terminal, then run `uv run npm run dev` again |
| `/health` shows `"db_exists":false`, or a screen shows `Database not found at ...` | No database in this folder | Run the setup script from the repository root |
| HTTP 500 on Confirm or Run, after a pull | The database was built from an older `schema.sql`, whose constraints SQLite does not update | Rebuild, following *Your review data* |
| Screen 3: "This database was built before D30 …" | The database predates D30's operating profile | Stop the backend, delete `data/deception_placement.db`, run `uv run scripts/setup.py`. Do not export or restore it |
| `npm ci`: `1 high severity vulnerability` | On 13 October 2026, npm's audit flagged `source-map-js`, which the build tools use (vite → postcss). A crafted source map can stall the dev build. It does not touch the API or your data | Ignore it for local use. `npm audit fix` rewrites `package-lock.json`, a tracked file, so make that change only as its own deliberate commit |
| Without uv: `No matching distribution found` | The virtual environment was made with a Python the lock does not cover, such as 3.11 or 3.15 | Delete `.venv` and make it again with `py -3.13` or `python3.13` |
| Odd `database is locked` or file errors | *A precaution, not reproduced here:* sync tools such as OneDrive can lock files inside a synced folder | Keep the clone outside OneDrive, Dropbox or similar folders |
| `explain_counted.py check`: `Cannot reach Ollama at …` | Ollama is not running, was not restarted after `OLLAMA_HOST` was set, is blocked by the firewall, or the address is wrong | Restart Ollama from the tray. Check the address with `ipconfig` and the rule of §7.4, then `curl $IDECOP_OLLAMA_URL/api/version` from Kali |
| `PROBLEM: qwen3:4b-q4_K_M is …, not the declared Q4_K_M` | A different build of the model was pulled | `ollama pull qwen3:4b-q4_K_M` again, then run `check` |
| `PROBLEM: … cannot switch thinking off (its thinking values are [True])` | The tag points to a thinking-only model, as plain `qwen3:4b` does (D43) | The counted run uses `qwen3:4b-q4_K_M`: `ollama pull qwen3:4b-q4_K_M`, then run `check` |
| `PROBLEM: Thinking output appeared …` | The model cannot switch thinking off, or the Ollama version is too old | Check that the model is `qwen3:4b-q4_K_M`; otherwise update Ollama. Then run `check` |
| Kali cannot reach Ollama although `OLLAMA_HOST` and §7.4's rule are set | A block rule for Ollama, created when a firewall prompt was cancelled, overrides the allow rule (#1058) | List the rules as in §7.4, then, in PowerShell opened as Administrator, `Disable-NetFirewallRule -Name <the rule's Name>` |
| AI profiles: **Test** says `GROQ_API_KEY not found` | The key was saved under another name, or set in a terminal other than the backend's | Save it again with **Save key**, or set it in terminal 1 and restart the backend |
| AI profiles: **Make active** says "Not made active: the test failed", with "nothing is answering" | The model server is not running, for a local model usually Ollama or LM Studio not started, or the address or port is wrong | Start the server (Ollama: open it from the Start menu, or `ollama serve`), check the address, then press **Make active** again |
| AI profiles: the test fails at "a sample card": "no usable answer" | The server answers but the model cannot produce a card's answer: too small a model, or a local server whose context length is too short for the prompt (a "may be cutting the prompt short" line says so) | Use a larger model, or raise the server's context length in its own settings, then **Test** again |
| AI profiles: **Test** says the server refused the key | The key was copied incompletely, or was deleted in the provider's console | Make a new key and save it again; the old line is replaced |
| Plausibility Review: cards without a suggestion after a run, with "rate limit" in **Run history → Cards** | The free tier's per-minute or per-day limit was reached | Wait, then **Retry cards without a suggestion** |
| Plausibility Review: "the answer was cut off at 3000 tokens" | A card on many attack paths needs a longer answer | **AI profiles → Edit → Advanced settings**: raise **Answer length**, then retry |
| Each explanation takes minutes | The model runs on the processor: the graphics card is busy or too small | Close other programs that use the graphics card. The counted run records the time as it is. On a laptop whose graphics card also draws the screen, part of the model may run on the processor anyway (D43 item 7) |

---

## Notes — why some commands look the way they do

- **Why a setup script.** One command runs every step in the right order and checks the result, so nothing is mistyped or skipped.
  - It changes only `.venv`, the frontend's packages, and a database that does not exist yet.
  - It runs only when you run it. Nothing changes the environment behind your back.
  - It uses only Python's standard library. `python scripts/setup.py` works too, as long as uv is on PATH.
- **How the script spots an outdated database.** It builds a fresh copy in memory from `schema.sql` and `seed.sql`, and compares the seeded tables with the database on disk.
  - It ignores your confirmations, and the scores the code writes back into `assets`.
  - So a database built before a seed change, or one read in the wrong encoding, is caught without any number written into the script.
- **Why a lock file.** `requirements.txt` sets only minimum versions, so an unpinned install takes whatever is newest that day. On 13 October 2026 the same file installed NetworkX 3.4.2 on Python 3.10, 3.6.1 on 3.11 and 3.7 on 3.13. The centrality code runs on NetworkX. The lock fixes every version, and D29 records when it may change.
- **Why checksums.** The lock also records each file's SHA-256 checksum. uv and pip refuse a download that does not match, so the environment cannot silently change underneath the evaluation.
- **Where Node comes from.** Node is installed by the `nodejs-wheel` package from PyPI (#391).
  - Its own description calls it an unofficial build of Node.js. It is published by one maintainer, not by the Node.js project.
  - The user chose this on 14 October 2026 so that one environment holds everything (D29).
  - Node runs only the screens, not the evaluation.
  - To use the official installer from nodejs.org instead, remove the `nodejs-wheel` line from `requirements.txt` and regenerate the lock. That is an environment change, so D29's rule applies.
- **`npm ci` rather than `npm install`.** `npm ci` installs exactly what `package-lock.json` records and never rewrites that file.
- **`encoding='utf-8'` when building the database.** `seed.sql` contains a few characters outside plain ASCII, such as "—" and "→".
  - Without naming the encoding, Python reads the file in the computer's default encoding, which on Windows is often not UTF-8.
  - **What a non-UTF-8 read did.** This was tested by reading the files as cp1252, a common Windows default. Three kinds of value were stored garbled: the Purdue level of the Attacker and of two zones ("—" became "â€”"), and two conduit descriptions.
  - **What it changed in the numbers.** The garbled Purdue level gave the Attacker a placeholder SL of 0.5 instead of 0.3. The comparison and the sweep printed identical output, because the Attacker is never a candidate or a path target. Only the superseded pre-D20 section of `structure_check.py` printed different numbers.
  - **No recorded result is affected.** The recorded results were produced in Claude's sessions, on Linux, which reads the files as UTF-8. The README's command lacked the encoding until 13 October 2026.
- **`.venv/` in `.gitignore`.** uv, and Python 3.14's own `venv`, write a `.gitignore` inside each new environment, so git ignores it. Python 3.12 and earlier do not, so the repository's `.gitignore` lists `.venv/` too.

## Keeping this guide true

- `README.md`'s *Running it* section is the short form of this guide. Change both in the same commit.
- **The lock changes only under D29's rule:**
  - by a decisions-log entry that states the effect;
  - never between the freeze before Phase D and the end of Phase D.

  The command that regenerates it is at the top of `requirements.lock`. After regenerating, run the setup script and step 6 again, and compare the output. *(D33 retired the legacy reproduction from the current tree.)*
- **If the code starts writing another column of a seeded table,** add it to `COMPUTED_COLUMNS` in `scripts/setup.py`. Otherwise the script reports a mismatch that isn't there.
- After any change to `requirements.lock`, `src/frontend/package.json` or `data/seed.sql`, run the setup script and step 6 again, and update the expected text here if it moved.
