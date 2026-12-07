# Reading notes: "Adapting Probabilistic Risk Assessment for AI"

Wisakanto, Rogero, Casheekar, Mallah (CARMA). arXiv 2504.18536.

## 0. Provenance

- Version read: v3, submitted Wed 2 Jul 2025 16:26:45 UTC (v1 25 Apr 2025, v2 26 Jun 2025). HTML page header: "arXiv:2504.18536v3 [cs.AI] 02 Jul 2025".
- License on the abstract page: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). HTML page also shows "License: CC BY 4.0".
- Fetched 2026-12-05 from https://arxiv.org/html/2504.18536 (HTML), https://arxiv.org/abs/2504.18536 (abstract page), https://arxiv.org/e-print/2504.18536 (LaTeX source, gzip dated 3 Jul 2025, matches v3), and https://pra-for-ai.github.io/pra/ (project site, read only for context; it names the workbook "v0.9.1-alpha").
- Raw text: `sources-raw/pra-for-ai-v3.txt` (plain text from the HTML, with `[[S2.SS3.p3.1]]` style markers kept from the HTML element ids). LaTeX source unpacked as data in `sources-raw/pra-latex/src/` (nothing from it was run).
- Locators: "§2.3 p3" means section 2.3, paragraph 3 as numbered by the arXiv HTML ids (`S2.SS3.p3`). The HTML numbering counts every paragraph element, including short lead-in paragraphs, so it may differ by one or two from what a reader counts in the PDF. Every locator below also gives the HTML id so it can be searched in the raw text file. Appendices are cited as "App. L" etc.
- Verification: every quote marked `{P}` in the source of this file was checked by script (`sources-raw/verify_quotes.py`) against (1) the LaTeX source and (2) the HTML text, after normalising whitespace, quote marks, dashes and LaTeX markup. The tag after each quote says where it was found. Quotes from other works carry their own tag and were checked against the text fetched from that work. Quotes were chosen to contain no inline citation.

## 1. Section map

1. Introduction (§1 p1 to p22): why AI risk assessment is hard (p1 to p4), current methods and their limits (p5 to p7), PRA lessons from high-reliability industries and coarse bands for novel events (p8 to p11), three challenges, adaptation and the three advances (p12 to p16), framework overview (p17 to p21), roadmap (p22).
2. The AI Risk Assessment Landscape.
   - 2.1 Introduction: parallels and differences with PRA of engineered systems.
   - 2.2 Fundamental challenges: Rumsfeld matrix (Table 1), assessment domains.
   - 2.3 Limitations of current methods: benchmarks, evaluations, red teaming, RSPs, safety cases, audits, common limitations, "common myopia".
   - 2.4 Adapting established PRA: track record, assurance levels, why extension is needed.
3. A Framework for AI Probabilistic Risk Assessment: 3.1 aspect-oriented hazard analysis (taxonomy, bottleneck, competence-incompetence, aspect interaction); 3.2 risk pathway modeling (societal threat landscape, prospective risk analysis, propagation operators, focused aggregation); 3.3 uncertainty management (classification heuristics, scenario decomposition, intensity rubrics HSL and LL, uncertainty tracing, recalibration).
4. The workbook tool: 4.1 structure; 4.2 assessment maturity levels (AML); 4.3 assessment process (scenarios, HSL 1 to 6, LL 0 to 8, entry log); 4.4 outputs (risk level 0 to 9, report card, output log).
5. Discussion: 5.1 methodological contributions and reviewer reception; 5.2 practical utility (standards, harmonizing with red teaming and safety cases, GCRs, stakeholders); 5.3 limitations and constraints; 5.4 future research.
6. Conclusion.
Appendices: A comparison of methods; B aspect taxonomy; C propagation operators; D capability levels; E domain knowledge levels; F risk detail table; G analytical techniques; H AML protocols; I system information; J focused aggregation; K harm severity levels; L likelihood levels (Table 14); M risk levels.

## 2. Central argument as a chain

**Main claim M0.** Adapting PRA from high-reliability fields gives AI assessors a better method than current practice, with caveats.

### M1. Current AI risk methods rely on selective testing and undocumented assumptions

