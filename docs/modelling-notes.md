# Modelling notes

These are proposed reconstructions, not approved assessments. Every graph resource carries `ag:Proposed`, except the two curator decisions below (`ag:Withdrawn`, `ag:Hedged`). I signed those two decisions on 7 December 2026: each review record is `ag:Approved` by a second review that names me and the time. The propositions and inferences themselves are still `ag:Proposed`. No axioms or strict rules were added; two preferences were added for one worked case (`a7`, below). Library code and raw sources were left unchanged. Both graphs were revised on 6 December 2026 after an audit; the defects found and the reasons for each change are in `docs/audit-graphs.md`. This file describes the graphs as they are now.

Scheme labels are Walton-style descriptions, not implementations of a scheme logic; where no Walton scheme fits, the label says so. A scheme node exists once per arity because SHACL checks premise counts. Each scheme node lists its critical questions as `ag:CriticalQuestion` nodes, and each conflict points to the one it raises with `ag:raisesQuestion`; `ag:comment` on the conflict says how the question applies here. `argraph query open-critical-questions` lists the questions no conflict raises (docs/DESIGN.md, Critical questions).

## Thesis reconstruction

`data/thesis.ttl` contains 53 propositions (37 quoted, 16 written by the curator), 22 defeasible inferences (21 solved, one withdrawn), 10 conflicts (9 solved), 2 preferences, 29 critical questions and 18 source documents. Every quoted proposition carries an evidence kind (`ag:evidenceKind`). The two held-out update documents are excluded. Quotes represent what authors report, not independent endorsement.

The chain has four steps, because L1 needs two:

| Step | Inference | Conclusion |
| --- | --- | --- |
| L1a | `L1trend` | Hedged L1: by 2030, systems can carry out well-specified research-engineering tasks that take experts days or weeks |
| L1b | `L1` | L1: by 2030, AI systems substantially speed up tasks needed for frontier AI research |
| L2 | `L2` | Task speed-ups translate into higher usable research throughput |
| L3 | `L3` | Main claim |

Default weakest-link grounded results (last-link gives the same):

| Proposition | Status | Why |
| --- | --- | --- |
| Hedged L1 | accepted | The trend step is unattacked: no source in the base argues that the trend stops. |
| L1 | undecided | The benchmark authors' limits (`a1`) against their own external-validity experiments (`a8`). One sentence of the source gives both sides. |
| L2 | undecided | Rests on L1, and the compute-bottleneck objection (`a3`) and its reply (`a4`) have no source-based preference. |
| Main claim | unsupported | The forecasts in L3 are conditional on full automation and undated (`a10`); no reply in the base. The dispute on what explains past progress (`a5`, `a6`) is also open. |

"Unsupported" is not "rejected". No argument concludes that the claim is false. It means that no argument for it survives: the step to a dated doubling was not made by the sources.

Two weak lines of support are defeated because of a source-based preference: self-reports against a randomized measurement (`a7`, a rebuttal decided by two `ag:Preference` nodes, the worked case below), and a system's own scoring against an independent evaluation (`a9`, an undercutter). The reply about later tools (`a2`) undercuts only the argument from the 2025 trial, because that is all it answers.

### Contested choices

- **`a10` is an undercutter.** It succeeds whatever the ordering, and it is the only conflict whose removal changes the main claim (to undecided). A reader who thinks partial automation already gives a doubling would want a reply here; none was found in the base. The closest material is the METR extrapolation to month-long software tasks within five years, which is conditional and about software tasks.
- **No preference at `a8`, `a4`, `a6`.** Under grounded semantics an undecided undercutter blocks a step, so these three choices carry L1 and L2. Preferring the reply at `a8` accepts L1. Preferring the objection at `a8` or `a4` makes the link unsupported. At `a6` the measured side (ablations) is not preferred over the model, because both sources argue about progress without more compute and the main claim lets compute grow.
- **A preference must cover premises under weakest-link.** With the default ordering, preferring one inference to another changes nothing unless the quoted premises are ranked as well. Under last-link the inference preference is enough. Anyone adding `ag:Preference` nodes should add both kinds or state the ordering.
- **Objections and replies are claims about the world**, for example "experiment compute binds" against "experiment compute does not bind until late". Each pair declared contradictory is a real pair of contraries. The format has only symmetric contradiction, so a weaker reply ("this does not settle it") has to be an undercutter of a specific argument, as in `a2`.
- **Direct lines of support bypass a link's main objection.** `surveySupport` (through `surveySign`) and `cheapPapers` conclude a link claim from one quote. Each is held back by one conflict. As published, removing `a9`, `a5` and `a10` accepts the main claim; with the withdrawal below (`cheapPapers` and its objection `a9` are out of the solved graph), four conflicts must go (`a1` or `a7`, `a3`, `a5`, `a10`).
- **Disclaimers have no effect.** "Far from a proof" and "relies on intuitive judgment" are not attacks. The format has no graded support, so a hedged forecast counts fully or not at all.
- **The comparator is undefined.** No source measures "the 2020 to 2024 rate of frontier capability progress". The pace quote in L3 is about language-model pre-training from 2012 to 2023.

