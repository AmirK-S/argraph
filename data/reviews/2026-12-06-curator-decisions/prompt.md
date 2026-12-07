You are reviewing two curation decisions in an argument graph about one contested claim:
"By 2030, AI systems will substantially accelerate frontier AI research."
The graph splits the claim into three steps. Each step is supported and attacked by passages quoted from public sources. A curator may keep a node as it is, hedge it (assert a narrower wording and keep the original as contested), or withdraw it (stop asserting it, keep it visible with the reason).
Judge each case on the evidence given below only. Say what a careful analyst would do, and say so if the proposed decision is wrong or goes too far or not far enough.

## Case A. A line of support for step 2
Step 2 (conclusion): "By 2030, task speed-ups translate into substantially higher usable frontier AI research throughput."
Line of support under review: "Cheap end-to-end paper generation, as an example of usable research output."
Its only premise, quoted from the paper that presents an automated research system: "Each idea is implemented and developed into a full paper at a meager cost of less than $15 per paper".
Evidence against the line, also in the graph:
- same paper's authors: "As-is, one should manually check the implementation before trusting the reported results."
- an independent evaluation of the system: "five out of twelve proposed experiments (42%) failed due to coding errors"
- the paper scored the quality of its output with the system's own automated reviewer.
Options: KEEP the line as support (it stays attacked by the objection above), HEDGE it (state what narrower thing the premise does support), or WITHDRAW it.

## Case B. The wording of step 1
Original wording: "By 2030, AI systems substantially speed up tasks needed for frontier AI research."
Evidence for it in the graph:
- "frontier AI time horizon has doubled approximately every seven months since 2019, though the trend may have accelerated since 2024" (a benchmark of task length that AI agents complete)
- "the best AI agents achieve a score 4x higher than human experts when both are given a total time budget of 2 hours per environment" (a research-engineering benchmark with clear instructions and automatic scoring)
- self-reports from developers that AI tools speed up their tasks; a field trial measured task time and found self-reports did not match.
Evidence against, stated by the benchmark authors themselves: benchmark tasks are smaller in scope, with clearer objectives and shorter feedback loops than real research engineering; performance is lower on messier and longer work.
Proposed narrower wording: "By 2030, AI systems can carry out well-specified research-engineering tasks, with clear instructions and fast automatic scoring, that take human experts days or weeks."
Options: KEEP the original as what the curator asserts, HEDGE to the narrower wording (the original stays in the graph as a contested step that step 2 needs), or WITHDRAW step 1.
Also say whether the narrower wording itself overreaches the evidence listed (for example "days or weeks" by 2030 from a doubling trend), and give a better wording if it does.

Reply with JSON only:
{"case_a": {"decision": "KEEP|HEDGE|WITHDRAW", "reason": "<two sentences>"},
 "case_b": {"decision": "KEEP|HEDGE|WITHDRAW", "reason": "<two sentences>", "narrow_wording_overreaches": "yes|no", "better_wording": "<wording or empty>"}}
