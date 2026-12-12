# AI suggestions for every plant, with model profiles — proposal

**Status: decided and built, 11 December 2026.** *The user chose "Build as recommended" at 19:20 UTC, recorded as D56 (a93ea49) before any code; built the same evening on `plant-input`. §13 records what was built, where it differs from the text below, and what was checked. The rest of this document is kept as proposed.* **Originally: proposed, 11 December 2026. Nothing here is built.** Written at the user's request (thread "Design AI suggestions with model profiles", 18:10 UTC): a Generate button in the browser that makes Screen 3's AI suggestions for whatever plant is loaded, saves them, and can be pressed again; AI model profiles that can be added, edited, deleted and switched, each pointing at a paid API, a free API or a local model, the user's choice; and Screen 3 showing the active profile and which profile, model and time produced each card's suggestion. Branch `plant-input`; the user merges. If approved, it is recorded as a new decision, **D56**, before any code (§10 lists what D56 changes).

*Revised the same evening (user, 18:47 UTC): "colab was temporary we can just remove that part and replace it with the ai model", and a request for a free model API suited to the task. The Colab job-file route is removed, and §5 recommends a free API from a comparison of six services' own pages.*

*Revised again (user, 19:06 UTC): "since we are testing on dummy data there is no problem with this issue, as for the real plant we will [add] some cautions in documentation and md file about this issue about carefully selecting the ai model". Choice 4 is answered: cloud models are fine on dummy and example data. §8.1 is the caution for real plants, and §12 plans it into the user documents and the deployment notes.*

Confidence markers: **verified** (read in the code or in the primary page, `sources.md` #1106–#1135), **likely** (reasoned, not tested), **unconfirmed**.

---

## 0. In one page

**The idea in plain words.** Screen 3 asks four questions about each asset (could a decoy exist here, would the attacker meet it, would it tell us something, would touching it mean malice). Today an AI gives a first answer to each card only on the demo plant, because those answers were made once on Colab and copied in by a script. The proposal moves that step into the application: the backend sends each card's facts to whichever model the active profile names, checks the answer against the rubric's rules, and saves it on the card. The person still confirms every card, as now.

**The one thing that makes this cheap and safe.** The prompt, the answer format and the rubric rules already live in `src/plausibility/prompt.py`, and its scoring loop `run()` takes any function `generate(messages) → text` (`prompt.py:346`, verified). So the new code only has to supply a function that reaches a model server. The prompt and the checks every model passes through are the frozen ones, unchanged, and every model fills the same card fields.

**Architecture.**

```
Browser (Screen 3, AI profiles screen)
   │  localhost only; never sees an API key
   ▼
FastAPI backend (src/api/main.py)  ──  new module src/ai_suggest/
   │   profiles.py            read/write the profile list; look up keys by name
   │   openai_compatible.py   one adapter for Groq, Cerebras, OpenRouter, Gemini, OpenAI,
   │                          Ollama, LM Studio, vLLM, llama.cpp and others
   │   runner.py              one run = every open card; calls the frozen run() per asset
   │   store.py               history tables in the loaded plant's database
   ▼
Model server (cloud or local)  — chosen by the active profile
```

**Recommended free model (§5).** **`openai/gpt-oss-120b` on Groq's free tier.** It is a strong open-weight reasoning model (117B parameters, Apache 2.0), Groq enforces the answer's JSON shape exactly for it, and Groq's service agreement forbids training on what you send. **Backup:** the same model on Cerebras, which keeps nothing you send, but whose free offer is a one-time $5 credit for 30 days that needs a card. **The catch:** any cloud service receives the plant's map. Fine for the dummy and example plants, as you decided; for a real plant, §8.1's caution applies, and the same open model can run on the plant's own hardware.

**What you decide (§11).** Seven choices, each with a recommendation; you have answered one (cloud models are fine on dummy data, with a written caution for real plants, §8.1). The others that matter most: that the demo plant keeps its existing answers and refuses Generate (recommended); and whether you review example-90001 by hand first and press Generate after (recommended, because it then gives a blind comparison on all 13 cards).

**Effort.** About **2.2 weekend-units** of build work (range 1.8 to 3; *likely*), including tests, an independent review and the documents. On plant-input's record (four weekend-units built in a day), that is one to two days of thread work. Your own time: about 15 minutes of decisions, 15 minutes to make a Groq key and press Test, then the Screen 3 review you already owe. It fits inside plant-input's window (ends Friday 18 December) and leaves 19–29 December for the thesis before the guide's review on 30 December.

---

## 1. What exists today (verified in the code, `plant-input` at 34967ca)

- **Where suggestions come from.** `notebooks/plausibility_scoring.ipynb` ran once on Colab with Qwen3-14B in 4-bit and called `pp.run(contexts, generate, MODEL_TAG, COMMIT, GENERATED_AT)`. Its two output files were copied into the testbed database's `ai_suggested_*`, `ai_reasoning` and `ai_model` columns by `scripts/import_plausibility_scores.py`, which has no `--db` option, so a plant built through the Plant input screen gets no suggestions (D55's addition of 11 December). The notebook and the import stay in the repository as the record of how the testbed's answers were made; the new feature does not use them.
- **What a model is shown.** `messages(ctx)`: the frozen `SYSTEM_PROMPT` (the task, the four levels, Table 1 of #40, eight rules, the JSON shape; 5,650 characters, about 1,400 tokens) and `user_prompt(ctx)`, built from `asset_context()`: plant facts, the asset and its profile, its connections, and every attack path through it. The same `asset_context()` builds each card, so the reviewer and the model see the same facts (D30). Nothing in the prompt is testbed-specific; it works for any plant.
- **How an answer is checked.** `parse_output()` strips any `<think>` block and code fences and reads the JSON; `derive()` applies the rubric's rules in code (an off-path asset's Interaction is No; the weakest path decides; everything after the first No is blank) and writes one reasoning line per criterion; `check_sequence()` refuses an impossible card. An answer that fails gets one retry with the reason; if it fails again the card gets no suggestion and the reviewer scores it with a reason (route B for that card).
- **The safeguards (D26).** An unconfirmed suggestion never reaches the optimiser. A suggestion already on a confirmed card is never changed or cleared. A reason is required on a card with no suggestion, after changing an AI answer, and for any Mostly No or No. Plants have no blind cards (`blind_first` = 0, D55).
- **Two gaps the new code must handle.**
  - In `run()`, the call `text = generate(convo)` (`prompt.py:364`) sits outside the `try` that catches bad answers (`:369`). A network error would therefore stop the whole run, not just one card. The notebook never met this because its model was in memory. §6.3 handles it without changing the frozen file.
  - The notebook allowed 900 answer tokens, enough for the testbed's assets (at most three paths each). On example-90001 the HMI sits on 12 of the 26 paths, so its answer lists 12 interaction entries; at roughly 60 tokens each that alone approaches 900 (*likely*). Plant profiles therefore default to 3,000.

