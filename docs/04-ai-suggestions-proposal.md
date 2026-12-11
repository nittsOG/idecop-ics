# AI suggestions for every plant, with model profiles — proposal

**Status: proposed, 11 December 2026. Nothing here is built.** Written at the user's request (thread "Design AI suggestions with model profiles", 18:10 UTC): a Generate button in the browser that makes Screen 3's AI suggestions for whatever plant is loaded, saves them, and can be pressed again; AI model profiles that can be added, edited, deleted and switched, each pointing at a paid API, a free API or a local model, the user's choice; and Screen 3 showing the active profile and which profile, model and time produced each card's suggestion. Branch `plant-input`; the user merges. If approved, it is recorded as a new decision, **D56**, before any code (§9 lists what D56 changes).

Confidence markers: **verified** (read in the code or in the primary page, `sources.md` #1106–#1117), **likely** (reasoned, not tested), **unconfirmed**.

---

## 0. In one page

**The idea in plain words.** Screen 3 asks four questions about each asset (could a decoy exist here, would the attacker meet it, would it tell us something, would touching it mean malice). Today an AI gives a first answer to each card only on the demo plant, because those answers were made once on Colab and copied in by a script. The proposal moves that step into the application: the backend sends each card's facts to whichever model the active profile names, checks the answer against the rubric's rules, and saves it on the card. The person still confirms every card, as now.

**The one thing that makes this cheap and safe.** The prompt, the answer format and the rubric rules already live in `src/plausibility/prompt.py`, and its scoring loop `run()` takes any function `generate(messages) → text` (`prompt.py:346`, verified). The Colab notebook is just one such function. So the new code only has to supply other `generate` functions, one per kind of connection. The prompt and the checks every model passes through are the frozen ones, unchanged, and every model fills the same card fields in the same way.

**Architecture.**

```
Browser (Screen 3, AI profiles screen)
   │  localhost only; never sees an API key
   ▼
FastAPI backend (src/api/main.py)  ──  new module src/ai_suggest/
   │   profiles.py   read/write the profile list; look up keys by name
   │   adapters/     openai_compatible.py  (Ollama, LM Studio, vLLM, llama.cpp,
   │                                         OpenAI, OpenRouter, Gemini, Groq, ...)
   │                 manual.py              (Colab or an air-gapped machine: job file out,
   │                                         answers file in)
   │   runner.py     one run = every open card; calls the frozen run() per asset
   │   store.py      history tables in the loaded plant's database
   ▼
Model server (local, on-premises, or cloud)  — chosen by the active profile
```

**What you decide (§10).** Eight choices, each with a recommendation. The ones that matter most: whether a cloud profile may be used on plant data (recommended: yes, with a warning and a tick-box every run, plus an on-premises-only switch for a real deployment); that the demo plant keeps its Colab answers and refuses Generate (recommended); and whether you review example-90001 by hand first and press Generate after (recommended, because it then gives a blind comparison on all 13 cards).

**Effort.** About **2.5 weekend-units** of build work (range 2 to 3.5; *likely*), including tests, an independent review and the documents. On plant-input's record (four weekend-units built in a day), that is one to two days of thread work. Your own time: about 15 minutes of decisions, 20–40 minutes to set up a first profile and press Test, then the Screen 3 review you already owe. It fits inside plant-input's window (ends Friday 18 December) and leaves the 19–29 December stretch for the thesis before the guide's review on 30 December.

---

## 1. What exists today (verified in the code, `plant-input` at 34967ca)

- **Where suggestions come from.** `notebooks/plausibility_scoring.ipynb` clones the repository on Colab, builds the testbed database, loads Qwen3-14B in 4-bit, and calls `pp.run(contexts, generate, MODEL_TAG, COMMIT, GENERATED_AT)`. It writes `ai_suggestions.csv` and `ai_raw_outputs.jsonl`, which `scripts/import_plausibility_scores.py` copies into the testbed database's `ai_suggested_*`, `ai_reasoning` and `ai_model` columns. The import has no `--db` option, so a plant built through the Plant input screen gets no suggestions (D55's addition of 11 December).
- **What a model is shown.** `messages(ctx)`: the frozen `SYSTEM_PROMPT` (the task, the four levels, Table 1 of #40, eight rules, the JSON shape) and `user_prompt(ctx)`, built from `asset_context()`: plant facts, the asset and its profile, its connections, and every attack path through it. The same `asset_context()` builds each card, so the reviewer and the model see the same facts (D30). Nothing in the prompt is testbed-specific; it works for any plant.
- **How an answer is checked.** `parse_output()` strips any `<think>` block and code fences and reads the JSON; `derive()` applies the rubric's rules in code (an off-path asset's Interaction is No; the weakest path decides; everything after the first No is blank) and writes one reasoning line per criterion; `check_sequence()` refuses an impossible card. An answer that fails gets one retry with the reason; if it fails again the card gets no suggestion and the reviewer scores it with a reason (route B for that card).
- **The safeguards (D26).** An unconfirmed suggestion never reaches the optimiser. A suggestion already on a confirmed card is never changed or cleared. A reason is required on a card with no suggestion, after changing an AI answer, and for any Mostly No or No. Plants have no blind cards (`blind_first` = 0, D55).
- **One gap the new code must handle.** In `run()`, the call `text = generate(convo)` (`prompt.py:364`) sits outside the `try` that catches bad answers (`:369`). A network error from a model server would therefore stop the whole run, not just one card. The notebook never met this because its model was in memory; a remote model will. §5.3 handles it without changing the frozen file.

