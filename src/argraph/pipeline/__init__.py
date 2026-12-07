"""LLM extraction pipeline: propose claims from a source, verify them, queue them for a human.

Stages (see docs/pipeline.md):
  extract  -> an LLM proposes claims with an exact quote, locator, link and stance
  verify   -> (a) the quote must be in the raw text, whitespace-normalised
              (b) a second prompt and model checks the quote entails the claim
  queue    -> every item lands in data/extraction/queue.jsonl with its status;
              nothing is dropped, a seeded stratified sample goes to REVIEW.md
"""
