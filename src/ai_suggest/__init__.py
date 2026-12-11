"""
AI suggestions for every plant, through model profiles (D56;
docs/04-ai-suggestions-proposal.md).

Screen 3's AI first pass (route A, D26) used to come from a Colab notebook,
copied into the testbed's database by scripts/import_plausibility_scores.py.
This package lets the running backend make the same suggestions for whichever
plant is loaded, with whichever model the active profile names:

- profiles.py   the profile list (data/ai/profiles.json, not committed) and its checks
- keys.py       API keys, looked up by name: the environment, then a secrets file
                outside the repository; never stored in a profile, the database or git
- schema.py     the answer's JSON Schema, matching the frozen OUTPUT_SHAPE
- client.py     one OpenAI-compatible client (standard library only, since
                requirements.lock is frozen), with retries for the connection only
- store.py      the run history in the plant's own database, and the D26 rules
                for putting a run's answers on the cards
- runner.py     a run in the background, one card at a time

The prompt, the parsing, the rubric rules and the one retry are the frozen ones
in src/plausibility/prompt.py, imported and never edited, so every model is
held to the same rules and fills the same card fields.
"""
