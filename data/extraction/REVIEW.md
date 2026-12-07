# Review sample

Run(s): 2026-12-06-r1. Sample of 30 out of 141 queued items, seed 20261206, stratified by pipeline status: verified 15 of 88, flagged 15 of 53.

For each item, fill in **human verdict** with `ok` or one error type, and a note if useful.
Error types: overstatement, quantifier_drift, scope_loss, date_drift, causal_upgrade, stance_flip, speculation_as_result, attribution_error, extrapolation, link_mismatch, quote_not_found, other.
Judge the claim against the source passage. Label first, then read the pipeline verdict below your label: items are shuffled across statuses so that the order gives nothing away. `ok` on a flagged item means the checker was wrong to flag it; an error type on a verified item means the pipeline missed it.

## 1. `2026-12-06-r1/metr-rct-2025/04`

- **Source:** metr-rct-2025, 1 Introduction, characters 6925 to 7029
- **Link / stance / kind:** L1 / supports / opinion
- **Claim:** The authors caution that the result does not imply future models will not speed up developers in this exact setting, given rapid recent progress in AI capabilities.
- **Quote:** "speed up developers in this exact setting—this is a salient possibility given the rapid pace of progress"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** erience using the Cursor IDE. 2 imental artifacts, the slowdown effect appears broadly robust across a wide range of experimental design decisions. That said, many of the factors we find evidence for contributing to slowdown are specific to the setting we study-these results do not imply that current AI systems are not useful in many realistic, economically relevant settings. Furthermore, these results do not imply that future models will not [[speed up developers in this exact setting-this is a salient possibility given the rapid pace of progress]] in AI capabilities recently [2]. Finally, it remains possible that further improvements to current AI systems (e.g. better prompting/agent scaffolding, or domain-specific finetuning) could yield positive speedup in this setting. Nonetheless, our results reveal a large disconnect between perceived and actual AI impact on developer productivity. Despite widespread adoption of AI tools and confident predictions of positive speedup from both experts
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 2. `2026-12-06-r1/re-bench-2024/07`

- **Source:** re-bench-2024, 1 Introduction, characters 7528 to 7595
- **Link / stance / kind:** L2 / weakens / opinion
- **Claim:** The authors note the environments are smaller in scope with clearer objectives and shorter feedback loops than real research engineering, so results may overestimate agent capability.
- **Quote:** "For example, our environments are smaller in scope and have clearer"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** being said, current AI agents are substantially cheaper than human experts per unit time, suggesting that there may be ways to greatly improve AI agent performance in a given time budget by using additional tokens (see Section 6 for more discussion, and Figure 11 for a version of this graph with labor cost on the x-axis). We then discuss ways in which this evaluation may over- or under-estimate the capabilities of AI agents relative to humans. [[For example, our environments are smaller in scope and have clearer]] objectives and shorter feedback loops compared to real-world research engineering. On the other hand, the cost of generation tokens is very cheap relative to human labor, suggesting that optimization of scaffolding and compute usage could substantially improve AI agent performance from what we show here. The remainder of this paper details our methodology, results and analysis. Section 2 provides background on AI R&D automation risk and current
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: extrapolation. 'so results may overestimate agent capability' is not in the quote; the surrounding text says the evaluation may over- or under-estimate agent capabilities, and the claim keeps only the overestimate direction.

## 3. `2026-12-06-r1/epoch-can-ai-automate-epoch/05`

- **Source:** epoch-can-ai-automate-epoch, Fable 5.1 and GPT-6 Astra are broadly tied in the lead, characters 8559 to 8698
- **Link / stance / kind:** L2 / weakens / measured
- **Claim:** Frontier closed-weight models consistently missed implicit conventions such as Epoch's visual style and audience interests despite ample reference material.
- **Quote:** "These models consistently missed implicit conventions that humans would pick up, such as our visual style or what our audience cares about."
- **Source passage (quote in [[ ]]):** otlib chart and our website repository of instructions and reusable chart components, evaluated models were asked to restyle the chart to match Epoch's house style. We now largely automate this step in our own work. Even so, these frontier closed-weight models fall short of fully automating our work due to gaps in the more open-ended parts. One common pattern was failing to pick up Epoch's standards, despite being given ample reference material. [[These models consistently missed implicit conventions that humans would pick up, such as our visual style or what our audience cares about.]] Their research judgment was also weak: they struggled to design informative experiments and often presented results from flawed setups as key findings. Open-weight models struggle where closed-weight models are reliable Open-weight models lag further behind. They struggle not only on the open-ended parts of tasks, but also on the well-defined parts that closed-weight models handle reliably. We can see this through one of our Data Insight Genera
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: extrapolation. The quote says 'These models consistently missed implicit conventions', but the claim adds 'despite ample reference material', which appears only in the neighbouring sentence and not in the quote.

## 4. `2026-12-06-r1/metr-survey-2026-05/10`

