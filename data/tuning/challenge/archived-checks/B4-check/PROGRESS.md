# B4 independent check: progress (thread "Independently check B4 results", 2 Dec 2026, from 19:31 UTC)
Nothing committed yet. Results NOT reported to the user yet. Repo working copy: branch claude-check-b4 tracking origin/tuning-study at 16d146b.

Done, all PASS so far (tasks/B4.md §7):
- 1 Ledger: 155 rows match at their commits (ledger_check.py); B4's 11 files same at HEAD; 40 per-network files match results.json inputs_sha256.
- 2 tuning_freeze.py check (125) + tuning_run.py check pass; freeze_check.py: vs f120bb9 only the two "B4 opening" files added, history prefix unchanged; all 125 entries match at ecd90db,1b617df,1c3656b,ffee0df,8a0a145,16d146b; Phase D manifest == main, its 19 files match.
- 3 Session: one, at ecd90db, dirty false, manifest 7454b784, plan 853e04f5, inputs == frozen files, choice 4330dd61.
- 4 Order: stage2.jsonl only at 5d7914c; runs/stage2 first at 1b617df; analysis script committed ecd90db 19:27:05, pushed 19:27:07 (GitHub activity API); Stage 2 started 19:27:12.
- 7a Analysis reproduced byte-identical (tuning_b4_analysis.py --out scratch: 9e303760...).
Next: recompute verdict (item 5), reproduce 41 and 80 (item 6), A1/A6 spot checks, items 8-10, D54 numbers.
- 5 Verdict recomputed (recompute.py): no difference detected 15/15/10, p 0.424356, 18 needed, mean D 0.0020835, median 0, [0, 0.0119] ranks 14/27 cov 0.9615, small losses 1, exposure 0.3525 vs 0.3470 (9 more / 3 less); scores rebuilt from cells exact (max diff 0); fixed form same; all fields == results.json.
- 6 reproduce.py 41,80: networks regenerate, stage2 paths regenerate, results identical (but seconds), exposure = Σdet/4. stage2_indep.py: own BFS/DFS regenerates all 40 networks' Stage 2 paths == stage2.jsonl.
- 7 A1-A7 + post hoc recomputed: all D54 numbers match. Notes: Spearman -0.24 needs float-tolerant ties (exact ties -0.254); A1 mean length is the mean of per-network means (3.592; path-weighted 3.596); written "targets" are the declared target field (HMI 50, EWS 15), not last steps (HMI 86, EWS 44) -> D54 says "end at": wording nit. A7 "targets" = PLC/RTU/Historian types.
- 8 one session, one index row, no stage2-cut60. 10 main c8a402a ancestor, no merges, no trailers (73 commits). Other branch claude/project-thread-upjybj: tools/colab only.
- Start checks re-run: candidates check, validate 385, SHA256SUMS 5/160/80/1, selftests 65/61 logs unchanged.
- Simulation routes undirected: verified in src/evaluation/simulation.py route_graph.
Next: write handoffs/B4-check.md, sessions row, mark plan §6/§8/§11 + D54 status; commit, ledger commit, push; then analysis .md.
- COMMITTED and pushed: 51744bc (B4-check.md, sessions row, plan §6/§8/§11, D54 heading/status/addition), 25dc3f6 (ledger 4 rows; 159 match). Check PASSED.
Next: thesis analysis .md (B3+B4 meaning, limitations, next steps to 15 Dec) in /mnt/project-files/tuning/; summary to user.