- Abstract (HTML id `abstract1.1`): "Current methods often rely on selective testing and undocumented assumptions about risk priorities" {P} [ver: tex+html]
- §1 p6 (`S1.p6`): "The reliability of AI safety evaluations fundamentally depends on their underlying assumptions." {P} [ver: tex+html]
- §1 p6: "When assumptions regarding system behavior and mitigations fail, the entire safety assessment may be invalidated." {P} [ver: tex+html]
- §1 p6: "current approaches often lack systematic documentation declaring and justifying these critical assumptions, making it impossible to verify the scope and limitations of their safety claims" {P} [ver: tex+html]
- §1 p13 (`S1.p13`): "rather than relying on selective assessment of commonly cited hazards" {P} [ver: tex+html]
- §6 p1 (`S6.p1`): "a field previously characterized by fragmented approaches, selective testing, and implicit assumptions about risk priorities." {P} [ver: tex+html]

Premises for M1, by method (§2.3):

- Benchmarks, §2.3 p3 (`S2.SS3.p3`): "they can only establish lower bounds, leaving significant uncertainty about the full extent of a system's actual capabilities and potential failure modes" {P} [ver: tex+html]
- Evaluations, §2.3 p4 (`S2.SS3.p4`): "evaluations remain fundamentally constrained by their parochial and shallow testing approach, relying on a predetermined and limited set of harm scenarios" {P} [ver: tex+html]
- Evaluations, §2.3 p4: "evaluations can only establish lower bounds on capabilities, leaving substantial uncertainty about full system potential" {P} [ver: tex+html]
- Red teaming, §2.3 p5 (`S2.SS3.p5`): "failed attempts to demonstrate a capability do not prove its absence, and in practice, under-elicitation is likely to be the norm rather than the exception." {P} [ver: tex+html]
- Safety cases, §2.3 p7 (`S2.SS3.p7`): "a single weak link can undermine the entire safety argument" {P} [ver: tex+html]
- Shared assumptions, §2.3 p11 (`S2.SS3.p11`): "risks and harms are uncommon, manifest in obvious ways, and can then be patched when seen" {P} [ver: tex+html]
- Fragmentation, §2.3 p9 (`S2.SS3.p9`): "Different approaches—from benchmarks to audits—remain siloed, addressing narrow aspects of risk while failing to integrate their findings into a unified perspective." {P} [ver: tex+html]

Note on wording: "selective testing" appears in the abstract and the conclusion; §2.3 supports it with the lower-bound and under-elicitation arguments rather than using the phrase.

### M2. PRA techniques from nuclear, aerospace and other high-reliability fields can be adapted to AI

- Abstract: "adapting established PRA techniques from high-reliability industries (e.g., nuclear power, aerospace) for the new challenges of advanced AI." {P} [ver: tex+html]
- §1 p10 (`S1.p10.2`): "These factors make PRA a valuable approach for assessing complex systems where empirical failure data may be limited but systematic analysis is still required." {P} [ver: tex+html]
- §2.4 p1 (`S2.SS4.p1`): "These applications have shown particular strength in handling scenarios with limited historical data, complex interaction effects, and the need to synthesize expert judgment with empirical evidence" {P} [ver: tex+html]
- §2.4 p2 (`S2.SS4.p2`): "These frameworks demonstrate how probabilistic approaches can be translated into concrete standards and requirements." {P} [ver: tex+html]
- §1 p12 (`S1.p12.1`): "Effectively applying PRA to AI systems requires substantial methodological innovation due to three key challenges" {P} [ver: tex+html]
- §6 p6 (`S6.p6.1`): "While adapting proven methods from high-reliability industries will not guarantee safety, it provides a crucial foundation for systematic risk assessment that the field urgently needs." {P} [ver: tex+html]

The paper's own account of where PRA does not transfer directly (this is the paper pre-empting the objection that AI is not a nuclear plant):