- **Source:** metr-survey-2026-05, Footnotes, characters 25847 to 26035
- **Link / stance / kind:** L3 / weakens / opinion
- **Claim:** The authors say value gains are only a proxy for whether AI is causing additional AI progress overall, not just for individual researchers.
- **Quote:** "this still is only a proxy answer for the question we really care about, which is whether AI capabilities are causing additional AI progress overall, not just for individual AI researchers"
- **Source passage (quote in [[ ]]):** r (ii), which leads them to overestimate productivity improvements (after they substitute into higher-uplift, lower-value tasks). ↩︎ Hopefully our survey also gets people thinking more concretely about their work and uses measures that better track what we care about , but our work to validate this is limited, and in feedback people report survey fatigue, which pushes against this. ↩︎ Further, even if we did succeed in capturing value gains, [[this still is only a proxy answer for the question we really care about, which is whether AI capabilities are causing additional AI progress overall, not just for individual AI researchers]] (e.g. incorporating change in organizational structure, and autonomous AI research contributions). ↩︎ There are other consistency analyses we could perform with existing survey materials, for example mapping plausible ranges of uplift given work time allocation and AI usage intensity by work time category. ↩︎ In particular, selection for people who start and finish surveys, perhaps because they have thought a lot about the topic in question,
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 5. `2026-12-06-r1/metr-uplift-2026-02/11`

- **Source:** metr-uplift-2026-02, Other means of measuring productivity, characters 8835 to 8897
- **Link / stance / kind:** L1 / supports / reported
- **Claim:** Roughly 4% of GitHub commits are authored by Claude Code, an aggregate indicator of agentic AI adoption in software development.
- **Quote:** "approximately 4% of GitHub commits are authored by Claude Code"
- **Source passage (quote in [[ ]]):** loper productivity is an important input to AI R&D acceleration, and so we plan to continue exploring the following lines of research: More intensive experiments. The selection issues would be alleviated if we had higher compliance, which could be achieved if we run shorter intense experiments, and possibly pay higher rates. Observational data. There are many rich data sources on AI use in software development - from aggregate statistics (e.g. [[approximately 4% of GitHub commits are authored by Claude Code]] ) to fine-grained transcripts (e.g. Sarkar (2025)). We intend to continue observation of our pool of open-source developers to understand how AI is used. Questionnaires. Despite the difficulty of interpreting self-reported productivity counterfactuals, and thus their potential biases, we are optimistic that careful choice of survey questions, along with time-use studies, could produce useful signals. Fixed-task experiments. Our original study w
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: link_mismatch. The quote gives an approximately 4% share of GitHub commits authored by Claude Code, which describes adoption and says nothing about task speed-up (L1), so the 'supports' stance does not follow.

## 6. `2026-12-06-r1/davidson-compute-bottlenecks/07`

- **Source:** davidson-compute-bottlenecks, Counterarguments to the compute bottleneck objection, characters 13572 to 13645
- **Link / stance / kind:** L2 / supports / reported
- **Claim:** A survey of 8 AI researchers by Lifland and Kokotajlo gave a median guess that moving from median-employee to top-employee quality researchers would raise the pace of AI progress by a factor of 6.
- **Quote:** "would increase the pace of AI progress by a factor of 6 (median estimate)"
- **Source passage (quote in [[ ]]):** itively loaded - smarts help a lot. And the core dynamic of the SIE is that AI is becoming smarter over time (though I expect getting more parallel copies to also play an important role). Economic estimates of ρ\rhoρ don't speak to that dynamic at all. A post from Eli Lifland and Daniel Kokotajlo surveys 8 AI researchers, who guess that moving from "all researchers as good as the median employee" to "all researchers as good as the top employee" [[would increase the pace of AI progress by a factor of 6 (median estimate)]] , suggesting that "smarter researchers" is a very big effect within the range of top human experts. Similarly, the economic estimates don't speak to the effects of AI thinking speed increasing during an SIE. Takeaway: raise our estimate of ρ\rhoρ. I'd expect the gains from "more, smarter, faster workers" to be less bottlenecked than the benefits from just "more workers". The bottleneck is not compute but 'number of experiments', and experiment
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 7. `2026-12-06-r1/forethought-interviews-2025/11`

