# LLM extraction pipeline

An LLM proposes claims from a source, two checks test them, and every item waits in a queue for a human. Code in `src/argraph/pipeline/`, outputs in `data/extraction/`.

## Design

1. **Extract** (`argraph extract <source_id>...`). One `claude -p --model sonnet --output-format json` call per source, on one chunk of at most 40,000 characters cut at a paragraph break, run in an empty folder with no tools or settings. Prompt `extract-v1` gives the thesis and links L1 to L3 and asks for up to 15 claims, each with an exact quote (contiguous, at most 50 words), locator, link, stance and kind (measured, model, opinion, reported). Each item records model, prompt id and sha256, run id and timestamps.
2. **Verify, deterministic.** The quote must appear verbatim in `sources-raw/<id>.txt`, whitespace and typography normalised. If not: `failed: quote not found`, with a diagnosis (dehyphenation, case or punctuation, stitched, paraphrased, not in source). A found quote that stops mid-sentence at a line break gets a warning.
3. **Verify, LLM.** A different, adversarial prompt (`check-v1`) and model (`haiku`) read each claim with its quote and 450 characters of context each side, and return `entailed` or `not_entailed` with codes from the taxonomy below.
4. **Queue.** Every item goes to `queue.jsonl` as `verified`, `flagged`, `failed: quote not found` or `unchecked`; nothing is dropped. `argraph review-sample` draws 30 items (seed 20261206, stratified by status, shuffled) into `REVIEW.md`. Each run also writes `runs/<run_id>/extracted.ttl` in the `thesis.ttl` PROV-O format; it passes SHACL and `verify-sources`.

## Error taxonomy (fixed before the run)

| Code | The claim, compared with its quote |
|---|---|
| overstatement | is stronger or more certain (hedge dropped, "may" to "will") |
| quantifier_drift | changes a quantifier or number ("some" to "most", a figure dropped or altered) |
| scope_loss | drops a condition, population, setting, task type or budget |
| date_drift | changes, adds or drops a date or horizon |
| causal_upgrade | turns an association into a cause |
| stance_flip | points the other way for the assigned link |
| speculation_as_result | presents a guess, forecast or model output as a measurement, or the reverse |
| attribution_error | gives the authors a view they report from others, or the reverse |
| extrapolation | adds an inference or content the quote does not contain |
| link_mismatch | does not bear on the assigned link |
| quote_not_found | (deterministic layer) quote not in the source |

## The run (2026-12-06-r1)

10 sources, 141 claims proposed (12 to 15 each). For the three long PDFs the chunk covers 27 to 30% of the text; the seven others were read whole.

- **Quotes found verbatim: 141 of 141.** The deterministic layer failed nothing. 23 of 141 quotes stop mid-sentence at a PDF line break; the checker passed 14 of those 23.
- **Flagged by the checker: 53 of 141 (38%)**, from 2 of 15 (METR survey) to 10 of 15 (Davidson). Codes over the 53 flagged items (one item can carry several): extrapolation 21, quantifier_drift 13, scope_loss 10, overstatement 8, attribution_error 3, link_mismatch 3, stance_flip 1, date_drift 1, causal_upgrade 0, speculation_as_result 0.

Three caught errors, quoted exactly (source passage whitespace-normalised):

1. *quantifier_drift*, whitfill-wu-2025, Intro. Claim: "Google DeepMind's AlphaEvolve, an LLM-based agent, discovered algorithmic advances that reduced LLM training time, offered as an early example of AI accelerating AI research." Source: "AlphaEvolve is an LLMbased AI agent that discovered algorithmic advances that reduced LLM training time by 1% (Google DeepMind, 2025)." The quote is verbatim and ends one word before "by 1%".
2. *overstatement*, epoch-how-fast-algorithms. Claim: "Tom Davidson argues that researchers can extrapolate from smaller experiments". Source: "Tom Davidson challenges this,6 arguing that researchers might extrapolate from smaller experiments".
3. *attribution_error*, re-bench-2024, 2.1 Risks from AI R&D Automation. Claim: "The authors state that AI agents automating AI R&D could greatly increase skilled research labor and likely accelerate further progress, potentially causing a runaway feedback loop." Source: "The concern is that AI agents automating AI R&D could drastically increase the amount of skilled research labor available to AI developers, which would likely accelerate further progress, potentially leading to a runaway feedback loop of accelerating progress [19, 8, 9]". A concern cited from others becomes the authors' statement and supports L3.