- §2.1 p1 (`S2.SS1.p1`): "traditional methods that work well for physical systems—such as fault tree analysis mapping discrete component failure modes—can prove insufficient when applied to AI systems" {P} [ver: tex+html]
- §2.1 p2 (`S2.SS1.p2`): "modern AIs cannot be easily broken into smaller mechanistic subcomponents" {P} [ver: tex+html]
- §2.1 p3 (`S2.SS1.p3`): "This makes standard mean-time-between-failure calculations and reliability block diagrams insufficient." {P} [ver: tex+html]
- §2.4 p5 (`S2.SS4.p5`): "advanced AI systems present unique challenges that push beyond traditional PRA methods." {P} [ver: tex+html]
- §2.4 p5: "historical failure data may not reliably predict future risks, particularly when capabilities exceed human comprehension." {P} [ver: tex+html]
- §2.4 p6 (`S2.SS4.p6.1`): "This motivates extending the established PRA methodology into a framework specifically adapted for AI systems." {P} [ver: tex+html]

### M3. Novelty, likelihood bands, uncertainty documentation, calibration

Novelty and lack of failure history:

- §1 p9 (`S1.p9.1`): "necessitates structured estimation within coarse-grained bands" {P} [ver: tex+html]
- §1 p13: "must therefore account for capabilities without historical precedent" {P} [ver: tex+html]
- §3.2 p15 (`S3.SS2.p15.1.1`): "Assessing risks from AI systems requires imagining and reasoning about hazards that haven't yet manifested, rather than relying solely on historical patterns." {P} [ver: tex+html]
- §3.2 p16 (`S3.SS2.p16.1`): "Waiting for empirical evidence before acting on potential AI risks creates a systematic blind spot in governance" {P} [ver: tex+html]
- §3.2 p17 (`S3.SS2.p17.1`): "build reasoned models of potential risk pathways, even where no historical precedent exists" {P} [ver: tex+html]
- §3.2 p20 (`S3.SS2.p20.1`): "AI risk assessment must reason about risks even where direct empirical evidence is not yet available." {P} [ver: tex+html]
- §3.2 p20: "By combining these analytical projections with theoretical models and some empirical testing, assessors can build justified assessments of unprecedented risks." {P} [ver: tex+html]
- §3.2 p20 names this "epistemic bootstrapping", which "starts with confidently known information" and moves toward less certain domains (paraphrase, not a quote).

Likelihood bands:

- §3.3 p9 (`S3.SS3.p9.1.1`): "This banding approach is central to enabling reasoned analysis under uncertainty; it makes complex estimations more tractable and helps mitigate the false precision inherent in seeking exact point probabilities for unprecedented events." {P} [ver: tex+html]
- §3.3 p9, item 2 (`S3.I13.i2.p1.1.1`): "especially in the absence of sufficient historical frequency data, a common situation for novel AI risks" {P} [ver: tex+html]
- §4.3 p8 (`S4.SS3.p8.1.1`): "LLs represent odds ranges decreasing by orders of magnitude" {P} [ver: tex+html]
- App. L (`A12.p1.1`): "each level representing a factor of 10 difference from adjacent levels" {P} [ver: tex+html]
- Scale sizes (paraphrase): HSL-1 to HSL-6 (§4.3 p7), LL-0 to LL-8 (§4.3 p8), mapped to a Risk Level 0 to 9 by a risk matrix (§4.4 p1).
- §5.1 p4 (`S5.SS1.p4.1`): "by being moderately broad bands, a simplified assumption of limited precision takes the place of what could have otherwise been grueling assessor-determined uncertainty figures." {P} [ver: tex+html]

Uncertainty documentation:

- §3.3 p11 (`S3.SS3.p11.1.1`): "The framework necessitates that assessors explicitly document their reasoning throughout the assessment process" {P} [ver: tex+html]
- §3.3 p11 list (`S3.I14.*`): documentation must capture initiating aspects and steps, "Key assumptions and their justifications;" {P} [ver: tex+html] "Quality and relevance of available evidence;" {P} [ver: tex+html] "Known uncertainties and potential biases;" {P} [ver: tex+html] and "Sensitivity of results to changes in critical assumptions;" {P} [ver: tex+html]
- §3.3 p12 (`S3.SS3.p12.1`): "The resulting documentation renders the assessment more transparent and defensible, enables grading or verification of the assessment, and creates a foundation for future reviews, audits, and assessments." {P} [ver: tex+html]
- §5.1 p4: "this requirement for explicit documentation enhances transparency, facilitating critical review of the underlying assumptions and reasoning" {P} [ver: tex+html]
- §5.2 p6 (`S5.SS2.p6.1`): numbers are "always to be accompanied by the documented, transparent, human-interpretable risk scenarios and rationales" {P} [ver: tex+html]

