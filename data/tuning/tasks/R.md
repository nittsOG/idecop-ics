# Task R: the attack catalogue

*Written by the coordinator, 30 November 2026, with plan v0.3 (`docs/03-tuning-execution-plan.md`). A fresh thread can run this batch from this file alone. Where this file and the plan disagree, the plan governs; stop and ask.*

## 0. Setup

- **Branch:** `tuning-study`. Check out the commit that added this file, or the latest `tuning-study` if the coordinator names a later one. Never touch `main`.
- **Where:** the cloud. No study code is written or run in this batch (plan §2 (i)): R writes documents only.
- **Estimated tokens:** 2–3 M effective. If you project more than 3 M, stop and ask before going on.

## 1. What to read (and only this)

1. `docs/03-tuning-execution-plan.md`: §2 rows (a), (o) and (q); §3 (the route table and the out-of-scope list); §5 (the cycle and the handoff template); §9.
2. `docs/threat-attack-model.md`: the opening, the D48/D49 notes, and the five scenario paths P1–P5 with their ATT&CK tactics and techniques.
3. `docs/testbed-architecture.md`: the machine types and the existing connections, so you can tell which routes run on existing connections and which need the new one.
4. `docs/sources.md`: the header and legend (lines 1–8), and the last section's format (search for `### DDD`). The last entry is #1059; new entries continue from #1060.
5. `docs/00-workflow-and-rules.md`: "Rigor rules".

Search first and read targeted sections. Do not read whole large files (the decisions log, `sources.md`) into the conversation.

## 2. The work

**2.1 Verify every route in plan §3, and find more incidents.** The table in §3 was written from memory in the design chat. For each row:
- Find the incident's free primary source and open it: a government advisory (CISA/ICS-CERT, national CERTs), a vendor or researcher technical report (for example Dragos, Mandiant, ESET, Symantec, Claroty, Nozomi), or court or regulator documents. A news article is secondary. It may lead you to a primary source, but it does not back a route by itself.
- Confirm from the source that the attack moved along the route as stated, machine type by machine type. If the source shows a different route, record the route the source shows, not the one in §3.
- Record each step's ATT&CK for ICS (or Enterprise, labelled as such) tactic and technique ID, each one checked on attack.mitre.org. Where a step has a tactic but no fitting technique, say so; do not force one.
- Reach **at least 20 documented incidents in total**, about 13 distinct routes, with the five existing routes (P1–P5) among them.
- Plan (o) is decided as A: the **internet-exposed device routes are included** (firewall → exposed PLC; firewall → exposed HMI → PLC; firewall → exposed workstation). For each, state plainly what connection it needs that the testbed lacks. Do not formalise the rule: D51 (batch B1) states it as an extension of (a).
- The row "firewall → historian → HMI" is a candidate. Keep it only if you find a documented incident with a readable free primary source.
- "Oldsmar 2021" is contested. Record what the primary sources say and the later findings, and state your confidence; the route stands only if another incident backs it.

**2.2 Screen out what does not fit, with a reason for each.** This covers the out-of-scope list in §3 (IT-only incidents such as Colonial, Norsk Hydro and NotPetya; Maroochy, an insider over radio; Fuxnet, sensor networks) and anything else you consider and reject.

**2.3 Unreadable sources.** Use free sources only. If a source is paywalled, blocked or will not load, list it for the user with its link and the reason. **A route with no readable free primary source is dropped**, and the drop is recorded with its reason (plan §10).

**2.4 Do not** tune, change or reinterpret anything about the study's design, the generator or the networks. If the evidence suggests the design should change, write it under "Decisions needed from the user" in the handoff.

## 3. Files to produce

1. **`docs/03-attack-catalogue.md`** (new), with:
   - a header: purpose (plan §2 (o)), date, the starting commit, and the status line used across this repository (who did what; verified or not);
   - **the route table:** route ID, machine-type sequence, whether it runs on existing connections or needs the new exposed-device connection, the backing incidents, and confidence;
   - **one section per incident:** name and year, the route(s) it backs, the step-by-step movement with ATT&CK IDs, the primary source(s) by `sources.md` number, and confidence (verified / likely / unconfirmed, as in the Rigor rules);
   - **screened-out incidents,** each with its reason;
   - **unreadable free sources,** each with its link, for the user;
   - **changes against plan §3:** every row added, dropped or corrected, with the old and new position both stated.
2. **`docs/sources.md`**: append a new section, `### EEE. The attack catalogue — for batch R and D51 (<date>)`, with entries numbered from #1060 in the existing format: title, URL, the legend mark, the read date and how it was read, what it says that matters, and why it matters. Append only; never rewrite earlier entries.
3. **`data/tuning/handoffs/R.md`**: the handoff, in the template of plan §5.
4. **`data/tuning/sessions.csv`**: create it if it does not exist, with the header
   `date,batch,thread,requests,metered_tokens,effective_tokens,planned_tokens,usage_page_pct,notes`,
   and add this thread's row. Leave `usage_page_pct` empty; the coordinator asks the user for it.
5. **`data/tuning/ledger.csv`**: create it if it does not exist, with the header
   `batch,path,sha256,commit`,
   and add one row per file this batch produced or changed (items 1–4 above; the ledger itself excluded). Write `pending` in `commit`; the coordinator fills it in at verification.

## 4. Acceptance checks (run them before closing)

- Every route in the catalogue is backed by at least one incident whose free primary source was opened and read, and the `sources.md` entry says so (🟢).
- Every ATT&CK ID in the catalogue was checked on attack.mitre.org, with the check date recorded.
- At least 20 documented incidents are in scope; the count of distinct routes is stated.
- Every screened-out incident and every dropped route has a reason.
- Unreadable free sources are listed with links.
- Every file listed in the handoff exists, and its SHA-256 matches the handoff and `ledger.csv` (`sha256sum`).
- `git status` shows only the files of §3 changed or new.

## 5. Close

1. Measure this thread's tokens with `/usage`. If it is unavailable in this environment, say so in the handoff and in `sessions.csv`'s notes rather than estimating silently.
2. Write the handoff and the CSV rows (§3, items 3–5).
3. Commit everything in one commit, with the message
   `R: attack catalogue (plan §6, batch R)`
   and **no attribution trailers** (plan §2 (w)).
4. Push with `git push origin tuning-study`. Never push to `main`; never amend, rebase, squash or force-push (plan §4).
5. Report the commit hash and the handoff's "Next batch can start" line to the coordinator.

## 6. When to stop and ask the user

- Fewer than 20 in-scope incidents with readable free primary sources can be found.
- A route the study needs (P1–P5) cannot be backed.
- The evidence points to a route type or connection beyond plan §3 and (o).
- The projected tokens exceed 3 M.
- Anything in this file conflicts with the plan.

After the coordinator verifies this batch (plan §5, step 4), the next batch is B1, which writes D51 and needs this catalogue.
