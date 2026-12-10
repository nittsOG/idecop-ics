# Colab vs laptop: the same 918 cards scored on two machines

> **OUTSIDE THE STUDY. NOT STUDY INPUT.** A reproducibility side check, 1–2 December 2026. The study's answers are the laptop's (L; D51, plan §2 (j)). No study script reads anything in this folder or in `tools/colab/`, nothing here is in the freeze manifest, and nothing here chose, tested or reported any study result. It was added to `tuning-study` on 2 December 2026 at the user's request (21:01 UTC), after every study result existed (D53's addition of that day; plan §6.1).

## What was done

- **The laptop (L):** Quasar's RTX 2050 through Ollama 0.40.19 scored all 80 networks, 918 cards. It finished at 21:06 UTC on 1 December (02:36 IST), and its own `SHA256SUMS` check passes on a copy I read. Its last session ran at commit `09a353e`, but the scorer, prompt and packets are byte-identical to `745c5ee`.
- **Colab:** a free Tesla T4 scored the same 80 packets with the same frozen scorer at `745c5ee`. It used the same Ollama version (0.40.19) and the same model digest (`2bfd38a7daaf…`). The settings were also the same: temperature 0, seed 0, thinking off. The whole model sat in GPU memory. It ran from about 19:40 to 21:10 UTC and wrote its results to `idecop-colab-results.zip`. Its own `SHA256SUMS` check passes.
- **The comparison:** both runs used identical packets (80 of 80 hashes match) and identical card contexts (918 of 918). I compared each card's four answers, its Filter 1 outcome (pass or fail, D26's rule) and its timings.

## Results

| | Agreement |
|---|---|
| Cards answered, both machines | 918 of 918; no card failed to parse on either |
| Filter 1 outcome (pass or fail) the same | **912 of 918 (99.3%)**: 6 cards differ |
| All four answers the same | 838 of 918 (91.3%) |
| Feasibility the same | 878 (95.6%) |
| Interaction the same | 860 (93.7%) |
| Intelligence yield the same | 881 (96.0%) |
| Malice fidelity the same | 868 (94.6%) |
| Answers and wording word-for-word the same | 174 (19%) |
| Model time per card | laptop 22.8 s, Colab 5.7 s (about 4 times faster) |

- **How far apart the different answers are:** of the 185 single answers that differ, 153 are one step apart, such as Yes against Mostly Yes. Eleven are two steps apart, six are three steps apart, and 15 are answered on one machine but left blank on the other, because the first No ends a card.
- **The 6 Filter 1 differences** (network, machine): 1/8, 16/9, 54/10 and 60/8 pass on the laptop but fail on Colab. In 42/8 and 71/8 it's the reverse. All six turn on the Interaction answer.
- **Overall answer counts are almost identical.** For example, Yes was given 1,613 times on the laptop and 1,610 on Colab, and No 252 and 254 times.

## What it means, in plain words

1. **The same model with the same settings does not give identical answers on different hardware.** Temperature 0 and a fixed seed make a run repeatable on one machine. But two different GPUs do their arithmetic slightly differently, and that is enough to change some word choices. *Likely* (this is the standard explanation; I did not test it separately).
2. **For the study's purpose, the two machines agree closely.** The outcome that matters is whether a machine passes Filter 1, and 99.3% of cards get the same outcome. Most of the remaining differences are one step on a four-point scale.
3. **The thesis can state this as a measured limit:** "Re-scoring on a second GPU changed the Filter 1 outcome of 6 of 918 cards (0.7%)." The V threads validate the laptop's answers as planned, so this changes nothing in the study.
4. **Colab is a usable, faster backup scorer,** but its answers are not interchangeable with the laptop's. If the study ever needed to re-score anything, it would have to use one machine for everything, and that would be a recorded decision.

## Files (this folder)

- `comparison.json`: the numbers above, with the 6 differing cards. Re-made on 2 December 2026, when it was added here, from the zip below and `data/tuning/review/laptop/`, and identical to the saved one.
- `idecop-colab-results.zip`: Colab's 80 answer files, raw outputs, `run.json`, `summary.json`, `SHA256SUMS`, log and environment. SHA-256 `cb12a193e6100cda72ee3e014b751588ba40df154d780099ba762efee8ef8bf9`; its own `SHA256SUMS` passes.
- `compare.py`: the comparison script, copied unchanged. Its first lines put `/home/user/idecop-ics` on Python's path; from a clone elsewhere, run it from the repository root and edit that line. Usage: `python compare.py data/tuning/review/laptop UNZIPPED_COLAB_DIR OUT.json`.
- The Colab helper and notebooks are in `tools/colab/` (brought in by a merge of the side branch `claude/project-thread-upjybj`, so that helper commit `0bcf7c6`, which the notebooks fetch, stays in this branch's history).