---

## 2. What a model profile is

**In plain words.** A profile is a named recipe for reaching one model: the server's address, the model's name, the name of the key to use (never the key itself), and a few settings. You can keep several and switch between them; one is active at a time.

**Where profiles live.** `data/ai/profiles.json` on your machine, ignored by git, edited through a new **AI profiles** screen (or by hand). A committed `data/ai/profiles.example.json` holds the examples below, each switched off until set up. Profiles hold no secrets, but a base URL can name an internal server, which is why the live file is not committed.

**The fields.**

| Field | Meaning | Example |
|---|---|---|
| `id` | short name, unique | `groq-gpt-oss-120b` |
| `label` | what Screen 3 shows | `GPT-OSS 120B on Groq (free)` |
| `base_url` | server address, up to `/v1` | `https://api.groq.com/openai/v1` |
| `model` | the server's model name | `openai/gpt-oss-120b` |
| `api_key_env` | **name** of the key, looked up in §3's order; empty for a local server | `GROQ_API_KEY` |
| `cost` | your own label, shown on screen: `free`, `paid` or `local` | `free` |
| `on_premises` | `true` if the server is inside your perimeter. Worked out from the address (127.0.0.1, `localhost`, `::1` are on-premises); set it by hand for a LAN server | `false` |
| `structured_output` | `json_schema` (the server must follow the answer's shape), `json_object` (valid JSON only) or `prompt_only` (the prompt alone, as the testbed's run did) | `json_schema` |
| `temperature` | `0` by default (D26 used greedy decoding); `null` sends none, which some models require (§4) | `0` |
| `seed` | sent where the server supports it; `null` sends none | `20261211` |
| `max_tokens` | answer length limit (§1's second gap) | `3000` |
| `timeout_s` | per request | `120` |
| `extra_body` | anything provider-specific, passed through as is | see below |

**Three examples.** The first is the recommendation of §5; the other two show a local server and a paid one.

```json
{
  "active": "groq-gpt-oss-120b",
  "profiles": [
    {
      "id": "groq-gpt-oss-120b", "label": "GPT-OSS 120B on Groq (free)",
      "base_url": "https://api.groq.com/openai/v1", "model": "openai/gpt-oss-120b",
      "api_key_env": "GROQ_API_KEY", "cost": "free",
      "structured_output": "json_schema", "temperature": 0, "seed": 20261211,
      "max_tokens": 3000, "timeout_s": 120,
      "extra_body": {"reasoning_effort": "medium", "include_reasoning": false}
    },
    {
      "id": "ollama-local", "label": "Qwen3 4B on this laptop (Ollama)",
      "base_url": "http://127.0.0.1:11434/v1", "model": "qwen3:4b-q4_K_M",
      "api_key_env": "", "cost": "local",
      "structured_output": "json_schema", "temperature": 0, "seed": 20261211,
      "max_tokens": 3000, "timeout_s": 300,
      "extra_body": {"reasoning_effort": "none"}
    },
    {
      "id": "openai-paid", "label": "OpenAI (paid)",
      "base_url": "https://api.openai.com/v1", "model": "<a model from OpenAI's list>",
      "api_key_env": "OPENAI_API_KEY", "cost": "paid",
      "structured_output": "json_schema", "temperature": 0, "seed": 20261211,
      "max_tokens": 3000, "timeout_s": 120, "extra_body": {}
    }
  ]
}
```

Groq's base URL is the one its own page gives, and Groq turns a `temperature` of 0 into 1e-8, which is still near-greedy (#1135). An Ollama server on the Windows host used from the Kali VM (setup guide §7) is `http://192.168.80.1:11434/v1` with `on_premises: true`.

**On the screen.** List, add, edit, duplicate, delete, make active, and **Test**: one small request that reports, in plain words, whether the server answers, whether the key was found and accepted, whether the model exists, and whether the server accepts the chosen `structured_output` (if not, it offers the next one down). Deleting a profile never breaks history, because each run stores a copy of the profile it used (§7).

---

## 3. API keys: how they are kept safe

**In plain words.** The key stays on your machine, outside the project folder, and only the backend reads it, only at the moment it calls the model. The browser, the database, the profile file, the logs and git never hold it.

1. **Lookup order**, each time a request is made (so adding a key needs no restart): the process environment first, then a secrets file, `~/.idecop/secrets.env` (on Windows `C:\Users\<you>\.idecop\secrets.env`; another path through `IDECOP_SECRETS_FILE`). It holds lines like `GROQ_API_KEY=...`. It sits outside the repository, so it cannot be committed or zipped with the project.
2. **The profile holds only the key's name.** The screen shows "key found (environment)", "key found (secrets file)" or "key missing", never the value.
3. **Optional write-only box** (choice 3 in §11): paste a key on the AI profiles screen, and the backend appends it to the secrets file. No endpoint ever returns a key.
4. **Nothing stores or prints it.** Errors and logs show the server's host, the model, the HTTP status and the server's message with any key-like text masked. Raw outputs are stored without request headers.
5. **No new package.** `requirements.lock` is frozen in both manifests, so the adapter uses Python's standard library (`urllib`), as `src/explain/ollama.py` already does. That is also why the OS keychain library `keyring` is not proposed: adding it would change the frozen lock.
6. **The backend only listens on this machine** (uvicorn's default, `127.0.0.1:8000`, setup guide §4). The AI endpoints add nothing reachable from outside.

---

## 4. How the backend talks to a model

**One adapter, `openai_compatible`.** It sends `POST {base_url}/chat/completions` with `Authorization: Bearer <key>` (when there is one), the two messages from the frozen `messages(ctx)`, and the profile's settings; it reads `choices[0].message.content`. The servers below all accept that request (each **verified** in its own documentation unless marked):

| Server | Kind | Notes from its docs |
|---|---|---|
| Groq | free tier and paid | `json_schema` with `strict: true` uses constrained decoding for `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `qwen/qwen3.8-27b` and one more; strict needs every field `required` and `additionalProperties: false`, with nullable fields as `["string", "null"]`; no streaming with structured outputs (#1120). gpt-oss returns its reasoning in a separate `reasoning` field, switched off with `include_reasoning: false`; `reasoning_effort` is `low`, `medium` or `high` (#1123). |
| Cerebras | trial credit and paid | `json_schema` with `strict: true` (constrained decoding) for GPT OSS 120B, Qwen 3.8 27B and others; `anyOf` only below the root; no `nullable: true`; schema text capped at 5,000 characters (#1125). |
| OpenRouter | free and paid models | `response_format` `json_schema`; support is per model and endpoint; `provider.require_parameters: true` routes only to endpoints that support it; `provider.zdr: true` only to zero-retention ones (#1109, #1110). |
| Gemini | free tier and paid | `https://generativelanguage.googleapis.com/v1beta/openai/`, "still in beta"; structured output shown through the OpenAI library (`json_schema` by that name: *unconfirmed*) (#1114). |
| OpenAI | paid | `response_format: {type: "json_schema", json_schema: {name, schema, strict: true}}`; refusals reported separately (#1108). |
| Claude | paid | `https://api.anthropic.com/v1/` accepts only `json_schema` with `strict: true`; `seed` ignored; on newer models any `temperature` below 1 is an error, so `temperature: null`; Anthropic calls the layer "not considered a long-term or production-ready solution" (#1116). |
| Ollama | local | `http://localhost:11434/v1`; a key is required by clients but ignored; `seed`, `temperature` and `response_format` supported; `reasoning_effort: "none"` turns thinking off (#1106, #1107). |
| LM Studio | local | `http://localhost:1234/v1` in its examples; `json_schema` enforced by llama.cpp grammars for GGUF models; "not all models are capable of structured output, particularly LLMs below 7B parameters" (#1112). |
| vLLM | local or server | structured outputs "supported by default in the OpenAI-Compatible Server" (#1113). |

**No Colab.** Colab is dropped, as the user decided. It could not have served the browser live in any case: its FAQ disallows "web service offerings not related to interactive compute with Colab" and "connecting to remote proxies" (#1117).

**A plant whose data must not leave the site** uses a local server profile (Ollama, LM Studio or vLLM on its own hardware). §5's recommended model has open weights that "run on a single 80GB GPU" (#1134), so the same model can move on-premises later.

---

## 5. Which free model API to use

**What the task needs.** Four short judgements per asset against a fixed rubric, reasoning about ICS assets and attack paths, returned as one JSON object in an exact shape. A run on example-90001 is 13 cards, one or two requests each, about 3,000 tokens in and up to 1,000–2,000 out per request (with a reasoning model), so roughly 60,000 tokens per run (*likely*). What matters: a model strong enough to reason (`02-ai-role.md` §7 judged 4B-class models too weak, and LM Studio's docs warn about models below 7B, #1112); enforced JSON; terms that do not train on or keep the plant's data; and limits that allow a few runs a day without a card.

**Six services compared, from their own pages (11 December 2026).**

| Service | Free on what terms | Model for this task | JSON shape enforced | What happens to the data | Limits | Verdict |
|---|---|---|---|---|---|---|
| **Groq** | A Free tier; a card is asked for only on upgrading to Developer (#1119) | `openai/gpt-oss-120b`: 117B parameters (5.1B active), Apache 2.0, reasoning low/medium/high (#1134) | **Yes**, strict, constrained decoding (#1120) | Agreement: "Groq is not permitted to use Inputs or Outputs for training or fine-tuning" unless the customer allows it (§4.2, #1122). "By default, Groq does not retain customer data for inference requests"; logs kept up to 30 days only to troubleshoot or investigate abuse, which Zero Data Retention in Data Controls switches off (#1121) | Free-tier figures not published. The Developer plan's base for this model is 30 requests/min, 1,000/day, 8,000 tokens/min, 200,000 tokens/day (#1118); the free tier is lower (*unconfirmed* by how much) | **Top pick** |
| **Cerebras** | Not a free tier: a one-time $5 credit, valid 30 days, needs a payment method, no charge (#1126) | GPT OSS 120B (the same model) | **Yes**, strict (#1125) | "We do not retain inputs and outputs associated with our … inference … Services" (privacy policy §6, #1128); the help centre lists prompt content and outputs as not retained (#1127); training not stated | Trial: 5 requests/min, 1,000,000 tokens/day for GPT OSS 120B (#1124) | **Backup** |
| OpenRouter `:free` models | Free; 20 requests/min and 50/day, or 1,000/day after buying 10 credits once (#1129) | Varies by what is free that week | Only on endpoints that support it (#1109) | Depends on the provider; the training opt-out has separate settings for free models, and free providers may train if allowed (#1110, #1111) | 50 requests/day covers about one run | Demo plants only |
| Gemini API free tier | Free | Gemini models (strong) | Shown; `json_schema` by name *unconfirmed* (#1114) | Google uses what you send "to provide, improve, and develop" its products; "human reviewers may read, annotate, and process your API input and output"; "Do not submit sensitive, confidential, or personal information to the Unpaid Services" (#1131, #1115) | Shown only in AI Studio (#1130) | Not for plant data |
| Mistral, Experiment plan | Free, needs a verified phone number | Mistral models | not checked | "API requests made under the Experiment plan may be used to train Mistral's models" (#1132) | Not published | Not for plant data |
| GitHub Models | — | — | — | — | "fully retired" on 30 July 2026 (#1133) | Gone |

**Why Groq with gpt-oss-120b.**
1. **Strong enough.** Of the free, no-card options that both enforce the JSON shape and promise not to train on the data, it is the largest, built for "production, general purpose, high reasoning use cases" (#1134), against the 4B-class model the laptop can run.
2. **Every answer has the right shape.** Strict mode guarantees the JSON matches the schema (#1120), so answers rejected for their form should be rare; `derive()` still applies the rubric's rules.
3. **The best data terms of the free options.** No training under the agreement, nothing kept by default, and the 30-day troubleshooting logs can be switched off with Zero Data Retention (#1121, #1122).
4. **Open weights.** The same model can later run on the plant's own hardware, which is what `04-deployment-requirements.md` §6 asks for, with the same profile and only a new address.
5. **No card**, so nothing can be charged.

**The catches.**
- **The plant's map still leaves the machine.** Not training on it and not keeping it is not the same as never receiving it. Use it on the example plants; for a real plant, use the open model on-premises (§8).
- **Free-tier limits are unpublished** and may change. At the Developer base of 8,000 tokens a minute, a 13-card run takes about 8–10 minutes (*likely*), and the free tier may be slower. The adapter waits and retries on "too many requests" (§6.3).
- **Two settings to check once you have a key:** switch on Zero Data Retention in Groq's Data Controls (the agreement says "Eligible Customers" may, the data page says "All customers", #1121, #1122), and let Test confirm that `temperature`, `seed` and strict `json_schema` are all accepted together for this model (*unconfirmed*). Whether reasoning tokens count against `max_tokens` on Groq is not stated (#1123), so the profile allows 3,000.
- **Quality on this task is unknown until tried.** The recommendation rests on the model's size and type, not on a test of these cards. A cheap check after the build, outside the study: run it on a copy of the testbed and compare with your confirmed answers there, without writing anything back to the testbed.

**Backup.** Cerebras with the same `gpt-oss-120b`, so answers stay comparable and it keeps nothing; it needs a card for the $5 credit and lasts 30 days, enough for the thesis window. With no card, Groq's other strict model, `qwen/qwen3.8-27b`, works on the same key.

---

## 6. The input and output contract: every model fills the same card fields

### 6.1 Input (the same for every profile)

The frozen `messages(ctx)` for each card that has no confirmed answer, built from the loaded plant's database. Nothing is added to the prompt text. The only thing a profile adds is the **answer schema** when its `structured_output` is `json_schema`: a JSON Schema written in the new module that matches the frozen `OUTPUT_SHAPE` exactly (levels as `Yes | Mostly Yes | Mostly No | No`, pattern as `Sweep | Seek | Neither`, one reason per criterion, the last two criteria allowed to be `null`, the interaction list allowed to be empty, every field required, no extra fields), written within the strictest rules found (Groq's and Cerebras's, #1120, #1125). The server then can only produce that shape. `prompt_only` sends no schema, as the testbed's run did.

### 6.2 Output (the same for every profile)

Whatever the server returns goes through the frozen `parse_output()` → `derive()` → `check_sequence()`. Their result is what reaches a card: the four levels in the stored form, one reasoning line per criterion in `derive()`'s fixed wording, and the notes on any rule the code applied. So a 4B local model, a free cloud model and a paid one produce cards that look the same and obey the same rules; only the judgement differs.

### 6.3 Retries and failures

| What went wrong | What happens |
|---|---|
| Answer unreadable, wrong shape, or breaks the rubric | The frozen `run()`'s one retry, with the reason. Still bad: no suggestion on that card ("No AI suggestion — needs your answer"), the reason kept in the run's record. |
| Answer cut off (`finish_reason: length`) or a refusal | Treated as an unreadable answer, with a plain reason ("the answer was cut off; raise max_tokens"). |
| Timeout, connection error, HTTP 429 or 5xx | The adapter tries again up to three times, waiting 2, 4 and 8 seconds or the server's `Retry-After` (at most 60 s). These tries are not counted as answer attempts. |
| Still failing, or HTTP 400, 401, 403, 404 | Because of §1's first gap, the runner calls the frozen `run()` one card at a time and catches the error around it. The card gets no suggestion with the reason. A key refused (401/403), an unknown model (404) or a refused setting (400) stops the whole run after the first card, with a plain message, so a bad profile does not burn through every card. |
| Thinking text | Removed by `parse_output()` if it arrives inside the answer; gpt-oss on Groq sends it in a separate field, switched off by the profile. |

Progress messages say only "scored" or "no usable answer" per card, never the answer, as `run()` already does.

---

## 7. Generate, save, and press again

**In plain words.** Generate runs in the background while Screen 3 shows progress. When it finishes, the open cards show the new answers. Every run is kept, so you can see what each model said and when. Pressing Generate again makes a fresh run; it never touches a card you have already confirmed.

**Screen 3 additions.** A panel at the top: "AI profile: *GPT-OSS 120B on Groq (free)* · cloud · free" with a link to the AI profiles screen; **Generate suggestions** (for every card not yet confirmed) and **Retry cards without a suggestion**; a progress line ("7 of 13 cards…", **Cancel**); and **Run history** (each run's time, profile, model, how many cards it scored and failed). Each card's AI box gains one line: "Suggested by *GPT-OSS 120B on Groq (free)* · model `openai/gpt-oss-120b` · 12 Dec 2026, 15:42 IST · run 3".

**Endpoints (new, in `src/api/main.py`).** `GET/POST/PUT/DELETE /ai/profiles`, `POST /ai/profiles/{id}/activate`, `POST /ai/profiles/{id}/test`, `POST /ai/secrets` (write-only, if chosen); `POST /ai/runs` (starts a run, answers at once with its number), `GET /ai/runs`, `GET /ai/runs/{id}` (progress), `POST /ai/runs/{id}/cancel`, `GET /ai/runs/{id}/export`. `GET /candidates` gains the per-card source line. One run at a time per database; switching plants during a run is allowed, and the run keeps writing to its own database.

**Where results are saved.** In the loaded plant's own database (`data/plants/<plant>/plant.db`), so they survive restarts and stay with the plant:
- `ai_runs`: one row per run, with its time, status, a copy of the profile (no key; where the key came from), the model name the server reported, the SHA-256 of the system prompt and of the answer schema, the repository commit, counts, and whether a cloud warning was accepted.
- `ai_run_items`: one row per card per run: context hash, levels, reasoning, notes, attempts, the raw output, time taken and token counts where the server reports them.
- `ai_card_source`: which run's answer each card currently shows.

`data/schema.sql` is frozen, so these tables are defined in the new module and created only when a plant first uses Generate (`CREATE TABLE IF NOT EXISTS`). The frozen `ai_model` column keeps its meaning, "model id and revision behind the suggestion", and now reads like `openai/gpt-oss-120b via groq-gpt-oss-120b (run 3)`.

**The rules for applying a run** (D26's import rules, carried over):
1. A card already confirmed keeps the suggestion it was confirmed against; a newer answer is kept in the history only, and the card says "a newer AI answer exists (not applied: you confirmed this card)".
2. A confirmed card that has no suggestion (you scored it by hand) gets the AI's answer filled in beside yours, as the import does today, which records what the AI would have said without changing your answers.
3. A card whose facts changed while the run was going (its context hash differs) gets nothing from that run.
4. An open card the run could not score is left with no suggestion, so an old answer cannot pre-fill it.

**Rebuilds.** `carry_review()` (`src/plant_input/build.py:140`) already copies each card's AI columns to the new database when its facts are unchanged. It would also copy the three history tables, so a rebuild keeps the record.

**Export.** `GET /ai/runs/{id}/export` writes the run as `data/plants/<plant>/ai-runs/run-<n>.jsonl`. For a real plant this folder is ignored by git like everything else in its folder; for an `example-*` plant you can commit it as the thesis's record.

---

## 8. Plant data leaving the machine

`04-deployment-requirements.md` §6 says a plant's inputs are "a target map" and that "no cloud service touches any of it, including the plausibility-assist step, which must move on-premises or be done manually". The brief (§8) prefers a local open model with "no paid API dependency in the core project". The proposal keeps both as the deployment rule and lets the prototype offer the choice you asked for:

- **Every profile shows where the data goes.** A profile that is not on-premises carries a "sends data off this machine" badge.
- **A warning before a cloud run on a real plant.** On dummy data, meaning the plants whose folder name starts with `example-` (give a copy of the testbed such a name to count it), Generate runs without asking, as the user decided. On any other plant, Generate with such a profile shows what is sent (asset names and types, zones, connections, attack paths, plant facts) and to which host, points to §8.1's caution, and needs a tick each run; the tick is recorded in `ai_runs`. §5's table says what each free service does with the data.
- **An on-premises-only switch.** `IDECOP_AI_ONPREM_ONLY=1` makes the backend refuse every profile that is not on-premises. A deployment that follows §6 sets it; §6 would say so.
- **No paid dependency.** Nothing requires a paid service: the recommended profile is free, a local server always works, and Screen 3 works with no AI at all, as now.

### 8.1 Caution for a real plant: choose the AI model carefully

This text goes, in these words or close to them, into the operator's guide (`data/plants/README.md`), the setup guide's new AI profiles section, `04-deployment-requirements.md` §6, and the help text of the AI profiles screen (§12).

> **Before you use an AI model on a real plant's data**
>
> When you press Generate, the backend sends each card's facts to the model the active profile names: asset names and types, zones, connections, every attack path through the asset, and the plant facts. Together these are a map of the plant for an attacker (`04-deployment-requirements.md` §6). Testing on dummy data needs no care. A real plant does.
>
> 1. **Prefer a model on your own hardware.** A local server (Ollama, LM Studio or vLLM) on a machine inside the plant's perimeter sends nothing outside. Set `IDECOP_AI_ONPREM_ONLY=1` and the backend refuses every other profile. Open-weight models make this possible: `gpt-oss-120b`, the model recommended for testing, runs on one 80 GB GPU; smaller models fit smaller machines but judge less well.
> 2. **If you must use a cloud service, read its current terms first**, for the plan you will actually use, because free and paid plans differ:
>    - Does it **train** on what you send? Some free tiers do (on 11 December 2026, Gemini's free tier and Mistral's Experiment plan).
>    - Can **people read** it? Gemini's free tier allows human review.
>    - How long is it **kept**, and can that be switched off (for example Groq's Zero Data Retention)?
>    - Where are the **servers**, and is there a **data processing agreement** that your organisation can sign?
> 3. **Never use a free tier that trains on inputs or allows human review for a real plant.**
> 4. **Get approval.** The plant's security owner decides, under the site's own policy (IEC 62443 or its equivalent), whether this data may leave the site, and to whom.
> 5. **Terms change.** Check them again before each new use. Each run records the profile and host it used (§7), so you can show afterwards where the data went.
> 6. **The AI never decides.** Whatever model you choose, a person confirms every card, and only confirmed answers reach the optimiser (D26).
>
> **Which model to use is the plant owner's decision** (the user's position, 12 December 2026). The prototype was built and tested without hardware for a large local model, so it offers several model APIs, free, paid or local, through profiles. A plant owner can usually arrange that hardware: Generate is not a daily job but a few runs, when decoys are first placed and again after the network changes, so a capable model on the plant's own (or rented, on-site) hardware for those runs is practical. Whichever model the owner chooses, the points above apply.

---

## 9. Reproducibility next to the frozen files

**What does not change (verified against both manifests).** No file in `data/freeze/manifest.json` or `data/freeze/tuning-manifest.json` is edited: `data/schema.sql`, `data/seed.sql`, `data/review/plausibility_review.csv`, `src/plausibility/__init__.py` and `prompt.py` (imported and called, never edited), `src/explain/ollama.py`, `requirements.lock`, and every study and Phase D file. Phase D's and the tuning study's results stand and nothing is re-run. `scripts/tuning_freeze.py check` passes after every commit, and the new self-test asserts it.

**The demo plant keeps its answers.** Generate is refused on the testbed database, with a plain message: its suggestions are the study's record. All ten testbed cards are confirmed; the three blind cards' agreement and the acceptance counts in the thesis rest on those Qwen3-14B answers (A32, D30; D31 records 7 of 12 blind answers agreeing), and D26's rule forbids changing a suggestion on a confirmed card anyway. The testbed database gets none of the new tables. On Screen 3 the demo plant's cards say "Suggested by Qwen3-14B (imported, before profiles)", read from the existing `ai_model` text. A copy of the testbed workbook built as a plant is a plant like any other and can use Generate; that is how §5's quality check would be run.

**What a new run can and cannot promise.** Each run stores everything needed to show exactly what was asked, of which model, with which settings, and what came back. It cannot promise the same answer next time: a cloud model can change behind the same name, and even a local model on a GPU is not guaranteed bit-identical (the notebook already says so). A pinned open model with temperature 0 and a seed comes closest. The thesis states this as a limitation.

**What the thesis may claim.** The assist works with any model reachable through the OpenAI-compatible adapter, under the same prompt and checks. The testbed's agreement figures are Qwen3-14B's only. Any other model's answers on an example plant are a demonstration outside the study, reported with their run record; if you review example-90001 by hand first (choice 6), the run that follows gives a blind comparison on its 13 cards, more than the testbed's three.

---

## 10. Decisions this would change (needs D56)

| Decision or text | What it says now | What would change |
|---|---|---|
| **D12**, `02-ai-role.md` §1 and §7 | The assist is "a disconnected one-time batch step, not part of the live system", on Colab with Qwen3 14B; "never called after" `/optimize`; "a pre-processing step during testbed setup" | For plants, the running system calls it on demand, with any profile; Colab is not used. It still never touches a placement: it writes only the AI columns and history, and only a person's confirmation changes L. The testbed's record (Colab, Qwen3-14B) is unchanged. |
| **D13**, with D26's list of writers | `/api` is the only module that writes to the database; four offline steps also write, among them the notebook import | AI suggestions for plants are written through `/api`, which fits D13 better than the import did. The import stays as the testbed's record. |
| **D6**, brief §8 | Local open model preferred; "no paid API dependency in the core project" | Kept: paid services become an option, never a dependency, and the recommended model is open-weight. D56 says so explicitly. |
| `04-deployment-requirements.md` §6 | No cloud service touches the plant's data; the assist "must move on-premises or be done manually" | Kept as the deployment rule, now enforced by `IDECOP_AI_ONPREM_ONLY`; the prototype allows a cloud profile by the user's choice, with a recorded warning (§8). |
| **D26** | Safeguards: no unreviewed answer reaches the optimiser; a confirmed card's suggestion never changes; reasons; blind cards | **Unchanged**, carried into the new code (§7's rules). |
| **D30** | Context hash ties an answer to the facts it was made from | **Unchanged**, reused per card per run. |
| **D42, D43** | The explanation layer's declared model, `qwen3:4b-q4_K_M` | **Unchanged.** Profiles cover suggestions only (choice 7). |
| **D55** | Plants have no blind cards; AI suggestions for plants offered (Colab plus `--db` import), not built | Blind cards: unchanged. The offered Colab route is replaced by this one. |
| D29, D50 | Pinned environment | **Unchanged**: no new package. |

---

## 11. Your choices

| # | Choice | Options | Recommended, and why |
|---|---|---|---|
| 1 | Build this design | as proposed · with changes · not now | **As proposed**: it reuses the frozen prompt and checks, so every model is held to the same rules. |
| 2 | First model | Groq `gpt-oss-120b` (free) · Cerebras `gpt-oss-120b` ($5 trial, card) · another from §5 · a local server | **Groq `gpt-oss-120b`**, with Cerebras as backup (§5). The local Ollama profile ships in the examples, switched off, since you would rather not run the local model. |
| 3 | Where keys live | environment + secrets file outside the repo, with a write-only box on screen · the same without the box · environment only | **With the box**: on Windows, setting environment variables is fiddly; the key still never leaves the secrets file. |
| 4 | Cloud profiles on plant data | **Answered by you (19:06 UTC):** cloud models are fine on dummy and example data; real plants get a written caution (§8.1) | Built as: no prompt on dummy data; on any other plant a warning tick each run; the on-premises-only switch for a deployment; §8.1's caution in the documents. |
| 5 | The demo plant (testbed) | keep its existing answers, Generate refused · allow new runs into history only | **Keep and refuse**: its answers are the study's record and its cards are all confirmed. |
| 6 | Order for example-90001 | review by hand now, Generate after · wait for Generate, then review with suggestions | **By hand first**: the review does not wait for the build, and the AI's answers then appear beside yours on all 13 cards, a blind comparison for the thesis. |
| 7 | Scope | AI suggestions only · also the Explain button | **Suggestions only**: the explanation's model is declared and frozen (D43, `src/explain/ollama.py`), and its counted run is done. |

---

## 12. Effort and plan

| Part | Weekend-units |
|---|---|
| Profiles file, key lookup, validation, the profile endpoints and Test | 0.3 |
| OpenAI-compatible adapter: structured output modes, transport retries, error messages, tests against a stand-in server | 0.3 |
| Runner and storage: background run, progress, cancel, history tables, the apply rules, rebuild carry, export | 0.5 |
| Screens: Screen 3's panel and card line, the AI profiles screen | 0.6 |
| Self-test and browser-check additions, freeze checks, an independent review (as for plant-input), documents (D56, specification, `02-ai-role.md`, architecture, setup guide, deployment §6, README, the thesis draft), with §8.1's caution in the operator's guide, the setup guide, deployment §6 and the AI profiles screen | 0.5 |
| **Total** | **about 2.2** (range 1.8 to 3) |

**Confidence.** The build estimate is *likely*: the pieces are small and the hard part, the prompt and its checks, exists. How well gpt-oss-120b, or any model, scores the cards is *unconfirmed* until it is tried. Groq's free-tier limits are *unconfirmed* and can make a run slow.

**Plan, if you approve by 12 December (IST).**
1. D56 written and committed before any code.
2. Build on `plant-input`, 12–14 December.
3. An independent review thread, findings recorded before fixes, 14–15 December.
4. Your check: make a Groq key, switch on Zero Data Retention, press Test, Generate on an example plant, look at Screen 3, by 17 December.
5. Inside plant-input's window (ends Friday 18 December); you merge `plant-input` into `main` last, as before. That leaves 19–29 December for the thesis before the guide's review on 30 December.

---

## 13. What was built (11 December 2026)

Built as §2–§8 and §11's recommended choices describe, on `plant-input`: backend in edf5e13, screens in b1872c1, documents in the commit after. **Verified** by the checks below; nothing here was tried against a real model service, which is the user's step (§12 item 4).

**Where the build differs from the text above.**
1. **Export is `POST /ai/runs/{id}/export`**, not `GET`, because it writes a file.
2. **Run exports are ignored by git**, an example plant's included (`data/plants/**/ai-runs/` in `.gitignore`). §7 said an example plant's export could be committed as the thesis's record; that still works with `git add -f`, as a deliberate step.
3. **A rebuild is refused while a run is going** on that plant (409), so a run never writes into a database the build is replacing.
4. **A card names a source only while it shows a suggestion.** If its suggestion was cleared by another route, no stale "Suggested by" line is shown.
5. **A rate limit that outlasts the retries** is reported as "*host*'s rate limit was reached (429), even after waiting", and the run goes on to the next card; **Retry cards without a suggestion** picks it up later.
6. **The buttons.** Before a plant's first run Screen 3 shows **Generate suggestions**; after it, **Generate fresh suggestions** and **Retry cards without a suggestion**.

**What was checked (all pass).**
- `scripts/ai_suggest_selftest.py`, 84 checks, against `scripts/ai_standin_server.py` in process, with temporary profile and secrets files and two temporary plants: profile validation, key lookup and masking, the strict schema's rules, the request each profile sends, retries and plain errors (429, 500, 401, a missing key, a cut-off answer, an unreadable answer, a refusal), Test's format fallback, Generate through the API on an example plant (13 of 13 cards, the frozen prompt's exact messages sent, the prompt and schema hashes recorded, the key nowhere in the database or any answer), D26's rules (a confirmed card kept, a hand-scored card filled beside, a changed card skipped, a failed card cleared), cancel, a run interrupted by a stopped backend, export, a rebuild carrying the history, the off-site tick on a plant that is not an example, `IDECOP_AI_ONPREM_ONLY`, the testbed's refusal with its database byte for byte unchanged, and both freeze checks.
- `scripts/ai_suggest_browser_check.cjs`, 22 checks in Chromium against the running servers and the stand-in on port 8765: add, Test, make active, duplicate and delete a profile; a bad address refused in plain words; Save key (only when the backend's secrets file is temporary); Generate on an example plant with progress and run history, and each card's source line; a fresh run; the off-site tick on another plant, recorded; the testbed's explanation; no console error. It restores the profile list as it found it.
- Unchanged: `plant_input_selftest.py` 96/96, `plant_input_browser_check.cjs` 35/35, `explain_selftest.py` 40/40, `screen2_selftest.py` 41/41; `scripts/tuning_freeze.py check` passes for both manifests.

**After the independent review (11 December 2026).** `docs/04-ai-suggestions-review.md` recorded 22 findings before any fix (2baee01); the fix commit fixed the 18 that needed code. What changed from the text above: the backend answers only this computer's own screens (§3 item 6 made enforceable: a Host check and an Origin check); "on-premises" (§2) counts for this computer, a private address marked by hand, or a host listed in `IDECOP_AI_ONPREM_HOSTS`, never a public host marked by hand; Test (§2) sends the real answer schema; the client follows no redirect, sends a key over `http://` only inside the network, and treats a 422 as one failed answer (§6.3); Cancel acts between requests and during the waits (§7); a run with nothing to ask is refused; the card where a run stops on a profile error keeps what it had (§7 rule 4, as a card the model was asked about); a confirmation is refused when a run changed the card's suggestion after the screen loaded it; the off-site tick is tied to its host (§8); the demo plant's cards say "(imported, before AI profiles)" (§9). Checks now: AI self-test 113/113, AI browser check 25/25.

**After the user's report (12 December 2026, 09:32 UTC).** "for the local model in the profile i hit activate, but does it really check is the model is working or not? i think it is not." It did not: **Make active** only saved the choice, and Test answered a fixed connection check that even a model unable to score a card can copy. Now: (1) **Test** also asks the model for one real card, the demo plant's shortest card on an attack path (built in memory from the committed `data/schema.sql` and `data/seed.sql`, so none of a loaded plant's data is sent), through the frozen `run()` with the profile's own settings, and passes only if the frozen parse and rules accept the answer; it reports how long the card took, and flags a server that read far fewer prompt tokens than were sent (a local server whose context length cuts the prompt short). (2) **Make active** runs that test first, reusing a passing test of the same settings from the last 15 minutes, and refuses (409) a profile that fails, with each step shown and a **Make active anyway** button (`force`). (3) Each profile's last test (time, outcome, reason, seconds a card) is kept beside the profile list in `profiles.json` and shown on the AI profiles screen and, for the active profile, on Screen 3's AI panel; a change of settings marks it out of date. (4) A server that is not running is reported as "nothing is answering there. Is the model server running?". Checks: AI self-test 125/125 (12 new), AI browser check 31/31 (6 new); plant-input 96/96 and 35/35, explanations 40/40, Screen 2 41/41; both freeze checks pass.

**After the user's question (12 December 2026, 11:53 UTC): Accept AI answer (D57).** "i am not the expert who can answer, so how can i justify?" The user chose "Add Accept AI answer" (12:02 UTC). Each open card of a plant that shows a suggestion has an **Accept AI answer** button: one card at a time, it confirms the card with the AI's four answers and keeps the AI's reasoning (each path's level included) as the reason, and the card is recorded and shown, on Screen 3, the Dashboard, the run export and `review.csv`, as accepted from the AI, not checked by an expert. Changing an answer still needs the reviewer's own reason; a reviewer's own reason later makes the card theirs. The testbed is unaffected. Checks: self-test 154, browser check 42.

**Waits on the user.** Generate already ran on example-90001 (run 2, Qwen3 4B), so the hand-first comparison of choice 6 is gone for that plant (D57). (1) A Groq key with Zero Data Retention switched on, **Test**, **Make active**, and **Generate fresh suggestions** on example-90001 (`04-setup-guide.md` §10). (2) On each card, **Confirm** where the user can judge, **Accept AI answer** where not. Its outcome fills §4.11.7's *[to fill]* in `05-thesis-plant-input.md`: cards answered, time taken, the answers' spread beside run 2's, and how many cards were accepted from the AI.
