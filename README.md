# argraph

An argument graph for one AI risk claim, built from public sources and evaluated with a restricted ASPIC+ semantics.
Claims, evidence, objections and replies are stored in RDF with PROV-O provenance, checked with SHACL, and solved as a Dung framework under grounded semantics.
An LLM pipeline proposes claims from sources, two checks test them, and nothing enters the graph without a recorded review.

Live page: <https://amirk-s.github.io/argraph/>

## The result

- Main claim: "By 2030, AI systems doing AI research will at least double the rate of frontier AI capability progress, compared with the 2020 to 2024 trend." It comes out **unsupported**, as it did before the October and November 2026 sources were added. The update adds a measured line of support from METR, and a limit stated in the same report defeats it.
- Two objections that no source answers hold the claim there, one on each line of support: "The forecasts assume full automation, with no date" on the line through steps 1 and 2, and "The lab's earlier rate is not the 2020 to 2024 trend" on the METR line, which bypasses the steps. Taking out either one alone makes the claim undecided. Taking out up to three objections or replies, in any combination, never makes it accepted.
- Under preferred semantics the main claim is accepted in 0 of 128 preferred extensions; steps 1 and 2 in 64 and 32.
- A second graph reconstructs one inference from "Adapting Probabilistic Risk Assessment for AI" (Wisakanto et al., 2025). It comes out accepted, and it rests on the one premise of three that has no citation (`docs/audit-graphs.md`, section 6.4).

"Accepted" describes this encoding under these semantics. It is not a statement that the claim is true.

## Numbers

All figures come from the files named in the last column, as of 7 December 2026.

