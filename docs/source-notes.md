# Source notes

Data: `data/sources.yaml` (20 entries: 18 baseline, 2 held-out `update_candidate`). Raw text in `sources-raw/<id>.txt`; datasets in `sources-raw/data/`. Every quote was checked as an exact substring of its raw file (whitespace-normalised, all under 40 words).

## Gaps (weak evidence on one side)

- L1 supports side: the only support is capability trend (metr-horizons-2025, not a speed-up measure) and self-reports (metr-survey-2026-05). The one strong field measurement (RCT) is negative and the 2026 re-run is unreliable. No clean, randomised, post-2025 speed-up estimate for AI researchers exists in this set.
- L2 is the thinnest link: evidence is expert interviews (five or few), one contested elasticity estimate (whitfill-wu-2025) and argument posts. Nothing measures human oversight cost, data limits or serial-time limits directly; these bottlenecks are only named in passing.
- L3 supports side relies on a model (davidson-eth-sie-2025) and a judgement forecast (ai2027). Both are conditional on full automation and not measured outcomes.
- No first-party lab uplift data is in the base: Anthropic's own system cards and internal data were not fetched; the only lab-level evidence is METR's redacted assessment (held out).
- Epoch's own compute-bottleneck critique (cited by Davidson) was not fetched.
- Datasets: Epoch's algorithmic-progress data has no dedicated CSV that I found; `all_ai_models.csv` is the general models table, not the paper's data. Licences for METR repos and several reports not shown.
- Bloom et al. is the NBER working-paper version (2017); the 2020 journal version was not fetched.

## Candidate "new evidence arrives" updates

1. **metr-anthropic-rd-accel-2026-11** (METR, 2026-11-05). Strengthens L3: estimates a lab improving capabilities on well-specified tasks at about twice its historical rate, mostly attributed to AI, with no clear bottleneck seen. Caveats: single lab, mostly redacted evidence, benchmark-based. Directly tests the "at least double" threshold, and also updates L2 (bottlenecks) as mixed.
2. **epoch-can-ai-automate-epoch** (Epoch AI, 2026-10-08). Weakens L1 and L2: frontier models do well on well-defined tasks but lack judgment on open-ended research design. Caveats: 11 tasks from Epoch's own work, not lab model development.

Both were added on 6 December 2026 as update files; what they turned out to show, and how they were modelled, is in `docs/live-update.md`.

Also available if a third update is wanted: economics-recursive-self-improvement (2026-09-14, in the baseline set).
