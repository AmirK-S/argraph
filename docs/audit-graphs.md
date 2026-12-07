# Audit of the two argument graphs

Date: 6 December 2026. Files audited: `data/thesis.ttl` and `data/pra.ttl` as committed in `8cbbf7c`, then revised. Nothing here was reviewed by a human; every item in both graphs stays `ag:Proposed`, except the two curator decisions in section 9.

How the audit was done. Each of the 31 quotes in the two graphs was read in its raw text with the surrounding paragraph (`../sources-raw/`). Each inference was then checked against three questions: does the source say what the inference needs, is the strongest reply or objection from the source base present, and is the attack of the right kind. The old and new graphs were solved, and every claim below about what changes a verdict was run on a copy of the graph.

## 1. Short answer

- The quotes are verbatim and correctly located. The problems are in how they were used: 11 of the 25 thesis quotes were cut before a qualifier, used on one side only, or used for more than the source says.
- "Undecided at all three links" was partly an artefact. At L1 it came from one encoding choice: a reply to one premise was made the contradictory of the whole objection. With that corrected and nothing else changed, the old graph gives L1, L2 and the main claim as unsupported.
- After revision the main claim is **unsupported**, not undecided. The reason is new and specific: every number that reaches "at least double" is a forecast conditional on full automation of AI research, and no source in the base says when that happens. L1 and L2 stay undecided, now for reasons that are in the sources. A hedged form of L1 is accepted.
- In the PRA graph the conclusion stays accepted, but the reconstruction overstated what the authors wrote in three places, and the "authors' reply" was the curator's.

## 2. thesis.ttl: defects found

### 2.1 Quotes read in context

| Quote | In context | Verdict |
| --- | --- | --- |
| p01 time horizon doubles every seven months | The abstract goes on to state the extrapolation as a condition ("If these results generalize to real-world software tasks"). It measures what systems can do, not how much faster people work. | Fair, but the old L1 hid the condition. |
| p02 performance much lower on messier tasks | The next sentence reports three experiments that "find little evidence" of slower trends on more realistic tasks, and then says a slower trend on real engineering work is not ruled out. | Cut before the reply and before the hedge. |
| p03, p04 RE-Bench at 2 hours and at 8 hours | One sentence and the next. Used on opposite sides. | Fair. |
| p05 environments less representative of real research | Section 6.3, as located. | Fair. |
| p06 the trial found a 19% slowdown | The authors list what the trial does not show, including that near-future systems will not speed developers up. | Quote fair. Used against a 2030 claim, which the authors rule out. |
| p07 developers not representative | From that same list. | Fair. |
| p08 developers likely more sped up in 2026 | The next sentence says the data are "only very weak evidence" for the size. That sentence was in the graph as p09, connected to nothing. | Quoted without its hedge. |
| p10 self-reported 1.4 to 2 times change | The figure is a change in the value of work. The source expects speed reports to overstate value. | Used for speed; it measures value. |
| p11 surveys not necessarily grounded in reality | The same paragraph gives the measured gap: people overestimated by 40 percentage points in the 2025 trial. The source still calls surveys useful. | Fair. The measured gap was left out. |
| p12 unclear how this translates to project level | Says "unclear". | Used to conclude that bottlenecks "defeat" the link. Overstated. |
| p13 less than $15 per paper | Quality was scored by the system's own automated reviewer. Section 8 of the same paper asks for manual checks before trusting results. | A cost figure used as evidence of usable output. Not supported. |
| p14 five of twelve experiments failed | About generated experiments failing from coding errors. | Used as a premise of a compute bottleneck. Wrong objection. |
| p15 compute needed halves every 8 months | Language-model pre-training, 2012 to 2023. | Fair as a pace. It is not the claim's comparator (frontier capability progress, 2020 to 2024), which no source measures. |
| p16, p17 compute contributed more; gains tied to compute scale | As located. | Fair. Both sources argue about progress at fixed or small compute, a narrower target than the main claim. |
| p18 software improves faster than research effort grows | A calibration inside a report conditional on full automation. | Fair. |
| p19 far from a proof | A disclaimer. The next sentence introduces the hardware objection. | Used as a reason for the other side. A disclaimer is not a reason. |
| p20 good chance bottlenecks bite only late | The post calls itself a rough research note with less confidence in its methods; its author defends the thesis at stake. | Fair, with the bias question recorded. |
| p21 highly sensitive to the production function | The paper finds substitutes under one specification and complements under the other. Its caveat was in the graph as p22, connected to nothing. | Used on the objection side only. The paper supports neither side. |
| p23 2 to 20 times faster in the discussed scenario | The scenario is full automation with a 900-fold increase in research labour; five researchers; no date. | Used as a forecast for 2030. Not supported. |
| p24 ideas harder to find | Not about AI. | Fair as an analogy. |
| p25 narrow and broad capabilities | "Capturing the possibility": a modelling distinction. | Used as a finding. Weak. |