| What | Figure | Where |
|---|---|---|
| Tests, all | 178 passed, 1 skipped (the real LLM call, needs `ARGRAPH_LLM_TESTS=1`), 2 to 6 minutes on my runs | `uv run pytest -m ""` |
| Tests, default run (slow ones deselected) | 146 passed, 1 skipped, about 6 s | `uv run pytest` |
| Differential cases against py_arg 2.0.2 and a brute-force oracle | 1,600: 400 Dung frameworks (grounded and preferred), 300 ASPIC+ theories under 4 settings | `tests/test_differential.py` |
| Browser sandbox against the Python solver | 1,328 cases, all identical (thesis 1,052, PRA 128, toy 140, transposition 8) | `tests/test_sandbox.py` |
| Source passages verified word for word against local copies | 70: 62 in the main graph with its two updates (60 quoted by propositions, 2 cited by a curator note), 8 in the PRA graph | `argraph verify-sources` |
| Public sources | 20 for the main claim (18 in the base, 2 held out for the update); 2 for the PRA graph | `data/sources.yaml`, `data/pra.ttl` |
| Main graph after the update | 85 propositions, 34 inferences, 99 arguments | `site/data.json` |
| Pipeline run 2026-12-06-r1 | 10 sources, 141 claims proposed | `docs/pipeline.md` |
| Quotes found verbatim | 141 of 141 | `docs/pipeline.md` |
| Claims flagged by the checker | 53 of 141 (38%) | `docs/pipeline.md` |
| Error codes on the 53 flagged | extrapolation 21, quantifier drift 13, scope loss 10, overstatement 8, attribution 3, link mismatch 3, stance flip 1, date drift 1 | `docs/pipeline.md` |
| Thesis quotes misused in the first draft, found by the audit | 11 of 25 | `docs/audit-graphs.md` |
| Checker against three blind second annotators (other model families), two samples of 30 | in context: 3 of 7 errors flagged on the first sample (Cohen's kappa -0.07), 8 of 9 on the second (0.47), 11 of 16 over both | `data/extraction/annotators/agreement.json`, `data/extraction/check-v2/results.json` |
| A rewritten check (three questions), second sample | better than the original on Qwen (kappa 0.60 against 0.28), worse on Haiku (0.08 against 0.32); not adopted | `data/extraction/check-v2/results.json` |
| Human labels on the same 30 items | 0 of 30 | `data/extraction/REVIEW.md` |

## How to reproduce

Requires [uv](https://docs.astral.sh/uv/). Python 3.12 is installed by uv if needed.

```sh
uv sync                                   # rdflib, pyshacl; dev: pytest, python-argumentation
uv run pytest                             # fast tests, about 6 s
uv run pytest -m slow                     # site build with preferred semantics, browser and py_arg parity: about 2 min
uv run pytest -m ""                       # everything
uv run python scripts/fetch_sources.py    # download the public sources into ../sources-raw/ and check their hashes
uv run argraph solve data/toy.ttl         # validate, build arguments, print labels and a report
uv run argraph solve data/toy.ttl --ordering last-link --out run.trig
uv run argraph query list                 # the 11 named queries (competency questions)
uv run argraph query failed-attacks data/toy.ttl
uv run argraph query diff-runs run1.trig run2.trig
uv run argraph validate data/pra.ttl      # SHACL
uv run argraph verify-sources data/toy.ttl  # re-hash local copies, check each quote
uv run argraph export-aif data/toy.ttl    # AIFdb-style JSON
```

The main graph with the two updates:

```sh
uv run argraph solve data/thesis.ttl \
  --update data/updates/2026-10-08-epoch-can-ai-automate-epoch.ttl \
  --update data/updates/2026-11-05-metr-anthropic-rd-accel.ttl
```

The public page:

```sh
uv run argraph build-site data/thesis.ttl \
  --update data/updates/2026-10-08-epoch-can-ai-automate-epoch.ttl \
  --update data/updates/2026-11-05-metr-anthropic-rd-accel.ttl \
  data/pra.ttl -o site/
```

Open `site/index.html` directly, or run `python3 -m http.server 8000 --directory site` and open <http://localhost:8000>. No server code and no login. Each `--update` file adds evidence on top of the base graph without changing it; the page shows both states and a switch between them (`docs/live-update.md`).

The extraction pipeline: `uv run argraph extract --help` and `uv run argraph review-sample --help` (`docs/pipeline.md`).

If `uv run argraph` reports `No module named 'argraph'` on macOS, the folder is probably synced by iCloud, which hides the editable install's `.pth` file, and Python 3.12+ skips hidden `.pth` files. Use `UV_NO_EDITABLE=1 uv run ...`.

## Where to read

- `docs/DESIGN.md`: competency questions, vocabulary, SHACL rules, semantics, what was rejected and what it costs.
- `docs/pipeline.md`: the LLM pipeline, the error taxonomy fixed before the run, three caught errors quoted exactly.
- `docs/audit-graphs.md`: the audit of both graphs, what changed and why, the PRA observation.
- `docs/modelling-notes.md`: contested modelling choices and what each one does to the verdict.
- `docs/live-update.md`: the two later sources and what they moved.

## Limits

- A restricted ASPIC+ fragment, not the full framework: symmetric contrariness only, grounded labels only, no attacks on preferences, construction capped at 5,000 arguments. Details in `docs/DESIGN.md`, section 3.
- No graded support. A hedged forecast counts fully or not at all.
- Every graph item is still marked proposed. No domain expert has reviewed the graphs.
- One pipeline run, one chunk per long source, no repeat sampling, so no variance estimate. The extractor and the checker come from the same model family. The run's answers were replayed from subagents because the local CLI login had expired; prompts, hashes and parsing are identical (`docs/pipeline.md`).
- The extraction prompts contain the full text of each source, so they are not in this repository. Each `meta.json` keeps the prompt's SHA-256, and a pipeline run on the fetched sources writes the prompts again.
- The checker is unreliable at this sample size: against three second annotators from other model families it flagged 3 of 7 errors on one sample of 30 and 8 of 9 on another, and 19 of its 30 flags are claims they accept in context. A rewrite of the check did not hold across models (`docs/pipeline.md`). No human has labelled either sample.
- The AIF export is round-tripped on the toy graph only. No third-party tool (OVA, AIFdb, TOAST) has read it.
- Audience exports (a policy brief, a journalist Q&A) are not built. The page prose is generated from the graph data.
- The raw source texts are kept outside the repository, in `../sources-raw/`. Without them, `verify-sources` reports the passages as skipped and the three tests that re-read the texts skip with a message; everything else runs from a fresh clone. `scripts/fetch_sources.py` downloads the sources and writes a copy only when its sha256 matches the one recorded in the graph. A re-extracted PDF or a changed page usually differs; the script then keeps the new text beside the expected path and reports how many quotes it finds in it.
