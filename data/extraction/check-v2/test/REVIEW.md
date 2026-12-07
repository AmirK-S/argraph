# Review sample 2 (test set)

Test sample for check-v2. Drawn from the 111 queued items left after removing the 30 items of the first sample (data/extraction/REVIEW.md), with the same sampler (argraph.pipeline.queue.sample) and a new seed.

Run(s): 2026-12-06-r1. Sample of 30 out of 111 queued items, seed 20261207, stratified by pipeline status: verified 15 of 73, flagged 15 of 38.

For each item, fill in **human verdict** with `ok` or one error type, and a note if useful.
Error types: overstatement, quantifier_drift, scope_loss, date_drift, causal_upgrade, stance_flip, speculation_as_result, attribution_error, extrapolation, link_mismatch, quote_not_found, other.
Judge the claim against the source passage. Label first, then read the pipeline verdict below your label: items are shuffled across statuses so that the order gives nothing away. `ok` on a flagged item means the checker was wrong to flag it; an error type on a verified item means the pipeline missed it.

## 1. `2026-12-06-r1/metr-horizons-2025/08`

- **Source:** metr-horizons-2025, 3.2.1 Time horizons at 50% success rate vs 80% success rate, characters 19049 to 19091
- **Link / stance / kind:** L1 / weakens / measured
- **Claim:** Models' 80% time horizons are 4-6x shorter than their 50% horizons, so even models that sometimes succeed on difficult tasks cannot reliably perform tasks of moderate length.
- **Quote:** "models’ 80% time horizons are 4-6x shorter"
- **Source passage (quote in [[ ]]):** ons Other Total GPT-4 1106 4 6 8 12 1 31 o1 6 7 16 2 1 32 Time horizons at 50% success rate vs 80% success rate To check whether our choice of 50% success rate affects the long-run trend, we also compute the time horizon at which AI agents succeed at tasks with 80% success rate, shown in Figure 17. The doubling time in 80% time horizon (204 days) is similar to the doubling time of 50% time horizon (207 days), within margin of error. However, [[models' 80% time horizons are 4-6x shorter]] , suggesting that even models that sometimes succeed on difficult and diverse tasks cannot reliably perform tasks of moderate length. Due to the limited dataset, we cannot confidently measure time horizons at very high success rates (e.g. 95%)- see Section E.3. 3.3 Qualitative analysis By examining transcripts from 31 randomly sampled unsuccessful GPT-4 1106 agent runs and 32 o1 runs, we observe that models seem to have improved greatly in term
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: overstatement. The quote is only 'models' 80% time horizons are 4-6x shorter', and the surrounding text presents the consequence as 'suggesting that even models ... cannot reliably perform tasks', whereas the claim states 'so ... cannot reliably' without the hedge 'suggesting'.

## 2. `2026-12-06-r1/metr-rct-2025/06`

- **Source:** metr-rct-2025, 1.1 Background, characters 7790 to 7856
- **Link / stance / kind:** L1 / supports / reported
- **Claim:** Prior studies on synthetic coding tasks found speed-ups of 56% and 21% with AI assistance, though the authors note these tasks are artificial.
- **Quote:** "find 56% and 21% speedups on coding tasks when using AI assistance"
- **Source passage (quote in [[ ]]):** I impact on developer productivity. Despite widespread adoption of AI tools and confident predictions of positive speedup from both experts and developers, we observe that AI actually slows down experienced developers in this setting. 1.1 Background Speedup, but on synthetic tasks Literature on productivity improvements on software tasks due to AI usage broadly finds that AI tools increase productivity. Peng et al. [10] and Paradis et al. [11] [[find 56% and 21% speedups on coding tasks when using AI assistance]] , and Weber et al. [18] finds a 65% increase in the rate of task requirements satisfied with AI tools. However, these studies use artificial/synthetic tasks that make it difficult to directly draw inferences about the real-world impact of AI tools. For example, Peng et al. [10] asks developers to implement a very basic HTTP server in JavaScript to satisfy several automatic test cases that are shown to the developers-this task is a) unrepresentati
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 3. `2026-12-06-r1/metr-rct-2025/08`

- **Source:** metr-rct-2025, 4.1 Key Caveats, characters 36916 to 36989
- **Link / stance / kind:** L1 / supports / opinion
- **Claim:** The authors expect that AI systems with higher reliability, lower latency or better elicitation could speed up developers in the studied setting.
- **Quote:** "We expect that AI systems that have higher fundamental reliability, lower"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** not often improve developer's productivity-we find evidence that the high developer familiarity with repositories and the size and maturity of the repositories both contribute to the observed slowdown, and these factors do not apply in many software development settings. For example, our results are consistent with small greenfield projects or development in unfamiliar codebases seeing substantial speedup from AI assistance. AI-specific factors [[We expect that AI systems that have higher fundamental reliability, lower]] latency, and/or are better elicited (e.g. via more inference compute/tokens, more skilled prompting/scaffolding, or explicit fine-tuning on repositories) could speed up developers in our setting (i.e. experienced open-source developers on large repositories). Agents can make meaningful progress on issues We have preliminary evidence (forthcoming) that fully autonomous AI agents using Claude 3.7 Sonnet can often correctly implement the core funct
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 4. `2026-12-06-r1/epoch-how-fast-algorithms/12`

- **Source:** epoch-how-fast-algorithms, Are the best algorithmic improvements compute-dependent?, characters 5904 to 6111
- **Link / stance / kind:** L3 / supports / reported
- **Claim:** Dario Amodei is quoted saying frontier AI companies regularly discover compute-equivalent multipliers, usually small (~1.2x), sometimes about 2x, occasionally about 10x.
- **Quote:** "every frontier AI company regularly discovers many of these compute-equivalent multipliers: frequently small ones (~1.2x), sometimes medium-sized ones (~2x), and every once in a while very large ones (~10x)."
- **Source passage (quote in [[ ]]):** measure compute-equivalent gain (CEG) by comparing how much additional compute would be needed to achieve the same cross-entropy loss on OpenWebText without the algorithmic improvement. For instance, a CEG of 2x means the algorithm lets us achieve the same loss with half the compute. Here are our estimates of the compute-equivalent gain for each of the following algorithmic advances: To put these numbers in context, Dario Amodei has noted that " [[every frontier AI company regularly discovers many of these compute-equivalent multipliers: frequently small ones (~1.2x), sometimes medium-sized ones (~2x), and every once in a while very large ones (~10x).]] "4 When we combined the compute-independent improvements (LayerNorm + RoPE + FlashAttention), we achieved an experimental CEG of about 3.5x, even on our small-scale model. This improvement is far smaller than the documented returns from compute-dependent advances, which can deliver much larger improvements (10-50x or more) - but only for those with the compute budget to unlock them. It's also important to note that, while we've so far been using
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: quantifier_drift. The quote's "every frontier AI company regularly discovers many of these" becomes "frontier AI companies regularly discovers" (universal "every" and "many" dropped), and "frequently small ones" becomes "usually small".

## 5. `2026-12-06-r1/epoch-can-ai-automate-epoch/09`

- **Source:** epoch-can-ai-automate-epoch, Conclusion, characters 22454 to 22520
- **Link / stance / kind:** L2 / weakens / opinion
- **Claim:** The authors conclude that AI cannot yet replace workers, at least not at Epoch.
- **Quote:** "We find that it cannot yet replace workers, at least not at Epoch."
- **Source passage (quote in [[ ]]):** includes learning generalizable patterns from examples, designing good research experiments, and drawing meaningful conclusions from results. In studying AI capabilities at open-ended tasks drawn from Epoch, we have two goals. First, we aim to provide a fuller view of AI capabilities than current benchmarks, which typically focus on well-defined, easy-to-grade tasks. Second, we want to shed light on how close AI is to automating work end-to-end. [[We find that it cannot yet replace workers, at least not at Epoch.]] We plan to add results as new models are released, informing questions about AI adoption and automation over time. About the authors Kelly Hong Kelly Hong is a researcher at Epoch AI, where she focuses on evaluating AI capabilities in realistic settings. Before joining Epoch AI, she worked on evaluations and retrieval at Chroma, where she published Context Rot, a study of how model performance degrades as inputs grow longer. Greg Burnham Greg
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 6. `2026-12-06-r1/re-bench-2024/13`

- **Source:** re-bench-2024, 1 Introduction, characters 3677 to 3768
- **Link / stance / kind:** L1 / supports / reported
- **Claim:** Language models are already being used to accelerate AI research.
- **Quote:** "Large language models are increasingly capable of complex programming tasks and are already"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** t.c as 'agent' user Can score their own progress at any point .py Agent Environment Figure 1: RE-Bench is a collection of seven hand-crafted environments intended to test the AI R&D capabilities of current AI systems. Humans and AI agents are tested under the same conditions. For each task, the agent (either human or AI) is given a starting solution, access to a machine with 1-6 H100 GPUs, and a way to score their progress. 1 Introduction [[Large language models are increasingly capable of complex programming tasks and are already]] being used to accelerate AI research, from generating training data to serving as programming tools [1, 2, 3, 4, 5, 6]. As these capabilities grow, there is increasing concern about the potential for AI systems to fully automate frontier AI research and development (henceforth AI R&D) with minimal human involvement [7, 8, 9].2 Multiple AI developers and governments have identified the need for evaluations that can provide advance warning of thes
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 7. `2026-12-06-r1/whitfill-wu-2025/11`

- **Source:** whitfill-wu-2025, 4 Estimation Results, characters 20022 to 20085
- **Link / stance / kind:** L3 / mixed / measured
- **Claim:** Robustness checks (post-2020 sample, excluding 2024, DeepMind only, alternative wage or compute calculations) give qualitatively similar results: substitutes in the compute specification, complements in the frontier experiments specification.
- **Quote:** "We get qualitatively similar results in all cases that we tried"
- **Source passage (quote in [[ ]]):** rontier experiments would result in 14 zero growth in algorithm quality. To get a visual understanding of these fits, figure 2 plots the regression result for the CES in compute specification. The slope of the fitted line corresponds to the estimated σ. Figure 2: Added-Variable Plot for the Baseline Model Figure 3 corresponds to the regression result for CES in frontier experiments. We also performed some basic robustness tests in Section A. [[We get qualitatively similar results in all cases that we tried]] (substitutes in the CES in compute specification, complements in the CES in frontier experiments specification). Intuitively, the two models are expected to yield different results. Figure 1 shows 15 Figure 3: Added-Variable Plot for the Frontier Experiments Model 16 that compute price decreases dramatically compare to the wage. A decrease in wage share means compute and labor are substitutes in the baseline model. But if instead of comput
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: extrapolation. The parenthetical list 'post-2020 sample, excluding 2024, DeepMind only, alternative wage or compute calculations' is in neither the quote nor the context, which say only 'in all cases that we tried'.

## 8. `2026-12-06-r1/epoch-how-fast-algorithms/08`

- **Source:** epoch-how-fast-algorithms, What This Means for AI Progress, characters 10246 to 10477
- **Link / stance / kind:** L2 / supports / opinion
- **Claim:** The author suspects mid-scale experiments at leading labs give enough signal to identify promising compute-dependent innovations without constant frontier runs.
- **Quote:** "These “mid-scale” experiments likely provide enough signal — guided, as Davidson notes, by researcher taste and theoretical understanding — to identify promising compute-dependent innovations without needing constant frontier runs."
- **Source passage (quote in [[ ]]):** te from smaller experiments and noting that algorithmic progress hasn't slowed despite fewer truly frontier-scale runs globally. This is a fair point, but I suspect it overlooks how much the definition of "small" has shifted for leading labs. Experiments on dozens or hundreds of H100s, while "small" relative to a full GPT-4 training run, represent vast compute resources compared to just a few years ago or what independent researchers can access. [[These "mid-scale" experiments likely provide enough signal - guided, as Davidson notes, by researcher taste and theoretical understanding - to identify promising compute-dependent innovations without needing constant frontier runs.]] Compute-rich labs maintain an edge not just through scale, but by efficiently exploring the algorithmic space at scales large enough to reveal compute-dependent effects. The path to recursive self-improvement, then, seems likely to depend more on how easily AI systems can discover the compute-dependent advances that constitute the heavy tail - note that nearly all the compute-dependent advances we could find was the transformer and some of its d
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 9. `2026-12-06-r1/metr-rct-2025/05`

- **Source:** metr-rct-2025, 4 Discussion, characters 31663 to 31755
- **Link / stance / kind:** L1 / weakens / opinion
- **Claim:** The authors say the observed slowdown is some evidence that AI capabilities in real-world settings may be lower than commonly used benchmarks suggest.
- **Quote:** "This observed slowdown serves as some evidence that AI capabilities in the wild may be lower"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** ificant multiple comparisons when subsetting our data. This analysis is intended to provide speculative, suggestive evidence about the mechanisms behind slowdown. Appendix C discusses the evidence for/against each factor in Table 1. 4 Discussion We provide evidence that recent AI systems slow down experienced open-source developers with moderate AI experience completing real issues on large, popular repositories they are highly familiar with. [[This observed slowdown serves as some evidence that AI capabilities in the wild may be lower]] than results on commonly used benchmarks may suggest. Furthermore, we show that both experts and developers drastically overestimate the usefulness of AI on developer productivity, even after they have spent many hours using the tools. This underscores 10 Factors likely to contribute to slowdown Factor Type Relevant Observations Over-optimism about AI usefulness (C.1.1) Ý • Developers forecast AI will decrease implementation time by 24% •
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 10. `2026-12-06-r1/epoch-how-fast-algorithms/06`

- **Source:** epoch-how-fast-algorithms, What This Means for AI Progress, characters 9102 to 9157
- **Link / stance / kind:** L3 / supports / opinion
- **Claim:** The authors say meaningful progress can occur even with fixed hardware, since compute-independent advances can be found and validated with less compute.
- **Quote:** "Meaningful progress can occur even with fixed hardware."
- **Source passage (quote in [[ ]]):** cient compute is available, accounting for the vast majority - perhaps ~99% - of the cumulative CEG impact historically. Hardware and algorithms are complements: frontier compute doesn't just enable larger models, it unlocks new algorithmic paradigms. Simultaneously, algorithms like Layer Normalization, RoPE, and FlashAttention provide tangible benefits across scales. Our experiments showed a combined 3.5x CEG from these even on our small model. [[Meaningful progress can occur even with fixed hardware.]] Such advances lower the bar for achieving a certain capability level and can be discovered and validated with less compute, potentially accelerating progress in resource-constrained environments. But they remain small peanuts compared to the capability gains from compute-dependent algorithms, whose dominance suggests that access to large-scale compute confers a significant research advantage. It lets organizations test and validate the very algo
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 11. `2026-12-06-r1/epoch-how-fast-algorithms/09`

- **Source:** epoch-how-fast-algorithms, What This Means for AI Progress, characters 11213 to 11376
- **Link / stance / kind:** L3 / mixed / opinion
- **Claim:** The authors state that shorter timelines depend on compute-dependent algorithmic advances being easier to find, not just algorithmic advances in general.
- **Quote:** "shorter timelines depend not only on algorithmic advances in the abstract being easier to find, but on compute-dependent algorithmic advances being easier to find."
- **Source passage (quote in [[ ]]):** compute-dependent advances that constitute the heavy tail - note that nearly all the compute-dependent advances we could find was the transformer and some of its derivatives.7 Compute-dependent advances are hard to find and non-trivial to verify, but give the biggest returns on performance. The pace of takeoff, then, depends on the relative difficulty and infrequency of discovering them. If you take one thing from our work, then, let it be that [[shorter timelines depend not only on algorithmic advances in the abstract being easier to find, but on compute-dependent algorithmic advances being easier to find.]] Hardware controls (like export restrictions) will slow progress by hindering the discovery and validation of major compute-dependent breakthroughs, like those DeepSeek-V3 relied on. They likely won't halt progress entirely, though, as compute-independent improvements will continue to accrue. Furthermore, the existence of compute-independent paths makes defining compute thresholds for regulation increasingly difficult, since significant capabilit
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 12. `2026-12-06-r1/whitfill-wu-2025/00`

- **Source:** whitfill-wu-2025, 4 Estimation Results, characters 19033 to 19105
- **Link / stance / kind:** L3 / supports / measured
- **Claim:** In the baseline CES-in-compute specification the authors estimate an elasticity of substitution of 2.58 between research compute and cognitive labor at four frontier AI firms, implying highly substitutable inputs.
- **Quote:** "In the CES in compute specification, we estimate σ = 2.58, which implies"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** mn (1) uses a CES-in-compute specification. Column (2) includes ln(Ktrain ) to account for frontier experiment scale. All regressions include firm fixed effects. Standard errors in the paratheses are clustered at the firm level. Gamma estimates are constrained in closed form from first-order conditions. Monte Carlo standard errors are in the square brackets. Table 1 shows that the choice of model specification significantly affects the results. [[In the CES in compute specification, we estimate σ = 2.58, which implies]] research compute and cognitive labor are highly substitutable. However, in the frontier experiments case, we estimate σ = -.10. It is impossible in the economic model to have σ < 0, although this estimate is statistically indistinguishable from zero. Therefore, this result implies that frontier experiments and labor are highly complementary. Recall σ = 0 would denote perfect complements, where increasing cognitive labor without a corresponding i
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: quantifier_drift. The claim's 'at four frontier AI firms' is not in the quote or the shown context, which mentions only firm fixed effects and firm-level clustering.

## 13. `2026-12-06-r1/forethought-interviews-2025/00`

- **Source:** forethought-interviews-2025, Executive Summary, characters 2086 to 2183
- **Link / stance / kind:** L3 / supports / reported
- **Claim:** The five interviewed researchers estimated that the overall pace of AI progress might be between 2 and 20 times faster in the scenario with 900-fold more cognitive labor, while stressing high uncertainty.
- **Quote:** "The overall pace of AI progress might be between 2 and 20 times faster in the discussed scenario."
- **Source passage (quote in [[ ]]):** riments to run. AI cognitive labor could probably extract significantly more research insights out of limited compute. AI could increase efficiency by improving experimental design, high-level research directions, and project prioritization. Other strategies include running experiments at smaller scales, generating higher-quality synthetic data, or prioritizing algorithmic improvements that do not require large experiments (e.g., scaffolding). [[The overall pace of AI progress might be between 2 and 20 times faster in the discussed scenario.]] However, the researchers emphasized their high degree of uncertainty. Abundant AI labor might significantly improve experiment design and implementation. This includes eliminating subtle bugs, stopping experiments early, constantly monitoring and analyzing experiments, and making every experiment as informative and efficient as the best experiments are today. Some researchers thought this effect would be small, but others thought it could be ve
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: quantifier_drift. The claim attributes the 2 to 20 estimate to 'The five interviewed researchers', but the quote says only 'The overall pace of AI progress might be between 2 and 20 times faster' with no subject count.

## 14. `2026-12-06-r1/davidson-compute-bottlenecks/06`

- **Source:** davidson-compute-bottlenecks, Counterarguments to the compute bottleneck objection, characters 12236 to 12271
- **Link / stance / kind:** L3 / supports / opinion
- **Claim:** Davidson says economic estimates of the substitutability parameter rest on a narrow range of labour-to-capital ratios, so applying them to an intelligence explosion requires extreme extrapolation.
- **Quote:** "Such extrapolation is truly heroic."
- **Source passage (quote in [[ ]]):** e ρ<0\rho < 0ρ<0 is flawed in the absolute limit. Cognitive labour can in principle fully substitute for compute! Takeaway: take values of ρ\rhoρ right next to 0 as seriously as ones in the estimated range. Extrapolating very very far. Estimates of ρ\rhoρ are often conducted in a setting where L/KL/KL/K only varies by ∼2×\sim 2 \times∼2×. But to make predictions about an SIE, we must extrapolate from this range by multiple orders of magnitude. [[Such extrapolation is truly heroic.]] The CES function wasn't designed to cover that range and it's never been tested in that range! (In addition, as far as I know, the specific functional form of CES isn't well justified empirically - rather, it's used because it has nice theoretical properties.) Takeaway: be very wary of using these estimates in the context of an SIE! Image The SIE involves inputs of cognitive labour rising by multiple orders of magnitude. But empirical measure
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: quantifier_drift. The claim's 'economic estimates ... rest on a narrow range' drops 'often' from the context's 'Estimates of ρ are often conducted in a setting where L/K only varies by ∼2×'.

## 15. `2026-12-06-r1/metr-survey-2026-05/01`

- **Source:** metr-survey-2026-05, Summary, characters 2652 to 2745
- **Link / stance / kind:** L1 / supports / measured
- **Claim:** The median self-reported speed change from AI tools was 3x, which the authors expect to be higher than the value change.
- **Quote:** "The median self-reported speed change (which we expect to be higher than value change) is 3x."
- **Source passage (quote in [[ ]]):** earch. We think that the distinction between 'value' and 'speed' gains is important because value is closer to the idea that survey designers typically care about, whereas our sense is that it is common for respondents to think in terms of speed, and we expect that speed changes would typically overstate value changes. See methodological details here. Participants self-reported a median 1.4-2x change in the value in their work due to AI tools. [[The median self-reported speed change (which we expect to be higher than value change) is 3x.]] Using the same question wording, respondents retrospectively estimate 1.3x value of work in March 2025, estimate 2x in March 2026, and forecast 2.5x for March 2027. Responses are broadly internally consistent - correlations between different value change measures are moderate, only 3% of respondents showed anomalies in their answers that we feel is sufficient to remove them. There are tentative reasons to be skeptical of the magnitude of resp
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 16. `2026-12-06-r1/whitfill-wu-2025/09`

- **Source:** whitfill-wu-2025, 1 Intro, characters 1956 to 2020
- **Link / stance / kind:** L3 / supports / reported
- **Claim:** The authors report that many industry insiders argue we are on the cusp of an intelligence explosion through recursive self-improvement.
- **Quote:** "many industry insiders have argued that we are on the cusp of an"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** elligence (AI) in domains such as coding and mathematics. Given that these skills are fundamental to AI research and development, this progress has raised the prospect of leveraging AI to accelerate AI research itself, a process termed recursive self-improvement (RSI). For example, Google Deepmind's AlphaEvolve is an LLMbased AI agent that discovered algorithmic advances that reduced LLM training time by 1% (Google DeepMind, 2025). Consequently, [[many industry insiders have argued that we are on the cusp of an]] intelligence explosion via recursive self-improvement - where AI perform AI research to train smarter models who do even more research to train even smarter models and so on. For example, the CEO of Meta described the prospect of an intelligence explosion as "compelling" (Patel, 2025). Similarly, the CEO of Anthropic noted that "because AI systems can eventually help make even smarter AI systems, a temporary lead could be parlayed into a durable
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 17. `2026-12-06-r1/epoch-can-ai-automate-epoch/13`

- **Source:** epoch-can-ai-automate-epoch, Conclusion, characters 21702 to 21795
- **Link / stance / kind:** L3 / mixed / opinion
- **Claim:** The authors note the frontier is evolving rapidly but gaps remain in the open-ended parts of work.
- **Quote:** "The frontier is evolving rapidly, but we still see gaps in the more open-ended parts of work."
- **Source passage (quote in [[ ]]):** s, such as GPT-6 Astra in Codex. Some observed differences may reflect the harness rather than the model itself. For instance, GPT-6 Astra in Codex with its built-in browser extension may help boost performance compared to Qwen 3.8 Max in Qwen Code with the Chrome DevTools MCP. We chose this setup to reflect how people actually use these models in their work, but we acknowledge it may introduce advantages for some models over others. Conclusion [[The frontier is evolving rapidly, but we still see gaps in the more open-ended parts of work.]] The best-performing closed-weight models are reliable on well-defined tasks, such as coding, data analysis, and computer use. However, they consistently fall short on the judgment that drives real work. This includes learning generalizable patterns from examples, designing good research experiments, and drawing meaningful conclusions from results. In studying AI capabilities at open-ended tasks drawn from Epoch, we have two goals. First, we aim
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 18. `2026-12-06-r1/metr-survey-2026-05/00`

- **Source:** metr-survey-2026-05, Summary, characters 2558 to 2651
- **Link / stance / kind:** L1 / supports / measured
- **Claim:** In a Feb-Apr 2026 survey of 349 technical workers, participants self-reported a median 1.4-2x change in the value of their work due to AI tools.
- **Quote:** "Participants self-reported a median 1.4–2x change in the value in their work due to AI tools."
- **Source passage (quote in [[ ]]):** t. We provide more detail on the distinction between value and speed gains in our previous research. We think that the distinction between 'value' and 'speed' gains is important because value is closer to the idea that survey designers typically care about, whereas our sense is that it is common for respondents to think in terms of speed, and we expect that speed changes would typically overstate value changes. See methodological details here. [[Participants self-reported a median 1.4-2x change in the value in their work due to AI tools.]] The median self-reported speed change (which we expect to be higher than value change) is 3x. Using the same question wording, respondents retrospectively estimate 1.3x value of work in March 2025, estimate 2x in March 2026, and forecast 2.5x for March 2027. Responses are broadly internally consistent - correlations between different value change measures are moderate, only 3% of respondents showed anomalies in their answers that we feel is su
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: date_drift, quantifier_drift. The claim adds 'Feb-Apr 2026' and 'a survey of 349 technical workers', which appear neither in the quote nor in the shown context.

## 19. `2026-12-06-r1/re-bench-2024/11`

- **Source:** re-bench-2024, 1 Introduction, characters 7698 to 7765
- **Link / stance / kind:** L2 / supports / opinion
- **Claim:** Generation tokens are very cheap relative to human labor, suggesting scaffolding and compute optimization could substantially improve agent performance beyond what is shown.
- **Quote:** "the cost of generation tokens is very cheap relative to human labor"
- **Source passage (quote in [[ ]]):** given time budget by using additional tokens (see Section 6 for more discussion, and Figure 11 for a version of this graph with labor cost on the x-axis). We then discuss ways in which this evaluation may over- or under-estimate the capabilities of AI agents relative to humans. For example, our environments are smaller in scope and have clearer objectives and shorter feedback loops compared to real-world research engineering. On the other hand, [[the cost of generation tokens is very cheap relative to human labor]] , suggesting that optimization of scaffolding and compute usage could substantially improve AI agent performance from what we show here. The remainder of this paper details our methodology, results and analysis. Section 2 provides background on AI R&D automation risk and current approaches to evaluation; Section 3 introduces our evaluation and the design principles behind it; Sections 4 and 5 presents our evaluation results with current frontier
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 20. `2026-12-06-r1/metr-horizons-2025/12`

- **Source:** metr-horizons-2025, 5 Extrapolation, characters 26883 to 26997
- **Link / stance / kind:** L3 / supports / model
- **Claim:** If future progress follows the faster 2024-2025 trend, one-month-horizon AI would arrive sooner, with half the probability in 2027 and even late 2026.
- **Quote:** "follows the 2024–2025 trend, 1-month AI would arrive sooner, with half the probability in 2027 and even late 2026."
- **Source passage (quote in [[ ]]):** l distribution of baseline times. Note our confidence in the 2024-2025 only trend is low because there are only seven frontier models in this time span. Because our analysis puts low probability on the growth rate of time horizon on our tasks being much slower than one doubling every 8 months, the uncertainty in the extrapolated date of 1-month AI is fairly small (80% CI width about 2 years, central estimate mid-2029). If future progress instead [[follows the 2024-2025 trend, 1-month AI would arrive sooner, with half the probability in 2027 and even late 2026.]] It is possible that systematic biases and alternate methodologies have a greater impact on forecasts, and we discuss these in Appendix H. In addition, due to the inherent difficulty of predicting the future, real forecasts will have larger error than this naive extrapolation, which we discuss below. Task distribution limitations We note several differences between this task suite and realistic tasks in Appendix B.2: in short, realistic tasks ra
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: overstatement, scope_loss. The claim presents the 'faster 2024-2025 trend' scenario with 'half the probability in 2027 and even late 2026' and drops the surrounding caveat that 'our confidence in the 2024-2025 only trend is low because there are only seven frontier models in this time span'.

## 21. `2026-12-06-r1/davidson-compute-bottlenecks/09`

- **Source:** davidson-compute-bottlenecks, Counterarguments to the compute bottleneck objection, characters 14223 to 14311
- **Link / stance / kind:** L2 / supports / opinion
- **Claim:** Davidson argues that more efficient algorithms let labs run proportionally more experiments, so the number of experiments is not a fixed input during an intelligence explosion.
- **Quote:** "when your AI algorithms become twice as efficient, you can run twice as many experiments"
- **Source passage (quote in [[ ]]):** imates don't speak to the effects of AI thinking speed increasing during an SIE. Takeaway: raise our estimate of ρ\rhoρ. I'd expect the gains from "more, smarter, faster workers" to be less bottlenecked than the benefits from just "more workers". The bottleneck is not compute but 'number of experiments', and experiments can become more compute-efficient. The reason compute is needed for AI progress is that it allows you to run experiments. But [[when your AI algorithms become twice as efficient, you can run twice as many experiments]] (holding the capability level of AI in those experiments fixed). So during an SIE, labs can increase the quantity of both key inputs: cognitive labour and # experiments. This completely pulls the rug out from underneath the original sceptical argument, which assumed an essential input was held fixed. A smart SIE-sceptic might reply: Ah, but that only shows you can run more experiments at a fixed capability level. What really matters is the num
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: scope_loss. The claim's 'let labs run proportionally more experiments' omits the context's condition '(holding the capability level of AI in those experiments fixed)' that limits the quote's 'you can run twice as many experiments'.

## 22. `2026-12-06-r1/davidson-compute-bottlenecks/10`

- **Source:** davidson-compute-bottlenecks, Counterarguments to the compute bottleneck objection, characters 15206 to 15335
- **Link / stance / kind:** L3 / supports / opinion
- **Claim:** Davidson argues near-frontier experiments cannot be a binding bottleneck because their number has fallen significantly over ten years while algorithmic progress did not slow.
- **Quote:** "Over the past ten years, the number of near-frontier experiments that the world has been able to run has significantly decreased!"
- **Source passage (quote in [[ ]]):** e number of 'near-frontier' experiments: experiments close in size to the largest training runs, e.g., experiments that use 1% of the lab's compute. And the number of near-frontier experiments is fixed. But this reply isn't convincing. Firstly, you might not need near-frontier experiments. You might instead be able to extrapolate from experiments that use increasingly small fractions of the lab's compute. Secondly, the argument proves too much. [[Over the past ten years, the number of near-frontier experiments that the world has been able to run has significantly decreased!]] Training run size has grown much faster than the world's total supply of AI compute. If these near-frontier experiments were truly a bottleneck on progress, AI algorithmic progress would have slowed down over the past 10 years. Takeaway: raise our estimate of ρ\rhoρ. (Or keep ρ\rhoρ the same, but replace 'compute' with '# experiments', which will weaken the case against SIE.) The implied 'max speed' for AI software progress implied by the econ
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: overstatement. The claim's 'cannot be a binding bottleneck' is stronger than the context, where the argument 'proves too much' and the reply 'isn't convincing', and the author only reasons that a bottleneck 'would have slowed' progress if it were binding.

## 23. `2026-12-06-r1/metr-survey-2026-05/02`

- **Source:** metr-survey-2026-05, Summary, characters 2780 to 2911
- **Link / stance / kind:** L1 / supports / measured
- **Claim:** Respondents retrospectively estimated 1.3x value uplift in March 2025 and 2x in March 2026, and forecast 2.5x for March 2027.
- **Quote:** "respondents retrospectively estimate 1.3x value of work in March 2025, estimate 2x in March 2026, and forecast 2.5x for March 2027."
- **Source passage (quote in [[ ]]):** rvey designers typically care about, whereas our sense is that it is common for respondents to think in terms of speed, and we expect that speed changes would typically overstate value changes. See methodological details here. Participants self-reported a median 1.4-2x change in the value in their work due to AI tools. The median self-reported speed change (which we expect to be higher than value change) is 3x. Using the same question wording, [[respondents retrospectively estimate 1.3x value of work in March 2025, estimate 2x in March 2026, and forecast 2.5x for March 2027.]] Responses are broadly internally consistent - correlations between different value change measures are moderate, only 3% of respondents showed anomalies in their answers that we feel is sufficient to remove them. There are tentative reasons to be skeptical of the magnitude of responses. METR staff give the lowest change in value answers of any subgroup we study. We expect that this might be due to METR staff having in mind past findings of ga
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 24. `2026-12-06-r1/metr-survey-2026-05/14`

- **Source:** metr-survey-2026-05, Willingness-to-accept analysis, characters 19802 to 19917
- **Link / stance / kind:** L1 / supports / measured
- **Claim:** The median participant claimed they would sacrifice 29% of their salary to keep AI tool access for one month, though the authors consider this evidence weak.
- **Quote:** "the median participant claims that they would sacrifice 29% of their salary to keep access to AI tools for 1 month."
- **Source passage (quote in [[ ]]):** d anticipated future value uplift compares with self-reported present value uplift in future. Appendix Exact phrasings of key questions Willingness-to-accept analysis If real in some sense, perceived changes in value of work due to AI on the order of 2x would appear to have major implications for revealed preferences. For instance, naively it seems like workers should be willing to make large sacrifices to retain access to AI tools. Indeed, [[the median participant claims that they would sacrifice 29% of their salary to keep access to AI tools for 1 month.]] Although we interpret this finding as suggesting broad consistency between average answers among our survey participants, we consider the evidence to be weak. First, we have many uncertainties about data quality. Our salary estimates come from Claude Opus 4.6 making a best estimate of base pay given the participants' employer and location; we have done some validation of these numbers, but not nearly enough to feel confident about their accura
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 25. `2026-12-06-r1/davidson-compute-bottlenecks/13`

- **Source:** davidson-compute-bottlenecks, Intro, characters 1788 to 1868
- **Link / stance / kind:** L3 / supports / opinion
- **Claim:** Davidson says an intelligence explosion could take AI from human-level to superintelligent in a few months or years.
- **Quote:** "You could shoot from human-level to superintelligent AI in a few months or years"
- **Source passage (quote in [[ ]]):** 's a good chance that compute bottlenecks don't slow down a software intelligence explosion until its late stages. Intro I recently copublished a report arguing that there might be a software intelligence explosion (SIE) - once AI R&D is automated (i.e. automating OAI), the feedback loop of AI improving AI algorithms could accelerate more and more without needing more hardware. If there is an SIE, the consequences would obviously be massive. [[You could shoot from human-level to superintelligent AI in a few months or years]] ; by default society wouldn't have time to prepare for the many severe challenges that could emerge (AI takeover, AI-enabled human coups, societal disruption, dangerous new technologies, etc). The best objection to an SIE is that progress might be bottlenecked by compute. We discuss this in the report, but I want to go into much more depth because it's a powerful objection and has been recently raised by some smart critics (e.g. this post from
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 26. `2026-12-06-r1/re-bench-2024/03`

- **Source:** re-bench-2024, 1 Introduction, characters 5866 to 5933
- **Link / stance / kind:** L1 / supports / measured
- **Claim:** AI agents submit new solutions over 10 times faster than human experts, though most agent solutions score close to zero.
- **Quote:** "agents submit new solutions over 10 times faster than human experts"
- **Source passage (quote in [[ ]]):** t (Figure 2). However, humans display better returns to increasing time budgets, exceeding the best agent scores when given 8 hours, and continuing to improve rapidly under longer total time budgets when evaluated through best-of-k (i.e., using the result from the most successful of k independent experts) with more samples. Qualitatively, we find that most agent solutions score close to 0 (i.e. do not improve on the reference solution), but that [[agents submit new solutions over 10 times faster than human experts]] , and occasionally find very successful approaches. Notably, both o1-preview and Claude 3.5 Sonnet find distinct solutions to our kernel optimization problem that beat the efforts of all 9 human experts (see Figure 18). 2 By "frontier AI R&D" we mean the research programs and activities that go into designing and scaling the most advanced general-purpose models. 2 Figure 2: Best score@k results observed by total time budget across different a
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: extrapolation. The clause 'though most agent solutions score close to zero' is not in the quote, which only states that agents submit new solutions over 10 times faster than human experts.

## 27. `2026-12-06-r1/epoch-how-fast-algorithms/07`

- **Source:** epoch-how-fast-algorithms, What This Means for AI Progress, characters 9725 to 9924
- **Link / stance / kind:** L2 / supports / reported
- **Claim:** Tom Davidson argues that researchers can extrapolate from smaller experiments and notes algorithmic progress has not slowed despite fewer frontier-scale runs.
- **Quote:** "Tom Davidson challenges this,6 arguing that researchers might extrapolate from smaller experiments and noting that algorithmic progress hasn’t slowed despite fewer truly frontier-scale runs globally."
- **Source passage (quote in [[ ]]):** mpute, potentially accelerating progress in resource-constrained environments. But they remain small peanuts compared to the capability gains from compute-dependent algorithms, whose dominance suggests that access to large-scale compute confers a significant research advantage. It lets organizations test and validate the very algorithms that provide the largest gains - algorithms that might look unpromising or even detrimental at smaller scales. [[Tom Davidson challenges this,6 arguing that researchers might extrapolate from smaller experiments and noting that algorithmic progress hasn't slowed despite fewer truly frontier-scale runs globally.]] This is a fair point, but I suspect it overlooks how much the definition of "small" has shifted for leading labs. Experiments on dozens or hundreds of H100s, while "small" relative to a full GPT-4 training run, represent vast compute resources compared to just a few years ago or what independent researchers can access. These "mid-scale" experiments likely provide enough signal - guided, as Davidson notes, by researcher taste and theoretical unde
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: overstatement, scope_loss. The quote's "arguing that researchers might extrapolate" becomes the claim's "argues that researchers can extrapolate" (hedge dropped), and "fewer truly frontier-scale runs globally" loses the word "globally".

## 28. `2026-12-06-r1/epoch-can-ai-automate-epoch/10`

- **Source:** epoch-can-ai-automate-epoch, Models converge on similar ideas, despite a large idea space, characters 19326 to 19387
- **Link / stance / kind:** L3 / weakens / measured
- **Claim:** On open-ended tasks, models often converge on similar ideas despite a large idea space, which may limit the diversity of research directions explored.
- **Quote:** "However, we find that models often converge on similar ideas."
- **Source passage (quote in [[ ]]):** t pushes for more descriptive captions: Descriptions are thin paraphrases: UBS 'Everyone gets free public services' drops 'covering all basic needs, including food and housing'; UBC 'Everyone gets capital that earns a return' drops 'their own' Feedback from Fable 5.1 subagent Models converge on similar ideas, despite a large idea space On open-ended tasks with many possible directions, we may expect models to produce a diverse range of ideas. [[However, we find that models often converge on similar ideas.]] For example, when we tasked models with creating a Data Insight using Epoch's polling data, Fable 5.1, Gemini 3.8 Flash, and Grok 4.6 all converged on the same topic: Fable 5.1, Gemini 3.8 Flash, and Grok 4.6 on "Polling" task The idea space is somewhat more limited here, since models have to work within the polling dataset and avoid topics that have already been published. Yet there are still enough candidates that we did not expect three out o
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: extrapolation. The quote only says 'models often converge on similar ideas', while the claim adds that this 'may limit the diversity of research directions explored', an inference the quote does not make.

## 29. `2026-12-06-r1/metr-uplift-2026-02/07`

- **Source:** metr-uplift-2026-02, Wider adoption of AI has made it more difficult to measure task-level productivity, characters 6487 to 6599
- **Link / stance / kind:** L2 / mixed / reported
- **Claim:** METR says time-differences within the study may not represent value-differences, because developers using agentic AI shift to different types of tasks that lean on AI's strengths.
- **Quote:** "the time-differences within the study may not represent value-differences, due to the substitution in task-type."
- **Source passage (quote in [[ ]]):** te, $50/hour instead of $150/hour in the original study, and this also likely contributed to the higher selection. We also noticed some other problems, though we judged the magnitude of these to be less severe: Some developers told us the types of tasks they attempted were different with agentic AI, leaning on the strengths of AI. This has two effects (a) the task-selection will be different between those in our study and those outside it; (b) [[the time-differences within the study may not represent value-differences, due to the substitution in task-type.]] Some developers told us the quality of the final work, for a given task, was different between AI-allowed and AI-disallowed conditions, e.g. differences in subjective code quality, or the amount of documentation or tests they chose to create. Some developers were less likely to complete tasks that they submitted if they were assigned to the AI-disallowed condition. One developer did not complete any of the tasks that were assigned to the AI-di
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: extrapolation. The phrase 'developers using agentic AI shift to different types of tasks that lean on AI's strengths' goes beyond the quote's 'substitution in task-type', and the 'lean on AI's strengths' mechanism comes from the surrounding text.

## 30. `2026-12-06-r1/davidson-compute-bottlenecks/02`

- **Source:** davidson-compute-bottlenecks, Abstract, characters 1045 to 1095
- **Link / stance / kind:** L2 / weakens / opinion
- **Claim:** The strongest objection is that AI progress requires compute-heavy experiments, so beyond some point faster progress may be impossible without more compute.
- **Quote:** "making progress requires compute-heavy experiments"
- **Source passage (quote in [[ ]]):** ing stock This is a rough research note - we're sharing it for feedback and to spark discussion. We're less confident in its methods and conclusions. Abstract Automating AI R&D might lead to a software intelligence explosion, where AI improving AI algorithms leads to accelerating progress without any additional hardware. One of the strongest objections to a software intelligence explosion is that AI progress could get bottlenecked by compute: [[making progress requires compute-heavy experiments]] , and perhaps beyond a certain point it won't be possible to accelerate any more without increasing the amount of compute available. In this post, I set out the reasons I don't ultimately find this objection convincing, and conclude that there's a good chance that compute bottlenecks don't slow down a software intelligence explosion until its late stages. Intro I recently copublished a report arguing that there might be a software intelligence
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: quantifier_drift, extrapolation. The claim says 'The strongest objection' where the context says 'One of the strongest objections', and adds 'so beyond some point faster progress may be impossible without more compute', which the quote 'making progress requires compute-heavy experiments' does not state.