### 2.2 Structural defects

1. **Claims about the graph instead of claims about the world.** Objections read "bottlenecks defeat the L2 transfer", replies "need not defeat the L2 transfer". No source says either. Worse, the pairs declared contradictory were not: "slowdowns do not establish failure" and "evidence does not warrant the transfer" can both be true.
2. **A reply allowed to attack more than it answers.** The reply about later tools answers the 2025 trial. It was encoded as the contradictory of the whole objection, so it also neutralised the arguments about messy tasks and long time budgets, which it does not address.
3. **L1 ran two steps together**: extending a trend to 2030, and carrying it from benchmark tasks to research work. One undercutter attacked both without saying which.
4. **Missing strongest reply (support side).** The METR authors' own external-validity experiments are the best answer in the base to the benchmark objection. Absent.
5. **Missing strongest objection (L3).** The notes said the step from a conditional forecast to a dated threshold was "a substantial curator extrapolation". The graph contained no attack on it.
6. **Sources used on one side only.** The Forethought interviews supplied the 2 to 20 times figure but not their first finding, that compute for experiments will likely be a bottleneck. Whitfill and Wu: see p21.
7. **Wrong kind of defeater.** A randomized trial (evidence against a speed-up) sat inside an "analogy" undercutter about benchmarks. Author disclaimers were used as attacks.
8. **Linked and convergent premises mixed.** The cost of generated papers was a joint premise of L2. L2 does not need it; it is a separate line of support.
9. **Two orphan propositions** (p09, p22) and one unused scheme node. Two of the 18 baseline sources were never used (AI 2027, the Epoch guest post).
10. **Provenance gaps.** Two source documents had no author or date, so their citation on the page was a bare title.

### 2.3 Scheme names and critical questions