Four notions are named on nodes in a one-line `rdfs:comment`: undercutting and rebutting defeaters (`a2`, `a8`), burden of proof (`a3`), inference to the best explanation (`compOrigin`), underdetermination (`elasticityOpen`).

## Worked preference case: `a7`, randomised measurement over self-report

Until 6 December 2026 every judgment of relative strength in the published graphs was an undercutter, which wins by form, so the ordering code ran on the toy graph only. `a7` is now the one worked case where a preference decides.

- **The two sides.** `surveySign` concludes from the survey's self-reports (p10) that developers using AI tools are actually sped up (`surveySpeedup`); `surveySupport` then generalises that to research tasks (L1). `trialMeasurement` concludes from the randomised trial (p06) that they are not: measured, they were slower (`measuredNoSpeedup`). `a7` declares the two conclusions contradictory, so each argument rebuts the other.
- **The preferences and their reason.** `prefTrialRule` prefers `trialMeasurement` to `surveySign`; `prefTrialPremise` prefers p06 to p10. Both carry `ag:rationale` and `ag:groundedIn` the two quotes that justify them: the survey authors' "survey results are not necessarily grounded in reality" (p11), and the trial's own self-estimate, 20% faster, against its measurement, 19% slower (p28 with p06).
- **Why two.** Under weakest-link (the default) an argument is strictly weaker only if both its premises and its defeasible rules are weaker under the Elitist comparison, so the inference preference alone leaves a mutual defeat and an undecided dispute. Under last-link the inference preference alone is enough. `tests/test_preference_case.py` checks each of these.
- **Same verdict.** With both preferences the measurement's rebuttal defeats the survey argument and the reverse rebuttal fails, so `measuredNoSpeedup` is accepted, `surveySpeedup` rejected and the survey line OUT. The old undercutter encoding, rebuilt in the test from its Turtle, gives the same status to every proposition the two graphs share, under weakest-link and last-link, with and without the updates.
- **What it costs.** The preference is an input, not a conclusion: its grounds are shown, not solved, so switching p11 or p28 off in the sandbox does not remove it. And the two answers are a year apart (the trial is early 2025, the survey 2026); treating them as one question is the curator's choice, as it was in the undercutter. The gap map shows it: "Does the study's setting match the hypothesis?" is open on `trialMeasurement`.

## Curator decisions: withdrawn and hedged

Two decisions are recorded with the vocabulary's `ag:Withdrawn` and `ag:Hedged` outcomes. Each is a review (`ag:decision`) with a required `ag:rationale`, and the reviewed item carries the same `ag:curationStatus`. Both reviews are written by the analyst and attributed to `ex:curator`; a human reviewer should replace them when the decisions are signed.

| Decision | Target | Review | Effect |
| --- | --- | --- | --- |
| Withdrawn | `ex:cheapPapers` | `ex:reviewWithdrawCheapPapers` | The inference is left out of solving, like a declined item, but stays on the record with its reason. No verdict changes (checked: L1 and L2 undecided, main claim unsupported, before and after). |
| Hedged | `ex:L1claim`, narrowed to `ex:L1hedged` | `ex:reviewHedgeL1` | The curator asserts `ex:L1hedged` (`prov:wasRevisionOf ex:L1claim`). `ex:L1claim` stays in the graph and is still solved, as the contested step that L2 needs. SHACL requires a hedged item to have such a replacement. |