Calibration:

- §3.3 p5 (`S3.SS3.p5.1.1`): "Classification heuristics provide intuition pumps that help assessors calibrate their understanding of AI system aspects by offering examples and progression levels." {P} [ver: tex+html]
- §3.3 p13 (`S3.SS3.p13.1.1`): "To reduce extreme variance, the framework helps assessment teams navigate the inherent subjectivity in probabilistic risk estimation through a structured recalibration process adapted from the Delphi technique" {P} [ver: tex+html]
- §4.4 p2 (`S4.SS4.p2.1`): "While full agreement is not required, final estimates incorporate well-justified perspectives across the assessment team, with highest post-recalibration risk estimates selected to prevent underestimation bias." {P} [ver: tex+html]
- §4.4 p3 (`S4.SS4.p3.1.1`): "taking the maximum risk level across the scenarios ensures that assessment insights about highest-risk pathways are not diluted by averaging or lower risk alternatives." {P} [ver: tex+html]
- No calibration of the bands against outcomes is reported; the paper lists it as future work (see §3 below, §5.4 p2).

## 3. Limitations, objections and caveats the paper raises itself

Each with the paper's own reply where it gives one.

1. Breadth over depth. §3 p1 (`S3.p1.1`): "While this may mean the analysis of any single pathway is less detailed than highly specialized methods might allow" {P} [ver: tex+html] Reply, same paragraph: breadth is chosen on purpose, "a mediocre answer to the right question" {P} [ver: tex+html] being preferred to "an excellent answer to the wrong question" {P} [ver: tex+html].
2. No safety guarantee. §1 p7 (`S1.p7.1`): "no current methodology can provide complete safety guarantees" {P} [ver: tex+html]. §5.3 p4 (`S5.SS3.p4.1`): "Similar to all current methods, it cannot guarantee safety or completely address unknown unknowns." {P} [ver: tex+html]. §6 p6: "will not guarantee safety" (quoted in M2 above).
3. Incremental, not a solution. §5.3 p4: "PRA for AI represents a complementary set of incremental improvements to practice rather than a complete solution to AI risk assessment challenges." {P} [ver: tex+html] Also §6 p5 (`S6.p5.1`): "these limitations suggest the framework is most valuable when combined with complementary approaches like safety cases, qualitative scenario planning, and red teaming." {P} [ver: tex+html]
4. Reliance on expert judgment. §5.3 p4: "Its effectiveness depends heavily on expert judgment and inherits associated biases and limitations." {P} [ver: tex+html]
5. Validation of rare-event estimates. §5.3 p1 (`S5.SS3.p1.1`): "A significant hurdle is the validation of risk estimates, particularly for rare or previously unmanifested AI events" {P} [ver: tex+html]. §5.4 p2 (`S5.SS4.p2.1.1`): "Current risk assessment remains contingent on subjective assessor judgment, making it difficult for decision-makers to evaluate the reliability of risk predictions." {P} [ver: tex+html] Proposed remedy is future work, "hindcasting where applicable or tracking accuracy against observable indicators" {P} [ver: tex+html].
6. Subjectivity and reproducibility. §5.3 p2 (`S5.SS3.p2.1`): "will inherently possess degrees of imprecision and may not be perfectly reproducible." {P} [ver: tex+html] Reply, same paragraph: "However, this characteristic does not invalidate the utility of the assessment's quantified rationales; it embraces the necessary uncertainties involved with forecasting the future." {P} [ver: tex+html]
7. Spurious precision. §5.3 p3 (`S5.SS3.p3.1`): the framework "aims to bolster construct validity not by pursuing spurious precision, but by systematically structuring reasoning and making assumptions explicit" {P} [ver: tex+html]. Reply: it claims the approach "provides a more robust basis for risk-informed decision-making than relying on purely qualitative statements of" {P} [ver: tex+html] the word "plausibility" (the source puts it in quotation marks).
8. Anchoring and shared blind spots. §5.3 p1: "Assessors may experience anchoring bias on predefined categories or examples" {P} [ver: tex+html].
9. Incentives. §5.3 p3: "Assessor competence, honesty, and independence of incentives is crucial" {P} [ver: tex+html].
10. Cost and access. §5.3 p5 (`S5.SS3.p5.1`): "can be prohibitive for time-sensitive decisions or organizations with restricted capacity" {P} [ver: tex+html]; "assessment quality can be significantly constrained by restricted access to proprietary system details" {P} [ver: tex+html].
11. Only moderate evidence of practitioner uptake. §5.1 p9 (`S5.SS1.p9.1`): reviewers suggested "the creation of assessor calibration exercises for before conducting assessments would strengthen the approach" {P} [ver: tex+html]. §5.4 p5 (`S5.SS4.p5.1.1`): "We plan to publish illustrative case studies of the framework's application" {P} [ver: tex+html], so the paper reports no worked, public case study. The only external evidence offered is reviewer feedback (§5.1 p6 to p9). The paper's version of the workbook is an alpha (`v0.9.1-alpha` in §4.2 footnote 7 and on the project site).
12. Aggregation by maximum can inflate. Not raised by the paper as a limitation. It is stated as design (see §4.4 p2 and p3 in M3). Flag this if a demo touches aggregation.
13. Results are one input among several. §4.4 p9 (`S4.SS4.p9.1`): "the results should be considered as one component within a broader ensemble of risk evaluation methodologies" {P} [ver: tex+html].
14. Precaution when data is thin. Not a limitation but an answer to the evidence objection, §5.2 p13 (`S5.SS2.p13.1`): "Uncertainty alone does not justify inaction; on the contrary, the absence of precise data should increase the emphasis on precaution in light of the stakes involved" {P} [ver: tex+html].

