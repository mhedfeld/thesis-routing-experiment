# Which Model for Which Task? Experiment data

Experiment data and code for the bachelor's thesis *Which Model for Which Task? Comparing Ways of Choosing the AI Model for Image and Video Ads* (Maurice Hedfeld, CODE University of Applied Sciences, Software Engineering, 2026).

The experiment compares four ways of choosing the image or video model for an ad task in caite: a fixed default (A), the current rules (B), a language model agent that picks from model descriptions (C) and a second fixed model, GPT Image 2.5 Sunburst (S). This repository holds everything needed to check or repeat the analysis in Chapter 6 of the thesis.

| File or folder | Content |
|:--|:--|
| `tasks.json` | The 54 tasks with full request text, attachments and settings |
| `model_cards.md`, `router_prompt.md` | Model descriptions and prompt given to the agent |
| `router_batch_*.json`, `router_out_1.json` to `router_out_5.json` | Tasks as sent to the agent, and its choices with its reasons |
| `router_stability/` | The three repeated calls of the agent and the call with neutral model names |
| `build_jobs.py`, `build_jobs_b2.py`, `build_jobs_s.py` | Job builders for batch 1, batch 2 and the fixed alternative |
| `jobs_all.json`, `choices.json` | All 156 jobs with their random codes; the model chosen per task and approach |
| `runner_prompt.md`, `jobs_*.json` | The written instruction the jobs were run with, and the job batches |
| `records/`, `outputs/` | One record per job (model, credits, seconds, status) and the generated files, named by job code |
| `checklist.md`, `rater_prompt.md`, `rate/`, `rate_*.json` | Rating checklist, rater instructions and the blind rating material |
| `ratings/`, `ratings_s/`, `ratings_retest/` | Scores of the AI raters (`r1` first rater, `r2` second rater); second rating of 22 results |
| `c5_revision/` | Second rating of criterion C5 under its revised wording: instruction, batches and points |
| `human_rating/` | The local rating page used by the human rater (open `index.html` in a browser) |
| `ratings_human/ratings_ena_vranac_sample.json` | The human rating of a sample of 77 results, as exported by the rating page |
| `audio.json` | Audio track and mean volume per video (criterion C6) |
| `analyze.py`, `results.json` | Analysis script and all numbers reported in Chapter 6 |
| `*_backup.json`, `*_before_*.json`, `analyze_batch1.py`, `results_batch1.json` | Earlier states of the files, kept for traceability |
| `refs/` | Reference images used as attachments; not published, see `refs/README.md` |

To repeat the analysis: `python3 analyze.py` (Python 3, standard library only) writes `results.json`.

Notes:

- The ratings in `ratings/` are by two vision-language models (Claude Opus and Claude Sonnet). The human rating covers a sample of 77 of the 155 results and is reported separately in Section 6.6 of the thesis; `analyze.py` does not use it.
- Time per job is wall-clock time measured by polling. One video job (G2634, task V04) was rejected by the provider's safety filter and is scored 0.
- Credits are caite credits at the prices of the time of testing.