The page shows the same three items in section 6, read from `queue.jsonl` through the ids in `caught-examples.txt`.

**What this shows.** With the text in context, the model copies quotes exactly, so a verbatim check is necessary but not enough. The errors sit in the gap between quote and claim. The quote is cut short or picked narrow, and the claim borrows from neighbouring sentences or drops a hedge, a quantifier or a number. The checker is also inconsistent about that gap. It flags "16 developers and 246 tasks" in a METR RCT claim as extrapolation, although the paper says it elsewhere. Yet it passes "Language models are already being used to accelerate AI research" from a quote that ends "...and are already". So `extrapolation` mixes claims that are true elsewhere in the source with claims the model made up. Only the human labels can split them.

## Second annotators (6 December 2026)

No human has labelled the 30-item sample yet. Three models from other families than the extractor and the checker labelled it blind (pipeline verdicts stripped): GLM-5.2 and DeepSeek V4 Flash through `scripts/second_annotators.py`, GPT-6.1 Sol through the Codex CLI with the same instruction. Each labelled the sample twice, under two standards:

- **passage**: does the source, read in context at that place, support the claim, with the same strength, scope and attribution, and is it filed under the right step?
- **quote**: does the quoted span alone carry every part of the claim? This is the checker's own rule.

Labels are in `data/extraction/annotators/{passage,quote}/`, the figures below in `annotators/agreement.json`, written by `scripts/annotator_agreement.py`. All figures are on the binary question "ok" versus "some error"; "majority" is two of three.

| | passage | quote |
|---|---|---|
| Items with an error, by majority | 7 of 30 | 23 of 30 |
| Checker flags confirmed | 3 of 15 | 13 of 15 |
| Checker passes with an error | 4 of 15 | 10 of 15 |
| Cohen's kappa, checker against majority | -0.07 | 0.2 |
| Fleiss' kappa among the three | 0.38 | 0.46 |
| Unanimous items | 20 of 30 | 21 of 30 |

**Reading.**

- Read in context, 7 of 30 claims have an error. The checker flagged 3 of the 7 and passed 4. Five of the 7 are filing errors (the claim is faithful but does not bear on the step it is filed under); two change what the source says. Those two were both passed by the checker: "Agents' observed progress is rapid at first but slows" where the source says this of two named models, o1-preview and Claude 3.5 Sonnet (re-bench-2024/06), and a condition `ϕ > 1` paraphrased as "ideas not getting harder to find" (whitfill-wu-2025/02).
- 12 of the checker's 15 flags are claims the three accept in context. The claim holds; the quoted span is too short to carry it alone. On the quote-only standard the three reject 23 of 30, and one of them (GPT-6.1 Sol) rejects 27 of 30, because a short span almost never names its own subject. The rule "judge against the quote alone" is under-specified, and the checker applied it unevenly.
- Weighted by the strata of the queue (53 flagged, 88 verified), the passage standard gives about 34 of 141 claims with an error and a checker recall of 0.31. With 15 items per stratum the intervals are wide: flag precision 0.2 (95% Wilson interval 0.07 to 0.45), miss rate 0.27 (0.11 to 0.52).
- The annotators are models too, and they agree with each other only moderately. Their majority is a second opinion, not ground truth.

**What I proposed from it.** Ask the check as separate questions: is the claim supported in context, is the quoted span sufficient, and is the claim filed under the right step. That is check-v2, in the next section.

## A second sample and check-v2 (6 December 2026)

`scripts/check_v2.py` and `data/extraction/check-v2/` (prompt hash in `FROZEN.json`, every figure in `results.json`).