The page lists both under "Claims I withdrew or narrowed" in section 3, each with its rationale. Still missing: a status on the review itself (proposed or signed) tied to the item's status, so that a recommendation can be told from an enacted decision. Today both reviews keep `ag:Proposed`.

## Main claim and key steps

The graph names its main claim and its steps: `ag:keyOrder` (1, 2, ...) on each key proposition, and `ag:mainClaim true` on the one main claim, which must carry the highest order. SHACL checks that orders are distinct, that exactly one main claim exists, and that it is last. The thesis marks `L1claim` (1), `L2claim` (2) and `main` (3); the PRA graph marks `main` only. The site and the sensitivity analysis use these markers, so the main claim no longer depends on id order. A graph with no marker falls back to a structural guess (concluded, not used as a premise, not in a conflict).

## PRA reconstruction I1

`data/pra.ttl` reconstructs one inference: a clean benchmark, evaluation or red-team result, taken alone and with its assumptions undocumented, shows only that a capability was not elicited and does not by itself establish that risk is low. It has 13 propositions (8 quoted, 5 written by the curator), 6 defeasible inferences and 3 conflicts.

The paper's text supports two readings of section 2.3, and the graph shows both:

| Proposition | Status |
| --- | --- |
| I1, bounded reading (main) | accepted |
| Unrestricted reading (no evaluation ever supports low risk) | unsupported |
| The inability exception (an evaluation with reliable elicitation and a margin of safety can support a low-risk claim) | accepted |
| The exception applied to I1 | unsupported (argument OUT) |
| Scope distinction | accepted |
| Eight quoted statements | accepted |

The exception is held by Clymer et al. and by the PRA authors (sections 4.3 and 5.2). It defeats the unrestricted reading. It does not reach the bounded reading, because of a scope distinction: a clean result taken alone lacks the premises an inability argument needs.

The decisive contested choice is that scope distinction. It is curator reasoning, labelled as such. The authors do not state it, and the passage it draws on is not written as a reply to anyone. It is encoded as an undercutter of the application step, so it succeeds whatever the ordering. Removing `answer` makes the application stand and I1 unsupported, not rejected. The qualifiers "taken alone" and "assumptions undocumented" in the main claim are also the curator's; section 2.3 states its limits without them.

One premise is weaker than the format can show. The frequency claim "under-elicitation is likely to be the norm" has no citation in the paper. An ordinary premise is accepted unless attacked, and no source in this small base attacks it, so it counts the same as the cited premises. The audit raises it as the observation for the authors, now recorded in the graph as a curator note on that premise (`ex:elicitationObservation`, kind `ag:ObservationForAuthors`), worded as a question and citing the four passages it rests on with their locators; it is exported in `data.json` under `notes`. Each quoted premise also carries an evidence kind; all eight PRA quotes are analysis except Clymer et al.'s strength rating, an expert judgement.

## Provenance and checks

Every source document records the SHA-256 of the untouched raw file and a relative local-copy path. Where PDF extraction inserted line breaks, `ag:quote` keeps the exact raw substring so the literal verifier passes; whitespace normalisation reproduces the catalogue quote. No words or punctuation were changed. Display text keeps the catalogue formatting; where a quote starts mid-sentence, its subject is supplied in square brackets in `ag:text` only.

Quotes present before the audit come from the first extraction run (`ex:extraction`). Quotes added during the audit come from a second run (`ex:auditExtraction`). All ten added to the thesis graph are in `data/sources.yaml`, and the three added or extended in the PRA graph are in `docs/pra-notes.md` (section I1). All were located in the raw text by script.

The Clymer rating quote now includes the sentence that follows it, so it matches one place in the raw text; "Maximum strength: strong" alone matches 17. The premise on fine-tuning occurs in two places with the same wording (section 2.2 and the box in section 5.2).

Both files pass SHACL and `verify-sources`: 37 thesis passages and 8 PRA passages verified, with no missing local copies. Both were solved with weakest-link and last-link grounded semantics. The test suite passes (171 passed, 1 skipped with `pytest -m ""`, about 2 minutes; the default run deselects the 31 slow tests and takes about 6 s; 6 December 2026). Commands were run with `UV_NO_EDITABLE=1`. Sensitivity figures in this file and in the audit come from solving edited copies of the graphs; the source graphs are not overwritten by solving.
