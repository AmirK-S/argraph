"""Blind second annotation of the review sample by models from other families.

Usage: second_annotators.py MODEL [passage|quote] [SAMPLE.md OUT_DIR]
Reads data/extraction/REVIEW.md, strips the pipeline verdict, asks MODEL to label
each item, and writes data/extraction/annotators/STANDARD/MODEL.jsonl (one line per item).
With SAMPLE.md and OUT_DIR, the same prompts run on another sample file in the REVIEW.md
format and the labels go to OUT_DIR/STANDARD/MODEL.jsonl.
Two standards, because they answer different questions:
  passage  does the source, read in context at that place, support the claim?
  quote    does the cited quote alone support every part of the claim? (the checker's own rule)
Needs ADAPTION_API_KEY in the environment. Nothing here touches the graph.
"""
import concurrent.futures as cf
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REVIEW = ROOT / "data" / "extraction" / "REVIEW.md"
OUT = ROOT / "data" / "extraction" / "annotators"
URL = "https://api.prod.adaptionlabs.ai/api/v1/chat/completions"
TYPES = ("overstatement quantifier_drift scope_loss date_drift causal_upgrade stance_flip "
         "speculation_as_result attribution_error extrapolation link_mismatch quote_not_found other").split()

RULES = {
    "passage": "Use the passage around the quote as context for what the source means. A claim may paraphrase and may use the sentence that continues a quote cut at a line break.",
    "quote": "Be strict: the claim passes only if a careful reader of the quote alone would accept every part of the claim exactly as written. The passage is there only so that you can read the quote in place; do not use it to support any part of the claim.",
}

SYSTEM = f"""You check one claim that a language model extracted from a source text.
You get the claim, the exact quote the extractor cited, and the passage around it (the quote is inside [[ ]]).
You also get the link the claim was filed under and its stance:
L1 = AI speeds up research tasks; L2 = faster tasks give more usable research output; L3 = more research output accelerates AI progress.
Question: does the claim say only what the source says at that place, with the same strength, scope, quantifiers, dates and attribution, and is it filed under a link and stance it actually bears on?
{{RULE}}
Answer "ok", or exactly one error type from: {", ".join(TYPES)}.
Reply with JSON only: {{"verdict": "<ok or error type>", "note": "<one sentence>"}}"""


def items(review=REVIEW):
    text = Path(review).read_text()
    parts = re.split(r"\n## (\d+)\. `([^`]+)`\n", text)[1:]
    for i in range(0, len(parts), 3):
        num, item_id, body = int(parts[i]), parts[i + 1], parts[i + 2]
        pipeline = re.search(r"\*\*Pipeline verdict[^:]*:\*\* (\w+)", body).group(1)
        keep = [l for l in body.strip().splitlines()
                if l.startswith(("- **Source", "- **Link", "- **Claim", "- **Quote"))]
        yield num, item_id, "\n".join(keep), pipeline


def call(model, user, standard="passage"):
    body = json.dumps({"model": model, "temperature": 0.0, "max_tokens": 8000,
                       "messages": [{"role": "system", "content": SYSTEM.replace("{RULE}", RULES[standard])},
                                    {"role": "user", "content": user}]}).encode()
    err = ""
    for attempt in range(8):
        try:
            req = urllib.request.Request(URL, data=body, headers={
                "Authorization": "Bearer " + os.environ["ADAPTION_API_KEY"],
                "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read())["choices"][0]["message"]["content"]
        except Exception as e:  # network or rate limit: retry with backoff
            err = str(e)
            time.sleep(min(60, 3 * 2 ** attempt))
    return "ERROR " + err


def parse(txt):
    m = re.search(r"\{.*\}", txt or "", re.S)
    try:
        d = json.loads(m.group(0))
    except Exception:
        return None
    v = str(d.get("verdict", "")).strip().lower()
    return {"verdict": v if v == "ok" or v in TYPES else "other", "note": d.get("note", "")}


def main(model, standard="passage", review=REVIEW, out_dir=OUT):
    out_dir = Path(out_dir)
    (out_dir / standard).mkdir(parents=True, exist_ok=True)
    out = out_dir / standard / f"{model}.jsonl"

    def work(it):
        num, item_id, user, _ = it
        raw, label = None, None
        for _ in range(4):  # an empty or unparsable reply is asked again, same prompt
            raw = call(model, user, standard)
            label = parse(raw)
            if label:
                break
        return {"n": num, "id": item_id, "model": model, "standard": standard, "label": label, "raw": raw}

    done = {}
    if out.exists():  # keep labels already obtained; only ask again for the missing ones
        done = {r["n"]: r for r in map(json.loads, out.read_text().splitlines()) if r["label"]}
    todo = [it for it in items(review) if it[0] not in done]
    with cf.ThreadPoolExecutor(6) as ex:
        rows = sorted(list(done.values()) + list(ex.map(work, todo)), key=lambda r: r["n"])
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    print(model, standard, len(rows), "items,", sum(r["label"] is None for r in rows), "unparsed")


if __name__ == "__main__":
    main(*sys.argv[1:5])