- "Trend extrapolation" is not a Walton scheme. It is kept as a plain label for L1a and marked as such. L1b is an argument from example (generalisation from a sample); its critical question, representativeness, is exactly what `a1` asks.
- L3 was labelled expert opinion with three premises, of which one is a measurement. The label stays, because the conclusion stands or falls on the expert figures, but the decisive critical question was missing: what exactly did the experts assert? It is now `a10`.
- The external-validity objection was labelled "analogy". It is an objection from an unrepresentative sample. The disclaimer-based inference labelled "sign" is gone.
- The two rival accounts of past progress at L3 are abductive arguments and are now labelled so.
- PRA I1 was labelled "sign". It is a criticism of an argument from negative evidence (Walton's argument from ignorance): the test found nothing, so there is nothing. Its critical question is how thorough the search was.
- Scheme nodes exist once per arity (`sign1`, `expertOpinion3`) because SHACL checks premise counts. That is a constraint of the format, not a claim that these are different schemes. Each scheme node now lists its critical questions.

## 3. Is "everything undecided" a result or an artefact?

Both, depending on the link.

- **L1: artefact that happened to land on the right answer.** In the old graph, restrict the later-tools reply to the inference that uses the trial, and the objection wins: L1, L2 and the main claim become unsupported. Once the omitted METR reply is added, L1 is undecided again, this time because one sentence of the source gives both sides.
- **L2: genuine.** Interviewed researchers expect a compute bottleneck. An advocate's theoretical note says it bites only late. The single empirical estimate gives opposite answers under two specifications, and its authors cannot choose. There is no source-based reason to prefer either side.
- **L3: the old undecided hid a stronger defect.** The dispute about what explains past progress is genuine and stays undecided. But the step also needs the forecasts to apply to 2030, and nothing in the base supports that. An unanswered undercutter gives "unsupported", which is the accurate word: the case was never made, as opposed to made and contested.

A general point about the encoding. With no preferences, any objection paired with a contradictory reply comes out undecided, whatever the evidence. Three such pairs in a row guarantee an undecided main claim. So "undecided" in the old graph carried no information. In the revised graph each remaining symmetric pair is one where the sources themselves are two-sided.

## 4. Where the sources give a reason to prefer one side

| Conflict | Reason in the sources | Encoding |
| --- | --- | --- |
| `a7` self-reports against measurement | Same lab, same question: developers reported 20% faster and were measured 19% slower. A randomized measurement outranks a self-report. | Undercutter. Survey line is defeated. |
| `a9` generated papers | An independent evaluation outranks a system's own automated reviewer, and the system's authors ask for manual checks. | Undercutter. Cheap-papers line is defeated. |
| `a2` the 2025 trial and 2030 | The trial's authors list what it does not show. | Undercutter on the trial argument only. |
| `a8` benchmark trend on realistic tasks | None. The authors state both readings in one sentence. | Undecided. |
| `a4` compute bottleneck | None. Experts against an advocate's theory; the data fit both. | Undecided. |
| `a6` what explains past progress | Weak. Ablation experiments (measured) against a calibrated model whose authors call it far from a proof. But both sources argue about progress without more compute, and the main claim lets compute keep growing. The measured side does not transfer cleanly. | Undecided, with the reason recorded. |
| `a10` conditional forecasts | No reply exists in the base. | Undercutter, unanswered. |

No `ag:Preference` node was added. Where the sources justify a preference, the defeated inference rests on an unreliable link (self-report to fact, own score to quality), which is what an undercutter says. Where they do not, there is nothing to prefer.

*Later on 6 December 2026:* `a7` was re-encoded as a rebuttal decided by two source-based preferences, as the one worked preference case; it gives the same statuses as the undercutter above (`docs/modelling-notes.md`, `tests/test_preference_case.py`).

## 5. The three modelling choices that most change the verdict

1. **Treating the conditional forecasts as an undercutter of L3 (`a10`).** With it, the main claim is unsupported. Without it, undecided. Nothing else moves the main claim alone.
2. **No preference at the three rebuttals, under grounded semantics.** An undecided objection is enough to block a step. Prefer the reply at `a8` and L1 is accepted; prefer the objection and L1, then L2, are unsupported. At `a4`, preferring the objection makes L2 unsupported; preferring the reply is not enough while L1 is undecided. With all three replies preferred and `a10` removed, the main claim is accepted. One technical trap: under the default weakest-link ordering, a preference between two inferences changes nothing unless their quoted premises are ranked too. Under last-link the inference preference is enough.
3. **What a reply is allowed to attack.** Contradictory of the whole objection, or undercutter of the one argument it answers. This choice alone moved the old L1 from undecided to unsupported.

A fourth, smaller one: single-quote lines of support attached straight to a link claim bypass that link's main objection. Remove `a9` and L2 is accepted on the strength of a cost figure; remove `a7` and L1 is accepted on self-reports. As published, the cheapest route to accepting the main claim is to remove `a9`, `a5` and `a10`. Once the cheap-papers line is withdrawn, four objections must be answered (`a1` or `a7`, `a3`, `a5`, `a10`).

## 6. pra.ttl

### 6.1 Defects

1. **The reconstruction overstated the text.** "Weak evidence of safety" and "cannot establish low risk" are not in the paper. The paper says evaluations leave "substantial uncertainty" and that failed attempts "do not prove" absence. Not proving is weaker than weak evidence.
2. **The qualifiers were the curator's.** "Alone" and "with assumptions undocumented" do not appear in section 2.3, which states its limits without restriction ("can only establish lower bounds"). The text supports two readings.
3. **"Authors own reply" was not the authors' and not a reply.** The section 5.2 passage describes how the framework feeds safety cases. It answers no one.
4. **Clymer et al. were cast as objectors.** Their paper is from 2024, the PRA paper cites it as a safety-case method, and its position is compatible with I1 as bounded. An objection was built to be knocked down.
5. **The counter-attack defeated too much.** It undercut the inference that produced the exception, so the exception itself came out unsupported, although both sources accept it.
6. **An ambiguous quote.** "Maximum strength: strong" occurs 17 times in the raw text, so verification could not tell which rating was meant. It also dropped the condition attached to the rating (a large margin of safety).

### 6.2 Is the scope distinction fair to the paper?

As a charitable reading, yes. Two passages (sections 4.3 and 5.2) accept inability arguments, so the authors cannot mean that no evaluation ever supports a low-risk estimate. As a statement of what the paper says, no. The paper never draws the line between a "failed attempt" to show a capability, which proves nothing, and evaluation results "demonstrating a positive lack", which justify very low probabilities. The curator drew it and credited the authors.

### 6.3 Corrections

- The main claim now uses the paper's wording and says which qualifiers are the curator's.
- The unrestricted reading is a node of its own. The exception defeats it, with support from Clymer et al. and from the paper's own two passages.
- The exception is accepted. Only its application to I1 is cut, by a scope distinction labelled as curator reasoning and built from the conditions Clymer et al. list.
- The Clymer quote is unique, carries its condition, and is joined by the premise on elicitation that every inability argument must justify.

Result: bounded I1 accepted, unrestricted reading unsupported, exception accepted. Remove the scope distinction and I1 loses its support, as before. That dependence is real and is stated on the node.

### 6.4 One observation for the authors

Recorded in `data/pra.ttl` as `ex:elicitationObservation`, a curator note on the premise `ex:elicitation`, and exported in `data.json` (`notes`).

In the inference from "evaluations give lower bounds" to "a clean result does not establish low risk", the premise with the least public support is the frequency claim in section 2.3: "in practice, under-elicitation is likely to be the norm rather than the exception". Of the three premises it is the only one without a citation. It is also the one that sections 4.3 and 5.2 lean against, where evaluation results "demonstrating a positive lack of requisite capabilities" justify "extremely low-probability estimates". Both can hold, but only given a criterion for when a negative result is a demonstrated lack and not a failed attempt. Clymer et al. make that criterion a premise the developer must justify: that fine-tuning "reliably elicits" the capabilities tested.

Two things would strengthen the paper at this point. First, measured elicitation gaps: how often, and by how much, capabilities absent from pre-deployment evaluations were later drawn out by fine-tuning, scaffolding or users. That would turn "likely to be the norm" into a base rate. Second, a stated threshold in the workbook for when an evaluation result may lower a likelihood band, for example documented elicitation effort and a margin of safety.

## 7. What changed in the verdicts

| Proposition | Before | After | Why |
| --- | --- | --- | --- |
| L1 hedged (what systems can do on well-specified tasks by 2030) | absent | accepted | The trend step is separated from the transfer step; no source disputes the trend. |
| L1 (speed-up of real research tasks) | undecided | undecided | Before: an over-broad reply. Now: the source's own two-sided sentence on external validity. |
| L2 (usable research throughput) | undecided | undecided | Depends on L1, and the compute dispute is genuinely open. |
| Main claim | undecided | unsupported | The forecasts are conditional on full automation, undated, and unanswered in the base. |
| PRA I1, bounded | accepted | accepted | Wording corrected to the text. |
| PRA exception (inability arguments) | unsupported | accepted | It is held by both sources; only its application to I1 is cut. |
| PRA unrestricted reading | absent | unsupported | Defeated by the exception. |

Both orderings (weakest-link, last-link) give the same statuses.

## 8. Four notions, on real nodes

Each carries a one-line `rdfs:comment`.

- **Defeater.** Undercutting: `ex:a2` in the thesis (the trial's scope) and `ex:answer` in the PRA graph. Rebutting: `ex:a8`.
- **Burden of proof.** `ex:a3`. L2 is the proponent's step. The proponent must show that speed-ups get past the experiment-compute bottleneck; the objector only has to keep the question open. Undecided at L2 reads as "not shown".
- **Inference to the best explanation.** `ex:compOrigin`. Gundlach et al. explain measured efficiency gains by compute scale. The rival explanation is `ex:aiReturns`.
- **Underdetermination.** `ex:elasticityOpen`. One dataset, two specifications, opposite answers, and the authors cannot choose.

## 9. Two curator decisions

- **Withdraw** `ex:cheapPapers` (the cost of generated papers as support for L2). Recorded as `ex:reviewWithdrawCheapPapers`, decision `ag:Withdrawn`, rationale in `ag:rationale`. Enacting it changes no verdict and closes the bypass described in section 5.
- **Hedge** L1. `ex:L1hedged` is the wording the benchmark sources support, linked to the original by `prov:wasRevisionOf`. Recorded as `ex:reviewHedgeL1`, decision `ag:Hedged` on the original `ex:L1claim`.

Both are now recorded with the `ag:Withdrawn` and `ag:Hedged` outcomes, each with a rationale (see `docs/modelling-notes.md`). The withdrawn inference is left out of solving; the hedged item `ex:L1claim` stays as the contested step, with `ex:L1hedged` as the wording the curator asserts. No verdict changed.

## 10. Not resolved

1. *Resolved after the audit.* The seven quotes are now in `data/sources.yaml` and `docs/pra-notes.md`; the page text is generated from the data; the main claim and key steps are marked with `ag:mainClaim` and `ag:keyOrder`; withdrawn and hedged have their own outcomes.
2. **No source in the base disputes that the benchmark trend continues**, so L1a is unattacked. That is a gap in the base. I did not invent an objection.
3. **The comparator in the main claim is not measured by any source.** "The 2020 to 2024 rate of frontier capability progress" has no operational definition in the base. The time-horizon trend is the closest candidate.
4. **The two held-out sources were not used**, by design. The METR assessment of one lab is the kind of evidence that would answer `a10`: a direct measurement, limited to well-specified tasks. Its effect was not computed.
5. **Graded support is not represented.** A forecast with a disclaimer counts fully or not at all. Disclaimers are no longer used as attacks, so they now have no effect.
