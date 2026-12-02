# Colab side check: OUTSIDE THE STUDY, NOT STUDY INPUT

These files re-score the tuning study's 80 packets on a free Colab GPU with the frozen scorer at L's commit (`745c5ee`), the laptop's Ollama version and model digest. They measure whether a second machine gives the same answers; they are not part of the study. The study's answers are the laptop's (D51, plan §2 (j)). No study script imports or reads anything here.

- `colab_side_score.py`: the helper; `colab_side_score.ipynb` (answers kept in Google Drive) and `colab_side_score_nodrive.ipynb` (one zip downloaded at the end) run it at commit `0bcf7c6`.
- The result, 912 of 918 Filter 1 outcomes the same: `data/tuning/side-checks/colab/README.md`.

Added to `tuning-study` on 2 December 2026 at the user's request, after every study result existed (D53's addition of that day).