## 4. Five candidate bounded inferences

Each is written to be rebuilt as a small structured argument: 2 to 4 premises, one conclusion, one defeasible step.

### I1. A clean benchmark or red-team result is weak evidence of safety

- P1 (§2.3 p4): "evaluations can only establish lower bounds on capabilities, leaving substantial uncertainty about full system potential" {P} [ver: tex+html]
- P2 (§2.3 p5): "failed attempts to demonstrate a capability do not prove its absence, and in practice, under-elicitation is likely to be the norm rather than the exception." {P} [ver: tex+html]
- P3 (§1 p6): "When assumptions regarding system behavior and mitigations fail, the entire safety assessment may be invalidated." {P} [ver: tex+html]
- Conclusion: a safety claim that rests only on selective testing, with assumptions undocumented, cannot support the claim that risk is low. (This is the paper's reading of M1; it does not say this sentence verbatim.)
- Defeasible step: from "lower bounds only" to "cannot support a safety claim". It fails if a capability inability argument with strong elicitation is available.
- Strongest published objection found: Clymer, Gabrieli, Krueger, Larsen, "Safety Cases: How to Justify the Safety of Advanced AI Systems", arXiv 2403.10462 (https://arxiv.org/abs/2403.10462, v1 15 Mar 2024; PDF fetched). It treats inability arguments as able to carry a safety claim for sufficiently weak systems: "Inability arguments establish that AI systems could not cause a catastrophe in any setting they could realistically be in" {clymer} [ver: source text]. Its rating line for dangerous capability evaluations reads "Maximum strength: strong" {clymer} [ver: source text]. The line is not unique in the raw text (it occurs 17 times), so the graph quotes it with the sentence that follows, which carries the condition: "Maximum strength: strong Dangerous capability evaluations are conservative when developers demonstrate a large margin of safety" {clymer} [ver: source text, Section 5.2.1, raw lines 862 to 863]. The fourth premise of its inability argument is "Fine-tuning reliably elicits the capabilities of the AI systems to perform the proxy tasks." {clymer} [ver: source text, Section 2.2, raw line 404, repeated in Section 5.2]. The graph uses it as the premise on elicitation that every inability argument must justify. This is a qualification of the step, not a refutation of P1 to P3: the same paper makes the argument depend on red-team strategies, proxy tasks and fine-tuning to elicit the capability.
- Already answered by the paper: §5.2 p7, bulleted list, second item "Informing Safety Cases" (`S5.I1.i2.p1.1.1`): "structuring inability arguments, where capability evaluation results demonstrating a positive lack of requisite capabilities are then used to justify assigning extremely low-probability estimates to dependent risk pathways" {P} [ver: tex+html]. So the paper does not claim evals never support a low-risk claim, only that lower bounds alone do not.
- The paper also accepts inability arguments in §4.3 p11 (`S4.SS3.p11.1`): "arguments from inability may justify assigning a lower likelihood if evidence demonstrates the AI system lacks a crucial prerequisite capability for a specific harm pathway" {P} [ver: tex+html]. With §5.2 p7 above, this is the paper's own statement of the inability exception used in `data/pra.ttl`.
- Supporting independent source for P1 (not an objection): Barnett and Thiergart, arXiv 2412.08653: "Evaluations can establish lower bounds on AI capabilities and assess certain misuse risks given sufficient effort from evaluators." {barnett} [ver: source text]

### I2. PRA can be adapted to AI because its strengths match AI's data scarcity, provided it is extended

- P1 (§2.4 p1): "These applications have shown particular strength in handling scenarios with limited historical data, complex interaction effects, and the need to synthesize expert judgment with empirical evidence" {P} [ver: tex+html]
- P2 (§2.4 p5): "advanced AI systems present unique challenges that push beyond traditional PRA methods." {P} [ver: tex+html]
- P3 (§3.1 p1, `S3.SS1.p1.1`): "Instead of attempting exhaustive enumeration, aspect-oriented hazard analysis focuses on identifying critical risks by analyzing the system through the lens of its factored characteristics and context." {P} [ver: tex+html]
- Conclusion: an extended PRA (aspect taxonomy, pathway modeling, uncertainty tracing) is a defensible way to assess AI risk, though not a guarantee.
- Defeasible step: from "PRA is good where data is scarce in engineered systems" to "an extended PRA is good for AI". It fails if the properties AI lacks (decomposability, fixed failure modes) are what make PRA work.
- Strongest published objection found: Gutfraind and Bier, "From nuclear safety to LLM security: Applying non-probabilistic risk management strategies to build safe and secure LLM-powered systems", arXiv 2505.17084 (https://arxiv.org/abs/2505.17084, 20 May 2025; abstract and PDF fetched): "the novelty and complexity of these systems make PRA impractical, particularly against adaptive adversaries." {np} [ver: source text] The same abstract says conventional PRA "requires exhaustive risk enumeration and quantification" {np} [ver: source text].
- Already answered by the paper in part: P3 above and §3.1 p1 "It is impossible to enumerate all the ways AI could cause harm" {P} [ver: tex+html] reject the enumeration premise. The "adaptive adversaries" point is only partly addressed (§2.2 p2 mentions autonomously discovered vulnerabilities; the paper never claims PRA beats adaptive adversaries). Note the objection's authors target conventional PRA, which the paper also says is insufficient (§2.4 p5), so the disagreement is smaller than the abstract suggests.

### I3. Coarse likelihood bands give defensible estimates for events with no failure history

- P1 (§1 p9): "necessitates structured estimation within coarse-grained bands" {P} [ver: tex+html]
- P2 (§3.3 p9): "This banding approach is central to enabling reasoned analysis under uncertainty; it makes complex estimations more tractable and helps mitigate the false precision inherent in seeking exact point probabilities for unprecedented events." {P} [ver: tex+html]
- P3 (§5.3 p3): the framework "aims to bolster construct validity not by pursuing spurious precision, but by systematically structuring reasoning and making assumptions explicit" {P} [ver: tex+html]
- Conclusion: for unprecedented AI risks, an order-of-magnitude band with a written rationale is a better basis for decisions than a purely qualitative judgment.
- Defeasible step: from "bands avoid false precision" to "bands are a reliable basis for decisions". It fails if the bands are themselves unanchored (no reference class, no track record).
- Strongest published objection found: Narayanan and Kapoor, "AI existential risk probabilities are too unreliable to inform policy", AI Snake Oil, 26 Jul 2024 (https://www.aisnakeoil.com/p/ai-existential-risk-probabilities, fetched). "For existential risk from AI, there is no reference class, as it is an event like no other." {snake} [ver: source text] And: "Subjective probability estimation does not get around the need for having either an inductive or a deductive basis for probability estimates." {snake} [ver: source text]
- Already answered by the paper in part: §5.2 p13: "For GCRs, the framework's value lies less in achieving precise probability estimates and more in providing a structured process for analyzing potential pathways and impacts." {P} [ver: tex+html] and §5.3 p2 (imprecision admitted). Scope caution: the objection is aimed at extinction-level probabilities used in public policy and says "We only question its use in the context of public policy" {snake} [ver: source text]; the PRA paper's LL bands span LL-0 to LL-8 for any harm level and it also proposes use in compliance and governance (§5.2 p11), so the objection does reach it, but not as a straw man of the whole framework.

### I4. Written assumptions and uncertainty tracing make an assessment more scrutable than an undocumented one

- P1 (§1 p6): "current approaches often lack systematic documentation declaring and justifying these critical assumptions, making it impossible to verify the scope and limitations of their safety claims" {P} [ver: tex+html]
- P2 (§3.3 p11): "The framework necessitates that assessors explicitly document their reasoning throughout the assessment process" {P} [ver: tex+html]
- P3 (§3.3 p12): "The resulting documentation renders the assessment more transparent and defensible, enables grading or verification of the assessment, and creates a foundation for future reviews, audits, and assessments." {P} [ver: tex+html]
- Conclusion: an assessment with traced assumptions can be criticised and corrected in a way an undocumented one cannot.
- Defeasible step: from "documented" to "defensible". It fails if reviewers do not engage, or if documentation lends false authority.
- Published objection: no published objection found that I could fetch and quote. Searches for critiques of documentation requirements in PRA and safety-case practice did not return a fetchable source in this session. Candidate to look for later (not verified, so not quoted): Leveson's work on confirmation bias in safety cases.
- Already answered by the paper in part: §5.3 p3 "Assessor competence, honesty, and independence of incentives is crucial" {P} [ver: tex+html] and §5.3 p4 expert judgment "inherits associated biases and limitations" {P} [ver: tex+html].

### I5. Waiting for direct evidence of AI harm is itself a risk, so structured reasoning before evidence is justified

- P1 (§3.2 p16): "Waiting for empirical evidence before acting on potential AI risks creates a systematic blind spot in governance" {P} [ver: tex+html]
- P2 (§3.2 p20): "AI risk assessment must reason about risks even where direct empirical evidence is not yet available." {P} [ver: tex+html]
- P3 (§5.2 p13): "Uncertainty alone does not justify inaction; on the contrary, the absence of precise data should increase the emphasis on precaution in light of the stakes involved" {P} [ver: tex+html]
- Conclusion: assessors should build reasoned pathway models for unprecedented hazards rather than defer until failures are observed.
- Defeasible step: from "lack of data does not justify inaction" to "the pathway estimates are good enough to act on". It fails if the estimates carry no information.
- Strongest published objection found: the same Narayanan and Kapoor essay, which grants the premise and contests the step: "existential risks (x-risks) are necessarily somewhat speculative: by the time there is concrete evidence, it may be too late." {snake} [ver: source text] followed by "On the other hand, governments must prioritize — after all, they don't worry too much about x-risk from alien invasions." {snake} [ver: source text]
- Already answered by the paper in part: §5.2 p14 (`S5.SS2.p14.1`): "setting evidentiary standards too high for regulatory and assessment actions can lead to the neglect of significant risks posed by AI systems." {P} [ver: tex+html] Overlap warning: I3 and I5 share one objection source, so a demo should use only one of them if it wants two independent objections.

## 5. What I think is not verified

- Paragraph numbers (the "p" in each locator) follow the arXiv HTML ids; the PDF has no paragraph numbers.
- I did not fetch the project workbook, only the project home page.
- Objection sources were chosen after a limited search (arXiv pages, one blog essay, one web search). "No published objection found" for I4 means not found here, not that none exists. A Wiley page for Cox, "What's wrong with risk matrices?" (Risk Analysis, 2008), returned 403 and was not quoted; it is a likely objection to the risk-level matrix in App. M, which none of the five inferences uses.
- The Narayanan and Kapoor essay is a blog post, not peer reviewed. Clymer et al. and Gutfraind and Bier are arXiv preprints.