- **Prompt.** check-v2 asks three questions per claim, each with its own yes or no: A, does the passage support the claim as written; B, is the quoted span alone enough; C, is the claim filed under a step and stance it bears on. I wrote it with the first sample's labels in view, ran it once on that sample, and froze it.
- **Second sample.** 30 other items from the 111 left in the queue, 15 verified and 15 flagged by check-v1, labelled blind by the same three annotators under both standards. The prompt was frozen before any item-level label on this sample was read. One slip: an early scoring call had printed aggregate counts from two annotators before the freeze record was written; `FROZEN.json` says so.
- **Runs.** check-v1 and check-v2 on `haiku` (Claude Code subagents, replayed) and on `qwen3.5-397b` (the annotators' API), in batches by source of at most 5 claims. Each ran once. One Haiku reply on the first sample left out an item and was asked again with the same prompt.

Against the annotators' majority, read in context:

| Sample | Checker | Errors flagged | Flags | Flags on accepted claims | Cohen's kappa |
|---|---|---|---|---|---|
| Second (9 errors) | check-v1, Haiku, as stored in the queue | 8 of 9 | 15 | 7 | 0.47 |
| Second | check-v1, Haiku, small batches | 8 of 9 | 18 | 10 | 0.32 |
| Second | check-v2, Haiku | 7 of 9 | 21 | 14 | 0.08 |
| Second | check-v1, Qwen | 8 of 9 | 19 | 11 | 0.28 |
| Second | check-v2, Qwen | 9 of 9 | 15 | 6 | 0.60 |
| First (7 errors), used to write check-v2 | check-v1, Haiku, as stored | 3 of 7 | 15 | 12 | -0.07 |
| First | check-v2, Haiku | 7 of 7 | 14 | 7 | 0.52 |
| First | check-v2, Qwen | 7 of 7 | 14 | 7 | 0.52 |
| Both (16 errors) | check-v1, Haiku, as stored | 11 of 16 | 30 | 19 | 0.20 |

**Reading.**

- The stored checker's result on the first sample did not repeat: 3 of 7 errors flagged, then 8 of 9. Over the 60 items its recall is 0.69 (95% Wilson interval 0.44 to 0.86) and 11 of its 30 flags are errors in context (0.37, interval 0.22 to 0.54).
- check-v2 fits the sample it was written on (7 of 7 on both models). On the second sample it does better than check-v1 on Qwen and worse on Haiku, where question C alone raises 15 filing flags. I have not adopted it; the pipeline runs check-v1.
- Question B says "no" on 25 to 28 of 30 claims whatever the model, so it separates almost nothing. A quoted span of 50 words rarely carries a claim alone.
- The annotators agree less on the second sample (Fleiss' kappa 0.27 in context, unanimous on 15 of 30) than on the first (0.38, 20 of 30). Their majority is a soft reference.
- The same prompt on the same model gave 15 flags in the stored run (batches of 12 to 15) and 18 in small batches. With one run each I cannot say how much of any difference in this table is noise.

**What follows.** Thirty items cannot rate a checker. Before changing it I would want a larger sample with human labels, and each configuration run several times.

## Limits

- The local CLI login had expired, so this run's answers came from Claude Code subagents on `sonnet` and `haiku`, fed through the pipeline with `--backend replay`. Prompts, hashes and parsing are identical, but the subagents carry Claude Code's system prompt. The CLI path is tested with mocks only; the real-call test (`ARGRAPH_LLM_TESTS=1`) has not run. Cost was not visible; wall time was 16 to 30 s per extraction and 28 to 57 s per check, ten in parallel (`runs/2026-12-06-r1/run.json`).
- The ten `extract.prompt.txt` files of this run contain the full text of their source, so they are not in the repository. Each `meta.json` keeps the prompt's SHA-256, and a pipeline run on the fetched sources writes the prompts again. The check prompts, which only carry the quotes and a window of text around each, are kept.
- Checker and extractor are from the same model family and may share blind spots. Three annotators from other families found errors the checker passed. A checker from another family was tried on the second sample (table above), once.
- "Flagged" is not "wrong" and "verified" is not "right": see the two sections above. No human label exists yet; the second annotators are models.
- One run, one chunk per long source, no repeat sampling: the numbers carry no variance estimate.
