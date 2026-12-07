# Live update: new evidence after the base graph

Two sources were held out of the base on purpose (`docs/source-notes.md`). On 6 December 2026 I fetched both again, saved the text under `../sources-raw/*-refetch-2026-12-06.txt` (the METR PDF too), checked every quote as an exact substring by script, and wrote each source as its own update file. The base files are never changed; an update only adds triples, and every new item is `ag:Proposed`.

```sh
argraph solve data/thesis.ttl --update data/updates/2026-10-08-epoch-can-ai-automate-epoch.ttl --update data/updates/2026-11-05-metr-anthropic-rd-accel.ttl --preferred
argraph build-site data/thesis.ttl --update <epoch file> --update <metr file> data/pra.ttl -o site/
```
`validate` and `verify-sources` take `--update` too. Tests: `tests/test_update.py`.

## What each source shows

**Epoch AI, "Can AI automate Epoch?" (8 October 2026).** Six models, one run each, on 11 tasks from Epoch's own work, graded by one person against Epoch rubrics. Frontier models "perform reliably on well-defined tasks" but "fail in the more open-ended aspects" (Introduction); they "treat flawed results as key findings" (Key findings). Only one task is research design. It is a single snapshot of a research organisation's work, not frontier model development, and the authors say it is not a general measure.

**METR, assessment of AI R&D acceleration at Anthropic (5 November 2026).** One measurement and several judgements. The measurement is a benchmark index for one lab's models, internal ones included: 1.9 times the earlier rate since October 2025 (95% interval 1.5 to 2.8; 1.1 to 2.9 across link functions; lower with all frontier models in the fit, 1.4 on one of two readings). The judgements are that a majority, "perhaps ≈80%", is due to AI, mainly through assistance rather than autonomous work, that training compute did not drive it, and that no bottleneck is visible for 12 months, with low confidence. Four METR staff (2.5 full-time equivalents), unpaid, worked from data Anthropic chose to share, mostly through two staff, with Claude in most of the analysis. Anthropic "redacted a majority of the evidence we found most informative", including METR's forecast for a future model.

## How they enter the graph

| Source | Adds | Critical question | Effect |
|---|---|---|---|
| Epoch | one argument for the objection a1 (benchmarks unrepresentative), one for the reply a8 (one task that newer models now pass) | none newly answered; a level gap, not a slower trend | none |
| METR | `measuredDoubling`, a new line of support for the main claim | does not answer a10 | none: the line is defeated (a17 below) |
| METR | objections a11 (one lab is not the frontier), a13 (well-specified tasks), a15 (attribution to AI), each with a reply from the same report (a12, a14, a16), no preference | representativeness, quantity measured, cause | would hold the line at undecided |
| METR | objection a17: the report's baseline is the lab's own rate from March 2024 to October 2025, not the 2020 to 2024 trend the claim names; no reply in any source | is the measurement compared with the baseline the conclusion names? | defeats the line |
| METR | objection a18: the rate is measured for about one year and the report looks 12 months ahead, while the claim runs to 2030; reply a19 from the same report (a permanent slope change, and redacted evidence of sustained acceleration), no preference | does the measured change hold over the period the conclusion covers? | would hold the line at undecided |
| METR | one argument for the compute reply a4 | none | none |
| METR | a curator note, `ex:redactionChoice`: redaction is not encoded as an objection, with its alternative in `data/variants/` | can the reader check the evidence? | none (computed on every build) |

METR only looks like an answer to "The forecasts assume full automation, with no date". It leaves the forecasts conditional and undated. It goes around them: a measured acceleration that, by the assessors' account, comes from AI assistance, not full automation. But the measurement compares the lab with its own recent past, not with the claim's 2020 to 2024 trend, and nothing in the base relates the two.

| | Before | After |
|---|---|---|
| Step 1 | undecided | undecided |
| Step 2 | undecided | undecided |
| Main claim | unsupported (all arguments defeated) | unsupported (all arguments defeated), also under last-link |

**How the verdict changed, and why.** The first version of this update (earlier on 6 December 2026) encoded three objections to the METR line and moved the main claim from unsupported to undecided. Two limits I had written in the line's own rationale were not encoded: the baseline mismatch and persistence to 2030. A hiring-committee review pointed out that the headline move rested on that omission. Encoding them, the persistence objection has a reply in the same report and stays undecided, but the baseline objection has none, so the METR line is defeated and the main claim stays unsupported. The update now moves no step. The main claim is held there by two objections without a reply, one per line of support: "The forecasts assume full automation, with no date" (the forecast line) and "The lab's earlier rate is not the 2020 to 2024 trend" (the METR line). Removing either one alone makes the main claim undecided; nothing else does (checked in `tests/test_update.py`).

Under preferred semantics the main claim is accepted in 0 of 128 preferred extensions; steps 1 and 2 are accepted in 64 and 32 of them (credulously accepted, not sceptically).

## Contested choices

- **The baseline objection has no reply.** The time-horizon trend (doubling about every seven months since 2019, possibly faster since 2024) is not one: it is frontier-wide and on another index, and the same METR report says the lab's earlier rate was below the frontier's. So whether the lab's 2024 to 2025 rate was above or below the 2020 to 2024 trend is unknown, and the ratio cannot be carried over. A source that measures the lab's rate, or the post-2025 frontier rate, against 2020 to 2024 on one index would answer it.
- **Persistence is read into the claim.** "By 2030 ... will at least double" is read as needing the doubled rate in place by 2030, so a doubling reached in 2026 counts only if it lasts. Under the other reading (reached at any point before 2030) the objection a18 would go, and the verdict would not change, because a17 still defeats the line.
- **Redaction is not an attack** (`ex:redactionChoice`, with the alternative in `data/variants/2026-11-05-metr-redaction-as-objection.ttl`). Redacted evidence makes METR's judgement uncheckable but gives no reason that the measurement is false, and the index itself is the least redacted part. The alternative adds an unanswered objection; the build solves it and exports the difference. Now that a17 defeats the line, the alternative changes no status. Without a17, it alone would decide between undecided and unsupported (checked).
- **No preference in the four answered pairs.** The report argues both sides of each.
- **"Around twice" counts towards "at least double".** A separate threshold objection would change nothing, because its reply is in the same report.
- **Left out:** the interviews and the 12x Slack self-reports (self-reports, held back by the worked preference at a7), and Epoch's "it cannot yet replace workers" (it gives no date, so it does not bear on a10).

## What to watch

Each crux the page lists carries `ag:watch` and `ag:watchUrl`, each page fetched on 6 December 2026. a10: Anthropic's R&D Automation Index (first published 3 December 2026, no fixed schedule). a11, a12 and a17: Epoch Capabilities Index (files updated as models are added, released models only). a18 and a19: Anthropic's Risk Reports, which state whether the lab's 2x threshold is crossed in each report. a13 and a14: Epoch Automation Reports (results added as models are released). a15 and a16: Anthropic's Risk Reports on automated R&D with METR's reviews (February and August 2026). I did not use METR's time-horizon page: it says it is no longer actively updated.