---

## 2. What a model profile is

**In plain words.** A profile is a named recipe for reaching one model: which kind of connection, the server's address, the model's name, the name of the key to use (never the key itself), and a few settings. You can keep several and switch between them; one is active at a time.

**Where profiles live.** `data/ai/profiles.json` on your machine, ignored by git, edited through a new **AI profiles** screen (or by hand). A committed `data/ai/profiles.example.json` holds the examples below, each switched off until set up. Profiles hold no secrets, but a base URL can name an internal server, which is why the live file is not committed.

**The fields.**

| Field | Meaning | Example |
|---|---|---|
| `id` | short name, unique | `openrouter-free` |
| `label` | what Screen 3 shows | `Qwen3 via OpenRouter (free)` |
| `adapter` | how to talk to it: `openai_compatible` or `manual` (§4) | `openai_compatible` |
| `base_url` | server address, up to `/v1` | `https://openrouter.ai/api/v1` |
| `model` | the server's model name | from the provider's model list |
| `api_key_env` | **name** of the key, looked up in §3's order; empty for a local server | `OPENROUTER_API_KEY` |
| `cost` | your own label, shown on screen: `free`, `paid` or `local` | `free` |
| `on_premises` | `true` if the server is inside your perimeter. Worked out from the address (127.0.0.1, `localhost`, `::1` are on-premises); set it by hand for a LAN server | `false` |
| `structured_output` | `json_schema` (the server must follow the answer's shape), `json_object` (valid JSON only) or `prompt_only` (the prompt alone, as on Colab) | `json_schema` |
| `temperature` | `0` by default (D26 used greedy decoding); `null` sends none, which some models require (§4) | `0` |
| `seed` | sent where the server supports it; `null` sends none | `20261211` |
| `max_tokens` | answer length limit; the notebook used 900 | `900` |
| `timeout_s` | per request | `120` |
| `extra_body` | anything provider-specific, passed through as is | see below |

**Three examples** (model names illustrative: take them from the provider's or server's own list).

```json
{
  "active": "ollama-local",
  "profiles": [
    {
      "id": "ollama-local", "label": "Qwen3 4B on this laptop (Ollama)",
      "adapter": "openai_compatible", "base_url": "http://127.0.0.1:11434/v1",
      "model": "qwen3:4b-q4_K_M", "api_key_env": "", "cost": "local",
      "structured_output": "json_schema", "temperature": 0, "seed": 20261211,
      "max_tokens": 900, "timeout_s": 300,
      "extra_body": {"reasoning_effort": "none"}
    },
    {
      "id": "openrouter-free", "label": "Qwen3 via OpenRouter (free)",
      "adapter": "openai_compatible", "base_url": "https://openrouter.ai/api/v1",
      "model": "<a :free model that lists structured_outputs>", "api_key_env": "OPENROUTER_API_KEY",
      "cost": "free", "structured_output": "json_schema", "temperature": 0, "seed": 20261211,
      "max_tokens": 900, "timeout_s": 120,
      "extra_body": {"provider": {"require_parameters": true, "zdr": true}}
    },
    {
      "id": "colab-qwen3-14b", "label": "Qwen3 14B on Colab (job file)",
      "adapter": "manual", "model": "Qwen/Qwen3-14B", "cost": "free",
      "structured_output": "prompt_only", "temperature": 0, "max_tokens": 900
    }
  ]
}
```

A paid API looks the same as the free one with another `base_url`, `model` and key name, for example OpenAI (`https://api.openai.com/v1`, `OPENAI_API_KEY`) or Gemini (`https://generativelanguage.googleapis.com/v1beta/openai/`, `GEMINI_API_KEY`). An Ollama server on the Windows host used from the Kali VM (setup guide §7) is `http://192.168.80.1:11434/v1` with `on_premises: true`.

**On the screen.** List, add, edit, duplicate, delete, make active, and **Test**: one small request that reports, in plain words, whether the server answers, whether the key was found and accepted, whether the model exists, and whether the server accepts the chosen `structured_output` (if not, it offers the next one down). Deleting a profile never breaks history, because each run stores a copy of the profile it used (§6).

---

## 3. API keys: how they are kept safe

**In plain words.** The key stays on your machine, outside the project folder, and only the backend reads it, only at the moment it calls the model. The browser, the database, the profile file, the logs and git never hold it.

1. **Lookup order**, each time a request is made (so adding a key needs no restart): the process environment first, then a secrets file, `~/.idecop/secrets.env` (on Windows `C:\Users\<you>\.idecop\secrets.env`; another path through `IDECOP_SECRETS_FILE`). It holds lines like `OPENROUTER_API_KEY=...`. It sits outside the repository, so it cannot be committed or zipped with the project.
2. **The profile holds only the key's name.** The screen shows "key found (environment)", "key found (secrets file)" or "key missing", never the value.
3. **Optional write-only box** (choice 3 in §10): paste a key on the AI profiles screen, and the backend appends it to the secrets file. No endpoint ever returns a key.
4. **Nothing stores or prints it.** Errors and logs show the server's host, the model, the HTTP status and the server's message with any key-like text masked. Raw outputs are stored without request headers.
5. **No new package.** `requirements.lock` is frozen in both manifests, so the adapters use Python's standard library (`urllib`), as `src/explain/ollama.py` already does. That is also why the OS keychain library `keyring` is not proposed: adding it would change the frozen lock.
6. **The backend only listens on this machine** (uvicorn's default, `127.0.0.1:8000`, setup guide §4). The AI endpoints add nothing reachable from outside.

---

## 4. How the backend talks to a model

**`openai_compatible`, one adapter for nearly everything.** It sends `POST {base_url}/chat/completions` with `Authorization: Bearer <key>` (when there is one), the two messages from the frozen `messages(ctx)`, and the profile's settings; it reads `choices[0].message.content`. The servers below all accept that request (each **verified** in its own documentation unless marked):

| Server | Kind | Notes from its docs |
|---|---|---|
| Ollama | local | `http://localhost:11434/v1`; a key is required by clients but ignored; `seed`, `temperature` and `response_format` supported; `reasoning_effort: "none"` turns thinking off (#1106, #1107). Its cloud has no structured outputs (#1107). |
| LM Studio | local | `http://localhost:1234/v1` in its examples; `response_format` with `json_schema`, enforced by llama.cpp grammars for GGUF models; "not all models are capable of structured output, particularly LLMs below 7B parameters" (#1112). |
| vLLM | local or server | structured outputs "supported by default in the OpenAI-Compatible Server" (#1113). |
| OpenAI | paid | `response_format: {type: "json_schema", json_schema: {name, schema, strict: true}}`; JSON mode is valid JSON without the schema; refusals are reported separately (#1108). |
| OpenRouter | free and paid models | same `response_format`; support is per model and endpoint; `provider.require_parameters: true` routes only to endpoints that support it; `provider.zdr: true` routes only to zero-retention endpoints; the training opt-out has separate settings for free and paid models (#1109, #1110). |
| Gemini | free tier and paid | `https://generativelanguage.googleapis.com/v1beta/openai/`, "still in beta"; structured output shown through the OpenAI library (`json_schema` by that name: *unconfirmed*) (#1114). |
| Claude | paid | `https://api.anthropic.com/v1/` accepts only `json_schema` with `strict: true`; `seed` ignored; on newer models any `temperature` below 1 is an error, so `temperature: null`; Anthropic calls the layer "not considered a long-term or production-ready solution" (#1116). A native adapter is an optional extra (§8). |
| Groq, Together, llama.cpp `server` and others | various | OpenAI-compatible by their own description; *unconfirmed* here, checked by Test before use. |

**`manual`, for Colab or a machine with no connection.** Colab cannot serve as a live model server for the browser: its FAQ disallows, on free and paid runtimes, "web service offerings not related to interactive compute with Colab" and "connecting to remote proxies", and on free runtimes "bypassing the notebook UI to interact primarily via a web UI" (#1117, verified). So Colab stays a two-step route, kept as short as possible:
1. Generate on a `manual` profile writes a **job file**: for each open card, the exact messages, the context hash, the plant's name and the profile's settings. You download it from Screen 3.
2. A new notebook, `notebooks/ai_suggestions_job.ipynb` (the testbed's notebook is left as it is), reads the job file, loads the model as the old notebook does, calls the same frozen `run()`, and writes an answers file.
3. You upload the answers file in Screen 3. It goes through exactly the checks and saving of §5–§6.

The same route serves a plant whose data must not touch any network: carry the job file to an isolated machine with a model and back. (Colab's FAQ also lists using several accounts to get around its limits as disallowed, #1117.)

**Native adapters only if needed.** A native Ollama adapter (its own `/api/chat` with `format` and `think`) and a native Claude adapter are optional extras, to be built only if you choose such a profile and the compatible route falls short.

---

## 5. The input and output contract: every model fills the same card fields

### 5.1 Input (the same for every profile)

The frozen `messages(ctx)` for each card that has no confirmed answer, built from the loaded plant's database. Nothing is added to the prompt text. The only thing a profile adds is the **answer schema** when its `structured_output` is `json_schema`: a JSON Schema written in the new module that matches the frozen `OUTPUT_SHAPE` exactly (levels as `Yes | Mostly Yes | Mostly No | No`, pattern as `Sweep | Seek | Neither`, one reason per criterion, the last two criteria allowed to be `null`, the interaction list allowed to be empty, no extra fields). The server then can only produce that shape. `prompt_only` keeps the notebook's way, for comparability with the testbed run.

### 5.2 Output (the same for every profile)

Whatever the server returns goes through the frozen `parse_output()` → `derive()` → `check_sequence()`. Their result is what reaches a card: the four levels in the stored form, one reasoning line per criterion in `derive()`'s fixed wording, and the notes on any rule the code applied. So a 4B local model, a free cloud model and a paid one produce cards that look the same and obey the same rules; only the judgement differs.

### 5.3 Retries and failures

| What went wrong | What happens |
|---|---|
| Answer unreadable, wrong shape, or breaks the rubric | The frozen `run()`'s one retry, with the reason. Still bad: no suggestion on that card ("No AI suggestion — needs your answer"), the reason kept in the run's record. |
| Answer cut off (`finish_reason: length`) or a refusal | Treated as an unreadable answer, with a plain reason ("the answer was cut off; raise max_tokens"). |
| Timeout, connection error, HTTP 429 or 5xx | The adapter tries again up to three times, waiting 2, 4 and 8 seconds or the server's `Retry-After` (at most 60 s). These tries are not counted as answer attempts. |
| Still failing, or HTTP 400, 401, 403, 404 | Because of §1's gap, the runner calls the frozen `run()` one card at a time and catches the error around it. The card gets no suggestion with the reason. A key refused (401/403), an unknown model (404) or a refused setting (400) stops the whole run after the first card, with a plain message, so a bad profile does not burn through every card. |
| Thinking text | Removed by `parse_output()`; a profile can also switch thinking off through `extra_body`. |

Progress messages say only "scored" or "no usable answer" per card, never the answer, as `run()` already does.

---

## 6. Generate, save, and press again

**In plain words.** Generate runs in the background while Screen 3 shows progress. When it finishes, the open cards show the new answers. Every run is kept, so you can see what each model said and when. Pressing Generate again makes a fresh run; it never touches a card you have already confirmed.

**Screen 3 additions.** A panel at the top: "AI profile: *Qwen3 via OpenRouter (free)* · cloud · free" with a link to the AI profiles screen; **Generate suggestions** (for every card not yet confirmed) and **Retry cards without a suggestion**; a progress line ("7 of 13 cards…", **Cancel**); and **Run history** (each run's time, profile, model, how many cards it scored and failed). Each card's AI box gains one line: "Suggested by *Qwen3 via OpenRouter (free)* · model `…` · 12 Dec 2026, 15:42 IST · run 3".

**Endpoints (new, in `src/api/main.py`).** `GET/POST/PUT/DELETE /ai/profiles`, `POST /ai/profiles/{id}/activate`, `POST /ai/profiles/{id}/test`, `POST /ai/secrets` (write-only, if chosen); `POST /ai/runs` (starts a run, answers at once with its number), `GET /ai/runs`, `GET /ai/runs/{id}` (progress), `POST /ai/runs/{id}/cancel`, and for `manual` profiles `GET /ai/runs/{id}/job` and `POST /ai/runs/{id}/answers`. `GET /candidates` gains the per-card source line. One run at a time per database; switching plants during a run is allowed, and the run keeps writing to its own database.

**Where results are saved.** In the loaded plant's own database (`data/plants/<plant>/plant.db`), so they survive restarts and stay with the plant:
- `ai_runs`: one row per run, with its time, status, a copy of the profile (no key; where the key came from), the model name the server reported, the SHA-256 of the system prompt and of the answer schema, the repository commit, counts, and whether a cloud warning was accepted.
- `ai_run_items`: one row per card per run: context hash, levels, reasoning, notes, attempts, the raw output, time taken and token counts where the server reports them.
- `ai_card_source`: which run's answer each card currently shows.

`data/schema.sql` is frozen, so these tables are defined in the new module and created only when a plant first uses Generate (`CREATE TABLE IF NOT EXISTS`). The frozen `ai_model` column keeps its meaning, "model id and revision behind the suggestion", and now reads like `qwen/… via openrouter-free (run 3)`.

**The rules for applying a run** (D26's import rules, carried over):
1. A card already confirmed keeps the suggestion it was confirmed against; a newer answer is kept in the history only, and the card says "a newer AI answer exists (not applied: you confirmed this card)".
2. A confirmed card that has no suggestion (you scored it by hand) gets the AI's answer filled in beside yours, as the import does today, which records what the AI would have said without changing your answers.
3. A card whose facts changed while the run was going (its context hash differs) gets nothing from that run.
4. An open card the run could not score is left with no suggestion, so an old answer cannot pre-fill it.

**Rebuilds.** `carry_review()` (`src/plant_input/build.py:140`) already copies each card's AI columns to the new database when its facts are unchanged. It would also copy the three history tables, so a rebuild keeps the record.

**Export.** `GET /ai/runs/{id}/export` writes the run as `data/plants/<plant>/ai-runs/run-<n>.jsonl`. For a real plant this folder is ignored by git like everything else in its folder; for an `example-*` plant you can commit it as the thesis's record.

---

## 7. Plant data leaving the machine

`04-deployment-requirements.md` §6 says a plant's inputs are "a target map" and that "no cloud service touches any of it, including the plausibility-assist step, which must move on-premises or be done manually". The brief (§8) prefers a local open model with "no paid API dependency in the core project". The proposal keeps both as the deployment rule and lets the prototype offer the choice you asked for:

- **Every profile shows where the data goes.** A profile that is not on-premises carries a "sends data off this machine" badge.
- **A warning before a cloud run.** Generate with such a profile on a plant shows what is sent (asset names and types, zones, connections, attack paths, plant facts) and to which host, and needs a tick each run; the tick is recorded in `ai_runs`. A free tier may use what you send: Gemini's terms for unpaid services say Google uses submitted content to improve its products, that "human reviewers may read, annotate, and process your API input and output", and "Do not submit sensitive, confidential, or personal information to the Unpaid Services" (#1115). So free cloud tiers suit the demo and example plants, not a real one.
- **An on-premises-only switch.** `IDECOP_AI_ONPREM_ONLY=1` makes the backend refuse every profile that is not on-premises. A deployment that follows §6 sets it; §6 would say so.
- **No paid dependency.** Nothing requires a paid service: a local server or the `manual` route always works, and Screen 3 works with no AI at all, as now.

---

## 8. Reproducibility next to the frozen files

**What does not change (verified against both manifests).** No file in `data/freeze/manifest.json` or `data/freeze/tuning-manifest.json` is edited: `data/schema.sql`, `data/seed.sql`, `data/review/plausibility_review.csv`, `src/plausibility/__init__.py` and `prompt.py` (imported and called, never edited), `src/explain/ollama.py`, `requirements.lock`, and every study and Phase D file. Phase D's and the tuning study's results stand and nothing is re-run. `scripts/tuning_freeze.py check` passes after every commit, and the new self-test asserts it.

**The demo plant keeps its answers.** Generate is refused on the testbed database, with a plain message: its suggestions are the study's record. All ten testbed cards are confirmed; the three blind cards' agreement and the acceptance counts in the thesis rest on those Qwen3-14B answers (A32, D30; D31 records 7 of 12 blind answers agreeing), and D26's rule forbids changing a suggestion on a confirmed card anyway. The testbed database gets none of the new tables. On Screen 3 the demo plant's cards say "Suggested by Qwen3-14B on Colab (imported, before profiles)", read from the existing `ai_model` text. A copy of the testbed workbook built as a plant is a plant like any other and can use Generate.

**If you later want to compare models on the testbed**, that would be a side check on a copy, labelled outside the study like the Colab side check of 2 December, and never written back to the testbed database. Not proposed now.

**What a new run can and cannot promise.** Each run stores everything needed to show exactly what was asked, of which model, with which settings, and what came back. It cannot promise the same answer next time: a cloud model can change behind the same name, and even a local model on a GPU is not guaranteed bit-identical (the notebook already says so). A local model with a pinned tag, temperature 0 and a seed comes closest. The thesis states this as a limitation.

**What the thesis may claim.** The assist works with any model reachable through one of the two adapters, under the same prompt and checks. The testbed's agreement figures are Qwen3-14B's only. Any other model's answers on an example plant are a demonstration outside the study, reported with their run record; if you review example-90001 by hand first (choice 6), the run that follows gives a blind comparison on its 13 cards, more than the testbed's three.

---

## 9. Decisions this would change (needs D56)

| Decision or text | What it says now | What would change |
|---|---|---|
| **D12**, `02-ai-role.md` §1 and §7 | The assist is "a disconnected one-time batch step, not part of the live system", on Colab with Qwen3 14B; "never called after" `/optimize`; "a pre-processing step during testbed setup" | For plants, the running system calls it on demand, with any profile. It still never touches a placement: it writes only the AI columns and history, and only a person's confirmation changes L. The testbed's record (Colab, Qwen3-14B) is unchanged. |
| **D13**, with D26's list of writers | `/api` is the only module that writes to the database; four offline steps also write, among them the notebook import | AI suggestions for plants are written through `/api`, which fits D13 better than the import did. The import stays for the testbed's record. |
| **D6**, brief §8 | Local open model preferred; "no paid API dependency in the core project" | Kept: paid services become an option, never a dependency. D56 says so explicitly. |
| `04-deployment-requirements.md` §6 | No cloud service touches the plant's data; the assist "must move on-premises or be done manually" | Kept as the deployment rule, now enforced by `IDECOP_AI_ONPREM_ONLY`; the prototype allows a cloud profile by the user's choice, with a recorded warning (§7). |
| **D26** | Safeguards: no unreviewed answer reaches the optimiser; a confirmed card's suggestion never changes; reasons; blind cards | **Unchanged**, carried into the new code (§6's rules). |
| **D30** | Context hash ties an answer to the facts it was made from | **Unchanged**, reused per card per run. |
| **D42, D43** | The explanation layer's declared model, `qwen3:4b-q4_K_M` | **Unchanged.** Profiles cover suggestions only (choice 8). |
| **D55** | Plants have no blind cards; AI suggestions for plants offered (Colab plus `--db` import), not built | Blind cards: unchanged. The offered route is replaced by this one. |
| D29, D50 | Pinned environment | **Unchanged**: no new package. |

---

## 10. Your choices

| # | Choice | Options | Recommended, and why |
|---|---|---|---|
| 1 | Build this design | as proposed · with changes · not now | **As proposed**: it reuses the frozen prompt and checks, so every model is held to the same rules. |
| 2 | Adapters at first | OpenAI-compatible + manual (Colab) · OpenAI-compatible only · also native Claude or Ollama | **OpenAI-compatible + manual**: covers local, free and paid servers and keeps Colab usable; native ones only if a profile needs them (+0.15–0.2 weekend-unit each). |
| 3 | Where keys live | environment + secrets file outside the repo, with a write-only box on screen · the same without the box · environment only | **With the box**: on Windows, setting environment variables is fiddly; the key still never leaves the secrets file. |
| 4 | Cloud profiles on plant data | allowed with a warning tick each run, plus the on-premises switch · only on `example-*` plants · never | **Allowed with the tick**: it is your choice, as you asked, and the switch keeps §6 enforceable for a real deployment. |
| 5 | The demo plant (testbed) | keep its Colab answers, Generate refused · allow new runs into history only | **Keep and refuse**: its answers are the study's record and its cards are all confirmed. |
| 6 | Order for example-90001 | review by hand now, Generate after · wait for Generate, then review with suggestions | **By hand first**: the review does not wait for the build, and the AI's answers then appear beside yours on all 13 cards, a blind comparison for the thesis. |
| 7 | Which profiles you set up first | your call: local (Ollama or LM Studio), a free key (OpenRouter, Gemini), a paid key, Colab | Two: one **free cloud** profile for the example plants, and the **Colab** job route for Qwen3-14B, the testbed's model. You said earlier you would rather not run the local model; the local profile ships in the examples, switched off. |
| 8 | Scope | AI suggestions only · also the Explain button | **Suggestions only**: the explanation's model is declared and frozen (D43, `src/explain/ollama.py`), and its counted run is done. |

---

## 11. Effort and plan

| Part | Weekend-units |
|---|---|
| Profiles file, key lookup, validation, the profile endpoints and Test | 0.3 |
| OpenAI-compatible adapter: structured output modes, transport retries, error messages, tests against a stand-in server | 0.3 |
| Runner and storage: background run, progress, cancel, history tables, the apply rules, rebuild carry, export | 0.5 |
| Screens: Screen 3's panel and card line, the AI profiles screen | 0.6 |
| Manual route: job file, answers upload, the job notebook | 0.3 |
| Self-test and browser-check additions, freeze checks, an independent review (as for plant-input), documents (D56, specification, `02-ai-role.md`, architecture, setup guide, deployment §6, README, the thesis draft) | 0.5 |
| **Total** | **about 2.5** (range 2 to 3.5) |

**Confidence.** The build estimate is *likely*: the pieces are small and the hard part, the prompt and its checks, exists. How well any given model scores the cards is *unconfirmed* until it is tried; a 4B model was judged too weak for this task in `02-ai-role.md` §7, and LM Studio's docs warn about models below 7B (#1112). Free-tier rate limits are *unconfirmed* and can make a 13-card run slow.

**Plan, if you approve by 12 December (IST).**
1. D56 written and committed before any code.
2. Build on `plant-input`, 12–14 December.
3. An independent review thread, findings recorded before fixes, 14–15 December.
4. Your check: set up a profile, press Test, Generate on an example plant, look at Screen 3, by 17 December.
5. Inside plant-input's window (ends Friday 18 December); you merge `plant-input` into `main` last, as before. That leaves 19–29 December for the thesis before the guide's review on 30 December.