- **Source:** forethought-interviews-2025, Introduction, characters 3756 to 3910
- **Link / stance / kind:** L1 / mixed / reported
- **Claim:** As of the paper, AI systems could complete some AI R&D tasks but had not surpassed expert humans on 8-hour AI R&D coding tasks.
- **Quote:** "Currently, AI systems can complete some tasks related to AI R&D, but they have not surpassed expert human-level capabilities on 8-hour AI R&D coding tasks"
- **Source passage (quote in [[ ]]):** cution Elimination of subtle bugs Improved resource allocation Faster analysis of experimental results Rapid iteration on research ideas Table 1: A summary of our main takeaways. Introduction Recent advances in large language models (LLMs) have enabled novel ways for AI to accelerate the work of AI researchers. Coding copilots enable quick generation of short snippets of code, augmenting the work of software engineers (Ziegler et al., 2022). [[Currently, AI systems can complete some tasks related to AI R&D, but they have not surpassed expert human-level capabilities on 8-hour AI R&D coding tasks]] (Wijk et al., 2024). Capabilities related to accelerating AI R&D are an important consideration for accurately modeling AI capabilities progress. Some have suggested that AI automating a large fraction of AI research could result in rapid increases in AI capabilities (Davidson, 2023), potentially leading to an intelligence explosion (OpenAI, 2023). Such scenarios are highlighted as potentially dangerous in the safety frameworks of OpenAI (OpenA
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: attribution_error. The quote is followed by the citation '(Wijk et al., 2024)', so the finding belongs to cited work, yet the claim presents it as 'As of the paper'.

## 8. `2026-12-06-r1/epoch-can-ai-automate-epoch/03`

- **Source:** epoch-can-ai-automate-epoch, Fable 5.1 and GPT-6 Astra are broadly tied in the lead, characters 8274 to 8324
- **Link / stance / kind:** L1 / supports / reported
- **Claim:** Epoch now largely automates the chart restyling step in its own work.
- **Quote:** "We now largely automate this step in our own work."
- **Source passage (quote in [[ ]]):** iled at tasks such as porting an article to Substack. When we tried this again with newer models, they succeeded. We even removed a graphic design task from our suite since Fable 5.1 produced an Epoch-quality output. This design task was more straightforward than others: given a Matplotlib chart and our website repository of instructions and reusable chart components, evaluated models were asked to restyle the chart to match Epoch's house style. [[We now largely automate this step in our own work.]] Even so, these frontier closed-weight models fall short of fully automating our work due to gaps in the more open-ended parts. One common pattern was failing to pick up Epoch's standards, despite being given ample reference material. These models consistently missed implicit conventions that humans would pick up, such as our visual style or what our audience cares about. Their research judgment was also weak: they struggled to design informative
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 9. `2026-12-06-r1/re-bench-2024/10`

- **Source:** re-bench-2024, 3.3 Coverage of key AI R&D challenges, characters 30098 to 30193
- **Link / stance / kind:** L2 / weakens / opinion
- **Claim:** The authors acknowledge that the limited number of environments and short time horizons leave significant gaps in coverage of AI R&D.
- **Quote:** "number of environments and short time horizons inevitably leave some significant gaps, which we"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** ill be maintainable and expandable over time, making design tradeoffs. • Challenging and novel math/theory work. • Creating effective metrics which can then be optimized for. • Environments that demand more generalization/transfer from solutions. • Environments with more overlapping or poorly defined constraints/goals. • Greater engineering complexity. Overall, we believe our suite covers a reasonable variety of AI R&D challenges-but the limited [[number of environments and short time horizons inevitably leave some significant gaps, which we]] hope to address in future iterations of this benchmark. 10 Source Unique Baseliners Total Runs Avg Score ML RS/RE hiring process Professional network Graduate student outreach 43 11 7 45 17 9 0.48 0.98 0.83 Total 61 71 0.64 Table 5: Summary statistics for our human expert baseline runs. 3.4 Comparison to human experts To facilitate direct comparison with human expert performance and ensure our evaluation achieves our second desi
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: quantifier_drift. The quote says the limits 'leave some significant gaps', but the claim drops 'some' and states 'leave significant gaps' without limit.

## 10. `2026-12-06-r1/whitfill-wu-2025/05`

- **Source:** whitfill-wu-2025, 5 conclusion, characters 22625 to 22786
- **Link / stance / kind:** L2 / weakens / measured
- **Claim:** The frontier experiments model indicates compute and labor are strong complements, so gains in cognitive labor alone may not suffice to drive explosive progress without proportional compute increases.
- **Quote:** "compute and labor are strong complements (σ ≈ 0), indicating that gains in cognitive labor alone may not suffice to drive explosive progress without proportional"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** nant of whether such an outcome is plausible. Empirically, we estimate σ using a novel panel dataset of four leading AI firms from 2014 to 2024. Our baseline model suggests that compute and labor are strong substitutes, implying that recursive self-improvement could plausibly accelerate without being bottlenecked by compute. However, in our alternative model-which accounts for the increasing demands of frontier-scale experiments-we estimate that [[compute and labor are strong complements (σ ≈ 0), indicating that gains in cognitive labor alone may not suffice to drive explosive progress without proportional]] increases in compute capacity. These results imply that the feasibility of a software-only intelligence explosion is highly sensitive to the structure of the AI research production function. If progress hinges on frontier-scale experiments, then compute constraints may remain a binding bottleneck, even as AI systems take over cognitive labor. Conversely, if smaller-scale experiments can be effectively leveraged or extrapolated, recursive self-im
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 11. `2026-12-06-r1/whitfill-wu-2025/03`

- **Source:** whitfill-wu-2025, 2.2 Conditions for a Software-Only Intelligence Explosion, characters 10013 to 10158
- **Link / stance / kind:** L3 / mixed / model
- **Claim:** The authors' model implies that a software-only intelligence explosion is plausible if σ > 1 but not if σ < 1, so σ is the crucial parameter.
- **Quote:** "Therefore, σ crucially affects the plausibility of a software-only intelligence explosion. If σ > 1 then it is plausible, but if σ < 1 it is not."
- **Source passage (quote in [[ ]]):** nd it possible that ϕ + λ > 1, although the evidence is imperfect and mixed across various contexts. Therefore, if σ > 1, then a software-only intelligence explosion looks at least possible. However, if σ < 1, then a software-only intelligence explosion occurs only if ϕ > 1. But if this condition held, we could get an intelligence explosion with constant, human-only research input. While not impossible, we find this condition fairly implausible. [[Therefore, σ crucially affects the plausibility of a software-only intelligence explosion. If σ > 1 then it is plausible, but if σ < 1 it is not.]] 5 There is a small notation difference as they denote the explosion condition as a fraction (e.g., λ/(1 - ϕ) > 1), while we express it as a sum. 7 2.3 Deriving the Estimation Equation We will estimate σ by looking at how AI firms allocate research compute and human labor from 2014 to 2024. Of course, throughout this time period, the AI firms have been doing more than allocating merely research compute and human labor. Their activities incl
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: scope_loss. The claim's 'not if σ < 1' drops the context's 'occurs only if ϕ > 1' route and the 'While not impossible' hedge that qualify the quote's 'it is not'.

## 12. `2026-12-06-r1/forethought-interviews-2025/10`

- **Source:** forethought-interviews-2025, Overall Pace of AI Capabilities Advancement, characters 9831 to 9949
- **Link / stance / kind:** L3 / weakens / reported
- **Claim:** One researcher hypothesized that after readily available advances are exploited, further algorithmic improvements would show diminishing returns without more compute.
- **Quote:** "further algorithmic improvements would yield diminishing returns without commensurate increases in computational power"
- **Source passage (quote in [[ ]]):** ic data. Combining these effects could lead to better utilization of existing compute. Overall Pace of AI Capabilities Advancement Researchers estimated that the overall pace of AI progress might be between 2 and 20 times faster in this scenario (over the discussed timeframes), although they emphasized their high degree of uncertainty. See more details in Appendix C. One researcher hypothesized that after exploiting readily available advances, [[further algorithmic improvements would yield diminishing returns without commensurate increases in computational power]] . However, the researcher mentioned that there could still be improvements to data, architectures, optimizers, loss functions, and different aspects of training. Another researcher thought that progress would speed up because there would probably be a paradigm shift, similar to the discovery of transformers, over the next 3-10 years, which would encourage exploratory work. Abundant cognitive labor would significantly accelerate the speed of this
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: quantifier_drift. The claim says 'without more compute', but the quote says 'without commensurate increases in computational power', so the proportionality condition is dropped.

## 13. `2026-12-06-r1/epoch-can-ai-automate-epoch/02`

- **Source:** epoch-can-ai-automate-epoch, Fable 5.1 and GPT-6 Astra are broadly tied in the lead, characters 7938 to 8040
- **Link / stance / kind:** L1 / supports / measured
- **Claim:** The authors removed a graphic design task from their suite because Fable 5.1 produced an Epoch-quality output on it.
- **Quote:** "We even removed a graphic design task from our suite since Fable 5.1 produced an Epoch-quality output."
- **Source passage (quote in [[ ]]):** es and lead on most individual task categories as well. Their lead comes mostly from reliability on the well-defined parts of our tasks, such as coding and computational analysis, where their outputs were consistently accurate. Computer use was also far more capable than we expected. Earlier this year, frontier closed-weight models failed at tasks such as porting an article to Substack. When we tried this again with newer models, they succeeded. [[We even removed a graphic design task from our suite since Fable 5.1 produced an Epoch-quality output.]] This design task was more straightforward than others: given a Matplotlib chart and our website repository of instructions and reusable chart components, evaluated models were asked to restyle the chart to match Epoch's house style. We now largely automate this step in our own work. Even so, these frontier closed-weight models fall short of fully automating our work due to gaps in the more open-ended parts. One common pattern was failing to pick
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 14. `2026-12-06-r1/whitfill-wu-2025/06`

- **Source:** whitfill-wu-2025, 5 conclusion, characters 22990 to 23073
- **Link / stance / kind:** L2 / weakens / opinion
- **Claim:** If progress hinges on frontier-scale experiments, compute constraints may remain a binding bottleneck even as AI systems take over cognitive labor, limiting how far faster cognitive work raises research throughput.
- **Quote:** "hinges on frontier-scale experiments, then compute constraints may remain a binding"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** h accounts for the increasing demands of frontier-scale experiments-we estimate that compute and labor are strong complements (σ ≈ 0), indicating that gains in cognitive labor alone may not suffice to drive explosive progress without proportional increases in compute capacity. These results imply that the feasibility of a software-only intelligence explosion is highly sensitive to the structure of the AI research production function. If progress [[hinges on frontier-scale experiments, then compute constraints may remain a binding]] bottleneck, even as AI systems take over cognitive labor. Conversely, if smaller-scale experiments can be effectively leveraged or extrapolated, recursive self-improvement may proceed with less dependence on compute. We caution that our findings should be interpreted with care. The analysis is limited by data availability, particularly in the construction of research compute and wage measures. Moreover, the small sample size and modeling assumpt
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: extrapolation. The phrase 'limiting how far faster cognitive work raises research throughput' adds a throughput conclusion, while the quote speaks only of compute as a 'binding' bottleneck for explosive progress.

## 15. `2026-12-06-r1/metr-survey-2026-05/11`

- **Source:** metr-survey-2026-05, Footnotes, characters 26759 to 26954
- **Link / stance / kind:** L3 / weakens / opinion
- **Claim:** The authors say they do not know how to map respondent-level productivity data to how much faster AI capabilities progress as a result of AI.
- **Quote:** "The deeper problem is that we do not know how to map respondent-level data to the larger question we care about – how much faster AI capabilities progress is going as a result of AI capabilities."
- **Source passage (quote in [[ ]]):** age intensity by work time category. ↩︎ In particular, selection for people who start and finish surveys, perhaps because they have thought a lot about the topic in question, or have unusual views on AI usage. ↩︎ Note that it is not obvious which summary statistic is most appropriate. One justification for geometric mean as a summary statistic for our data might be that participants have multiplicative response errors, which seems plausible. [[The deeper problem is that we do not know how to map respondent-level data to the larger question we care about - how much faster AI capabilities progress is going as a result of AI capabilities.]] ↩︎ In fact, we are surprised that the gap between speed and value measures is not larger. We expected many cases where people were substituting into very different tasks (e.g. academics using AI web development capabilities to make small websites) which would provide small increases in value but naively suggest dramatic time savings (e.g. the website might have taken 30x as long, which would mean that if you later spent 4 hours of your working
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 16. `2026-12-06-r1/epoch-how-fast-algorithms/04`

- **Source:** epoch-how-fast-algorithms, What This Means for AI Progress, characters 10940 to 11055
- **Link / stance / kind:** L2 / weakens / opinion
- **Claim:** Compute-dependent advances are hard to find and hard to verify but give the biggest performance returns, so takeoff pace depends on how hard they are to discover.
- **Quote:** "Compute-dependent advances are hard to find and non-trivial to verify, but give the biggest returns on performance."
- **Source passage (quote in [[ ]]):** labs maintain an edge not just through scale, but by efficiently exploring the algorithmic space at scales large enough to reveal compute-dependent effects. The path to recursive self-improvement, then, seems likely to depend more on how easily AI systems can discover the compute-dependent advances that constitute the heavy tail - note that nearly all the compute-dependent advances we could find was the transformer and some of its derivatives.7 [[Compute-dependent advances are hard to find and non-trivial to verify, but give the biggest returns on performance.]] The pace of takeoff, then, depends on the relative difficulty and infrequency of discovering them. If you take one thing from our work, then, let it be that shorter timelines depend not only on algorithmic advances in the abstract being easier to find, but on compute-dependent algorithmic advances being easier to find. Hardware controls (like export restrictions) will slow progress by hindering the discovery and validation of major compute-depen
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: extrapolation. The quote says only that compute-dependent advances are "hard to find and non-trivial to verify", while the claim's added conclusion "so takeoff pace depends on how hard they are to discover" is an inference the quote does not make (the takeoff sentence comes only later in the surrounding text).

## 17. `2026-12-06-r1/metr-uplift-2026-02/12`

- **Source:** metr-uplift-2026-02, Wider adoption of AI has made it more difficult to measure task-level productivity, characters 5659 to 5836
- **Link / stance / kind:** L1 / supports / opinion
- **Claim:** METR expects that as AI capabilities and developer expectations grow, selection effects will become more dramatic and further limit the validity of this study design.
- **Quote:** "As AI capabilities continue to increase and developers’ expectations grow as well, these effects will only get more dramatic, further limiting the validity of this study design."
- **Source passage (quote in [[ ]]):** implies we are systematically missing tasks which have high expected uplift from AI. Together, these effects make it likely that our estimate reported above is a lower-bound on the true productivity effects of AI on these developers. The selection effects seem to affect a minority share of developers and of tasks, which limits the degree of bias. However we are likely missing data on the most active adopters of AI, who may be of most interest. [[As AI capabilities continue to increase and developers' expectations grow as well, these effects will only get more dramatic, further limiting the validity of this study design.]] Based on our interviews and surveys we believe the increase in selection is primarily due to higher expectation of AI-driven uplift by our developers. However the second study also had a lower pay rate, $50/hour instead of $150/hour in the original study, and this also likely contributed to the higher selection. We also noticed some other problems, though we judged the magnitude of these to be less severe: Some developers told us the types of
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 18. `2026-12-06-r1/metr-rct-2025/10`

- **Source:** metr-rct-2025, Table 1, characters 32767 to 32807
- **Link / stance / kind:** L2 / weakens / measured
- **Claim:** Developers accepted fewer than 44% of AI generations, a low-reliability factor the authors list as likely contributing to the slowdown.
- **Quote:** "Developers accept <44% of AI generations"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** ey are more familiar with • Developers report that their experience makes it difficult for AI to help them • Developers average 5 years experience and 1,500 commits on repositories High developer familiarity with repositories (C.1.2) Large and complex repositories (C.1.3) Æ • Developers report AI performs worse in large and complex environments • Repositories average 10 years old with >1,100,000 lines of code Low AI reliability (C.1.4) Æ • [[Developers accept <44% of AI generations]] • Majority report making major changes to clean up AI code • 9% of time spent reviewing/cleaning AI outputs Implicit repository context (C.1.5) Æ • Developers report AI doesn't utilize important tacit knowledge or context Factors with unclear effect on slowdown Factor Type Relevant Observations Experimentally driven overuse of AI (C.2.1) e • Developers sometimes report overuse due to experiment • Similar slowdown from developers reporti
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 19. `2026-12-06-r1/metr-rct-2025/11`

- **Source:** metr-rct-2025, Table 1, characters 33590 to 33653
- **Link / stance / kind:** L2 / mixed / measured
- **Claim:** Developers wrote 47% more lines of code per forecasted hour in AI-allowed issues, which the authors treat as an unclear factor (possible scope increase) rather than a productivity gain.
- **Quote:** "47% more lines of code per forecasted hour in AI-allowed issues"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** of AI (C.2.1) e • Developers sometimes report overuse due to experiment • Similar slowdown from developers reporting overuse vs. normal use Unrepresentative (C.2.2) e • Developers report issues are standard but on the shorter side • Excludes non-programming tasks developers complete in normal work AI increasing issue scope (C.2.3) e • Developers who report scope creep see less slowdown • Mixed developer reports on AI's impact on scope • [[47% more lines of code per forecasted hour in AI-allowed issues]] Bias from issue completion order (C.2.4) e • Developers decide order post randomization Sampling bias in developer recruitment (C.2.5) e • Developers who rely heavily on AI may be less likely to participate Trading speed for ease (C.2.6) Ý • Some developers report using AI is less effortful • High developer retention on Cursor Low quality initial pull requests (C.2.7) Ý • Minor difference in mean post-review times between conditions
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: extrapolation. The quote gives '47% more lines of code per forecasted hour' and the surrounding text places it under an unclear scope-increase factor, but 'rather than a productivity gain' appears nowhere in the quote or surrounding text.

## 20. `2026-12-06-r1/metr-rct-2025/07`

- **Source:** metr-rct-2025, 4.1 Key Caveats, characters 36801 to 36895
- **Link / stance / kind:** L1 / mixed / opinion
- **Claim:** The authors note their results are consistent with substantial AI speed-up in small greenfield projects or unfamiliar codebases, so the slowdown is setting-specific.
- **Quote:** "projects or development in unfamiliar codebases seeing substantial speedup from AI assistance."
- **Source passage (quote in [[ ]]):** ainst overgeneralizing on the basis of our results. The slowdown we observe does not imply that current AI tools do not often improve developer's productivity-we find evidence that the high developer familiarity with repositories and the size and maturity of the repositories both contribute to the observed slowdown, and these factors do not apply in many software development settings. For example, our results are consistent with small greenfield [[projects or development in unfamiliar codebases seeing substantial speedup from AI assistance.]] AI-specific factors We expect that AI systems that have higher fundamental reliability, lower latency, and/or are better elicited (e.g. via more inference compute/tokens, more skilled prompting/scaffolding, or explicit fine-tuning on repositories) could speed up developers in our setting (i.e. experienced open-source developers on large repositories). Agents can make meaningful progress on issues We have preliminary evidence (forthcoming) that f
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: extrapolation. The quote says only that unfamiliar codebases see 'substantial speedup from AI assistance', and the claim's conclusion 'so the slowdown is setting-specific' is an inference the quote does not make.

## 21. `2026-12-06-r1/re-bench-2024/06`

- **Source:** re-bench-2024, 4.1 Agent performance by time spent, characters 38027 to 38146
- **Link / stance / kind:** L1 / weakens / measured
- **Claim:** Agents' observed progress is rapid at first but slows after the first few hours.
- **Quote:** "We observe o1-preview and Claude 3.5 Sonnet making rapid progress initially, but slowing down after the first few hours"
- **Source passage (quote in [[ ]]):** the time waiting for computations to finish). We did not count pauses due to API rate limits or other API errors toward the agents' time usage. More details on agent and human evaluation procedures and API latency can be found in Appendix A. 4.1 Agent performance by time spent We evaluate how agent scores evolve over time, by averaging over log-linear interpolations of scores achieved by the agent across 3 to 5 8-hour attempts per environment. [[We observe o1-preview and Claude 3.5 Sonnet making rapid progress initially, but slowing down after the first few hours]] (see Figure 5), while human experts are slow to start but then make rapid progress. We also note that the AIDE scaffold seems to do better in this setting, continuing to make occasional progress after the Modular agent has stopped. 4.2 Agent performance by number of samples Instead of doing one long run, we also consider best-of-k evaluations with shorter time limits for individual attempts, spending the same total time budget. In these experi
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 22. `2026-12-06-r1/re-bench-2024/01`

- **Source:** re-bench-2024, 1 Introduction, characters 5439 to 5539
- **Link / stance / kind:** L1 / mixed / measured
- **Claim:** Humans show better returns to increasing time budgets than agents, exceeding the best agent scores at 8 hours, which limits how far short-budget agent advantages extend.
- **Quote:** "humans display better returns to increasing time budgets, exceeding the best agent scores when given"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** completing these tasks under equivalent conditions to those used for agents • score@k results (best score obtained across sample of k runs, similar to pass@k [1]) from o1-preview and Claude 3.5 Sonnet in two different scaffolds across different time limits and number of samples. • Qualitative analysis of task characteristics and agent limitations. All of the AI agents we evaluated outperform humans with a 2-hour time budget (Figure 2). However, [[humans display better returns to increasing time budgets, exceeding the best agent scores when given]] 8 hours, and continuing to improve rapidly under longer total time budgets when evaluated through best-of-k (i.e., using the result from the most successful of k independent experts) with more samples. Qualitatively, we find that most agent solutions score close to 0 (i.e. do not improve on the reference solution), but that agents submit new solutions over 10 times faster than human experts, and occasionally find very successful approaches. Nota
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: extrapolation. The clause 'which limits how far short-budget agent advantages extend' does not appear in the quote, which reports only that humans show better returns and exceed the best agent scores at 8 hours.

## 23. `2026-12-06-r1/whitfill-wu-2025/02`

- **Source:** whitfill-wu-2025, 2.2 Conditions for a Software-Only Intelligence Explosion, characters 9839 to 9947
- **Link / stance / kind:** L3 / weakens / model
- **Claim:** If compute and labor are complements (σ < 1), a software-only intelligence explosion would require ideas not getting harder to find, a condition the authors find fairly implausible.
- **Quote:** "But if this condition held, we could get an intelligence explosion with constant, human-only research input."
- **Source passage (quote in [[ ]]):** (1 - γ) term. The σ > 1 condition is exactly what Erdil et al. (2024) consider when they analyze whether the returns to research are high enough for a singularity5 . They find it possible that ϕ + λ > 1, although the evidence is imperfect and mixed across various contexts. Therefore, if σ > 1, then a software-only intelligence explosion looks at least possible. However, if σ < 1, then a software-only intelligence explosion occurs only if ϕ > 1. [[But if this condition held, we could get an intelligence explosion with constant, human-only research input.]] While not impossible, we find this condition fairly implausible. Therefore, σ crucially affects the plausibility of a software-only intelligence explosion. If σ > 1 then it is plausible, but if σ < 1 it is not. 5 There is a small notation difference as they denote the explosion condition as a fraction (e.g., λ/(1 - ϕ) > 1), while we express it as a sum. 7 2.3 Deriving the Estimation Equation We will estimate σ by looking at how AI firms al
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 24. `2026-12-06-r1/davidson-compute-bottlenecks/14`

- **Source:** davidson-compute-bottlenecks, Abstract, characters 693 to 745
- **Link / stance / kind:** L3 / mixed / opinion
- **Claim:** The author flags this note as rough and says he is less confident in its methods and conclusions.
- **Quote:** "We’re less confident in its methods and conclusions."
- **Source passage (quote in [[ ]]):** Explosion? Tom Davidson Listen24 min Citations Listen24 min Cite Citations PDF Contact 4th April 2025Last update: 18th May 2025 Will Compute Bottlenecks Prevent a Software Intelligence Explosion? Abstract Intro The compute bottleneck objection Intuitive version Economist version Counterarguments to the compute bottleneck objection Taking stock This is a rough research note - we're sharing it for feedback and to spark discussion. [[We're less confident in its methods and conclusions.]] Abstract Automating AI R&D might lead to a software intelligence explosion, where AI improving AI algorithms leads to accelerating progress without any additional hardware. One of the strongest objections to a software intelligence explosion is that AI progress could get bottlenecked by compute: making progress requires compute-heavy experiments, and perhaps beyond a certain point it won't be possible to accelerate any more without increasing
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: link_mismatch. The quote 'We're less confident in its methods and conclusions' is a self-caveat about the note's reliability and does not bear on whether AI R&D speeds up capability progress, so the assigned L3 link and 'mixed' stance do not fit it.

## 25. `2026-12-06-r1/re-bench-2024/12`

- **Source:** re-bench-2024, 2.1 Risks from AI R&D Automation, characters 9303 to 9405
- **Link / stance / kind:** L3 / supports / opinion
- **Claim:** The authors state that AI agents automating AI R&D could greatly increase skilled research labor and likely accelerate further progress, potentially causing a runaway feedback loop.
- **Quote:** "research labor available to AI developers, which would likely accelerate further progress, potentially"
- **Deterministic warning:** truncated_at_line_break
- **Source passage (quote in [[ ]]):** valuation frameworks around specific capability risks, particularly those involving potential misuse such as bioweapons development [17] and cyber attacks [18]. However, there 3 exists a distinct challenge in assessing risks downstream of AI systems' capacity for autonomous operation-particularly in the domain of AI research and development itself. The concern is that AI agents automating AI R&D could drastically increase the amount of skilled [[research labor available to AI developers, which would likely accelerate further progress, potentially]] leading to a runaway feedback loop of accelerating progress [19, 8, 9] The consequences of rapidly advancing the pace of scientific discoveries could be dramatic and enable many positive outcomes, but some risks from such acceleration that have been raised include: • Capability progress outpacing the development of safety measure[10]. • Model weight theft leading to proliferation of highly capable AI systems, amplifying other risks[11]. • AI age
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: attribution_error. The claim says 'The authors state' that automation could increase labor and accelerate progress, but the source frames this as 'The concern is that...' and attaches it to cited work [19, 8, 9].

## 26. `2026-12-06-r1/metr-horizons-2025/05`

- **Source:** metr-horizons-2025, 5 Extrapolation, characters 28183 to 28364
- **Link / stance / kind:** L3 / mixed / opinion
- **Claim:** The authors expect agency training and eventual automation of AI R&D to be more likely to speed up the time horizon trend, while compute scaling could slow it, partly offset by algorithmic improvements.
- **Quote:** "Agency training and eventual automation of AI R&D are more likely to speed up the trend, whereas compute scaling could slow it (but be partially offset by algorithmic improvements);"
- **Source passage (quote in [[ ]]):** ize. It may be that benchmarks like HCAST and SWEBench Verified are insufficient for forecasting real-world AI capabilities, and accurate forecasting will require deliberate construction of more realistic benchmarks without these limitations. Future changes in time horizon trends The time horizon trend may significantly change in the future due to factors including agency training, compute scaling, and automation of AI research and development. [[Agency training and eventual automation of AI R&D are more likely to speed up the trend, whereas compute scaling could slow it (but be partially offset by algorithmic improvements);]] a future artificial general intelligence (AGI) could technically have an infinite time horizon. See Appendix E for details. 9 6 Discussion Summary In this paper, we proposed an intuitive, quantitative metric for AI capabilities: the task completion time horizon, which relates AI performance on tasks to the typical length of time human experts require to complete the tasks. We constructed a dataset of 66 shorter SWAA tasks, combined these wit
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 27. `2026-12-06-r1/metr-horizons-2025/06`

- **Source:** metr-horizons-2025, 1 Introduction, characters 7161 to 7222
- **Link / stance / kind:** L1 / weakens / measured
- **Claim:** Current AI systems perform much lower on less structured, 'messier' tasks than on the cleaner tasks in the suite.
- **Quote:** "performance is much lower on less structured, “messier” tasks"
- **Source passage (quote in [[ ]]):** to find the time horizon at which each AI agent has a 50% chance of success, and plot this against the release date of the model. (Figure 17) and find a similar trend, though horizons are roughly 5x shorter. This progress appears to be driven by several key factors: improved logical reasoning, better tool use, and greater reliability and self-awareness in task execution (Section 3.3). We also note several limitations of current systems-notably, [[performance is much lower on less structured, "messier" tasks]] (Section F.2). Since our tasks do not perfectly represent the average segment of intellectual labor by researchers and software engineers, this raises the question of external validity (Section 4): whether the exponential trend holds on real-world tasks. We include three supplementary external validity experiments, which find little evidence of performance trends being slower on the somewhat more realistic tasks we tested, but do not rule out th
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 28. `2026-12-06-r1/forethought-interviews-2025/07`

- **Source:** forethought-interviews-2025, Compilation of Quantitative Estimates, characters 35532 to 35576
- **Link / stance / kind:** L1 / supports / reported
- **Claim:** Researcher #4 estimated a 10x speed-up of an individual AI project in the scenario.
- **Quote:** "Speed-up of individual project: 10x speed-up"
- **Source passage (quote in [[ ]]):** Pace of overall research over various timelines: 60 years of AI capabilities progress without automation happens in 3 years with automation No experiments ever have bugs: 2x to 5x speed-up Better designed experiments: 2x to 4x speed-up Experiments done at smaller scales whenever possible: 10x speed-up Resources being better prioritized: 10x to 100x speed-up to the entire project, but very wide distribution of possibilities Researcher #4: [[Speed-up of individual project: 10x speed-up]] Pace of overall research over various timelines: 3 years of AI capabilities progress without automation happens in 3/10 of a year with automation 10 years of AI capabilities progress without automation happens in 3 or 4 years with automation Researcher noted that they had "very wide bars" with their estimates No experiments ever have bugs: 2x to 5x speed-up Better designed experiments: 2x to 5x speed-up Experiments done at smaller scales w
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed

## 29. `2026-12-06-r1/metr-horizons-2025/11`

- **Source:** metr-horizons-2025, 3.3 Qualitative analysis, characters 19497 to 19567
- **Link / stance / kind:** L1 / supports / measured
- **Claim:** Transcript review of failed runs suggests models have improved greatly in tool use, adapt much better to mistakes, and do better at logical reasoning and code generation.
- **Quote:** "models seem to have improved greatly in terms of tool use capabilities"
- **Source passage (quote in [[ ]]):** , models' 80% time horizons are 4-6x shorter, suggesting that even models that sometimes succeed on difficult and diverse tasks cannot reliably perform tasks of moderate length. Due to the limited dataset, we cannot confidently measure time horizons at very high success rates (e.g. 95%)- see Section E.3. 3.3 Qualitative analysis By examining transcripts from 31 randomly sampled unsuccessful GPT-4 1106 agent runs and 32 o1 runs, we observe that [[models seem to have improved greatly in terms of tool use capabilities]] , demonstrate a markedly greater ability to adapt to mistakes (as opposed to repeating unsuccessful actions), and perform much better at parts of tasks requiring logical reasoning or code generation. However, we noticed that AI agents still seem to struggle in intuitively "messier" environments- specifically, environments without clear feedback loops, or where the agent needs to proactively seek out relevant information. Table 3.3 shows the categ
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** flagged; not entailed: scope_loss. The claim says 'Transcript review of failed runs ... do better at logical reasoning and code generation', dropping that the review covered only 31 GPT-4 1106 runs and 32 o1 runs and that the better performance is 'at parts of tasks requiring logical reasoning or code generation'.

## 30. `2026-12-06-r1/forethought-interviews-2025/12`

- **Source:** forethought-interviews-2025, Running Many Small Experiments, characters 13003 to 13117
- **Link / stance / kind:** L1 / supports / reported
- **Claim:** Because small-scale experiments are limited by coding time, significantly faster coding could allow many more cheap small experiments.
- **Quote:** "Thus, if coding were significantly expedited, many more small experiments could inexpensively test research ideas."
- **Source passage (quote in [[ ]]):** her researcher claimed that experiments are probably on a power law distribution of value, and the proposed scenario might sample disproportionately from the higher end of the power law. Running Many Small Experiments Researchers noted that small-scale experiments are already standard practice in model training. These smaller experiments are typically constrained by coding time, both for the experiment itself and for implementing new features. [[Thus, if coding were significantly expedited, many more small experiments could inexpensively test research ideas.]] A researcher explained that the value of many small experiments would be limited if the results did not translate to larger scales. The researcher emphasized that some techniques may be ineffective at smaller scales but effective when attempted at larger scales with more compute (e.g. Generative Adversarial Networks). For example, Reinforcement Learning from Human Feedback may not improve GPT-2 or GPT-1, even though it works with GPT-3 or GPT-4
- **Human verdict (ok / error type):** 
- **Note:** 
- **Pipeline verdict (read after labelling):** verified; entailed
