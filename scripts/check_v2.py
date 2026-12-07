"""check-v2: the checker rebuilt as three questions asked apart, measured against check-v1.

check-v1 (src/argraph/pipeline/verify.py) asks one question, "does the quote entail the claim",
and mixes three things: a claim that misreads the source, a sound claim whose quoted span is too
short, and a claim filed under a step it does not bear on. check-v2 asks them apart:
  A  in context: does the source passage support the claim exactly as written?
  B  quote alone: is the quoted span enough to carry the claim?
  C  filing: does the claim bear on the step and stance it is filed under?

Two samples. The 30 items of data/extraction/REVIEW.md are the development set: the check-v2
prompt was tuned on them. The test set is a fresh sample of 30 drawn here from the rest of the
queue; the prompt is frozen (check-v2/FROZEN.json) before any label on the test set is read.

Usage (from the repository root, with uv run python):
  check_v2.py sample                         draw the test sample -> check-v2/test/REVIEW.md
  check_v2.py sol-prompt                     write the two prompts for the Codex annotator
  check_v2.py sol-import STANDARD REPLY.json turn its reply into the annotator jsonl format
  check_v2.py freeze                         record the prompt hash and time
  check_v2.py run {v1|v2} MODEL {dev|test} [replay]
                                             run a checker on a sample; MODEL is an Adaption API
                                             model, or with "replay" a label for answers read from
                                             check-v2/SAMPLE/checks/CHECKER/MODEL/replay/
  check_v2.py score                          compare with the annotator majority -> check-v2/results.json
Nothing here touches the graph, the queue or the first sample's files.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXT = ROOT / "data" / "extraction"
V2 = EXT / "check-v2"
TEST_SEED = 20261207
ANNOTATORS = ("glm-5.2", "deepseek-v4-flash", "gpt-6.1-sol")
BATCH = 8  # items per call, grouped by source

sys.path.insert(0, str(ROOT / "src"))
from argraph.pipeline import queue, taxonomy, verify  # noqa: E402
from argraph.pipeline.llm import LLMError, ReplayBackend, PendingLLMCall, parse_json_reply, prompt_hash  # noqa: E402
from argraph.pipeline.sources import LINKS  # noqa: E402


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- the prompt

CHECK_PROMPT_ID = "check-v2"
A_CODES = [c for c in taxonomy.ERROR_TYPES if c not in ("link_mismatch", "stance_flip")]
C_CODES = ["link_mismatch", "stance_flip"]

CHECK_TEMPLATE = """You check claims that another model extracted from a research source. For each claim you answer three separate questions. Answer each one on its own: a "no" to one question must not change your answer to another.

The claims feed an argument map about this thesis: "By 2030, AI systems doing AI research will at least double the rate of frontier AI capability progress, compared with the 2020 to 2024 trend." Its links:
{links}

Each item gives the claim, the link and stance the extractor assigned, the kind it assigned (measured, model, opinion, reported), the exact quote, and the surrounding source text with the quote marked [[like this]].

Question A, in context. Read the whole passage, the quote and the text around it. Does the source say, at that place, what the claim says, with the same strength, numbers, dates, conditions, population and speaker? The claim may paraphrase. It may use words that are in the passage but outside the quote, for example the sentence that continues a quote cut at a line break. Answer "no" only when the claim says more than the passage or something different from it: it widens what the passage says of named systems or a named setting to a general statement, drops a hedge or a condition, changes a number or a threshold, or gives the authors a view they report from others. Do not answer "no" because the quote is short; that is question B. Codes for a "no" (use only these):
{a_codes}

Question B, quote alone. Now read only the words inside [[ ]]. Would a careful reader of those words alone accept every part of the claim? Answer "no" when the claim needs words that are in the passage but outside the quote: a subject, a number, a condition, the end of a cut sentence. A "no" here with a "yes" to A means the claim is sound and the quote has to be extended.

Question C, filing. Suppose the claim is true. Is it evidence about the assigned link itself, in the direction of the assigned stance ("mixed" accepts either direction)? Answer "no" when the claim is faithful but sits beside the link: it reports adoption or usage where the link is about speed, a property of researchers where the link is about faster tasks, a limit of a study's design or coverage with no stated effect on the link, or a remark about the document itself. Codes for a "no" (use only these):
{c_codes}

For every item return
{{"id": ..., "in_context": {{"answer": "yes" or "no", "errors": [codes], "reason": "one sentence naming the exact words that differ"}}, "quote_alone": {{"answer": "yes" or "no", "reason": "one sentence naming the words the quote lacks"}}, "filing": {{"answer": "yes" or "no", "errors": [codes], "reason": "one sentence"}}}}
A "yes" takes an empty error list; a "no" to A or C takes at least one code. Return only a JSON object {{"results": [...]}}, one result per item, in the same order.

ITEMS:
{items}"""


def build_v2_prompt(items: list[dict]) -> str:
    links = "\n".join(f"{k}: {v}" for k, v in LINKS.items())
    block = lambda codes: "\n".join(f"- {c}: {taxonomy.ERROR_TYPES[c]}" for c in codes)  # noqa: E731
    payload = json.dumps([{k: it[k] for k in ("id", "claim", "link", "stance", "kind", "quote", "context")}
                          for it in items], ensure_ascii=False, indent=1)
    return CHECK_TEMPLATE.format(links=links, a_codes=block(A_CODES), c_codes=block(C_CODES), items=payload)


def template_sha() -> str:
    return hashlib.sha256(CHECK_TEMPLATE.encode()).hexdigest()


def _yes_no(d) -> str:
    a = str((d or {}).get("answer", "")).strip().lower()
    return a if a in ("yes", "no") else "invalid"


def parse_v2(text: str, ids: list[str]) -> dict[str, dict]:
    data = parse_json_reply(text)
    rows = data.get("results", []) if isinstance(data, dict) else data
    out = {}
    for r in rows if isinstance(rows, list) else []:
        if not isinstance(r, dict) or str(r.get("id")) not in ids:
            continue
        a, b, c = r.get("in_context") or {}, r.get("quote_alone") or {}, r.get("filing") or {}
        a_codes, a_unknown = taxonomy.parse_codes(a.get("errors"))
        c_codes, c_unknown = taxonomy.parse_codes(c.get("errors"))
        out[str(r["id"])] = {
            "in_context": _yes_no(a), "in_context_errors": a_codes, "in_context_reason": str(a.get("reason", "")),
            "quote_alone": _yes_no(b), "quote_alone_reason": str(b.get("reason", "")),
            "filing": _yes_no(c), "filing_errors": c_codes, "filing_reason": str(c.get("reason", "")),
            "unknown_codes": a_unknown + c_unknown}
    for i in ids:
        out.setdefault(i, {"in_context": "missing", "quote_alone": "missing", "filing": "missing"})
    return out


# ---------------------------------------------------------------- samples

def sample_ids(which: str) -> list[tuple[int, str]]:
    """(number, queue id) of each item of a sample, in the order of its REVIEW.md."""
    path = EXT / "REVIEW.md" if which == "dev" else V2 / "test" / "REVIEW.md"
    return [(int(n), i) for n, i in re.findall(r"\n## (\d+)\. `([^`]+)`\n", path.read_text())]


def cmd_sample():
    items = queue.load_queue(EXT / "queue.jsonl")
    first = {i for _, i in sample_ids("dev")}
    rest = [it for it in items if it["id"] not in first]
    picked = queue.sample(rest, 30, TEST_SEED)
    text = queue.render_review(picked, rest, TEST_SEED, sorted({it["run_id"] for it in rest}))
    note = (f"Test sample for check-v2. Drawn from the {len(rest)} queued items left after removing the "
            f"{len(first)} items of the first sample (data/extraction/REVIEW.md), with the same sampler "
            "(argraph.pipeline.queue.sample) and a new seed.\n")
    text = text.replace("# Review sample\n", "# Review sample 2 (test set)\n\n" + note, 1)
    (V2 / "test").mkdir(parents=True, exist_ok=True)
    (V2 / "test" / "REVIEW.md").write_text(text + "\n")
    (V2 / "test" / "sample.json").write_text(json.dumps(
        {"seed": TEST_SEED, "excluded": sorted(first), "population": len(rest),
         "ids": [it["id"] for it in picked]}, indent=1) + "\n")
    print("test sample:", len(picked), "items from", len(rest))


# ---------------------------------------------------------------- the Codex annotator

SOL_HEAD = """You check 30 claims, one at a time and independently, that a language model extracted from a source text.
You get the claim, the exact quote the extractor cited, and the passage around it (the quote is inside [[ ]]).
You also get the link the claim was filed under and its stance:
L1 = AI speeds up research tasks; L2 = faster tasks give more usable research output; L3 = more research output accelerates AI progress.
Question: does the claim say only what the source says at that place, with the same strength, scope, quantifiers, dates and attribution, and is it filed under a link and stance it actually bears on?
{rule}
Answer "ok", or exactly one error type from: {types}.
Reply with a JSON array only, one object per item in order: [{{"n": 1, "verdict": "<ok or error type>", "note": "<one sentence>"}}, ...]. Do not open any file; everything you need is below.
"""


def cmd_sol_prompt():
    """Same instruction as scripts/second_annotators.py, all items in one message (one Codex call per standard)."""
    sa = _load("second_annotators")
    (V2 / "test" / "sol").mkdir(parents=True, exist_ok=True)
    for standard, rule in sa.RULES.items():
        body = SOL_HEAD.format(rule=rule, types=", ".join(sa.TYPES))
        for n, _, prompt, _ in sa.items(V2 / "test" / "REVIEW.md"):
            body += f"\n## Item {n}\n{prompt}\n"
        (V2 / "test" / "sol" / f"prompt-{standard}.md").write_text(body)
    print("prompts written to", V2 / "test" / "sol")


def cmd_sol_import(standard: str, reply: str):
    sa = _load("second_annotators")
    rows = json.loads(re.search(r"\[.*\]", Path(reply).read_text(), re.S).group(0))
    by_n = {int(r["n"]): r for r in rows}
    out = V2 / "test" / "annotators" / standard / "gpt-6.1-sol.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for n, item_id, _, _ in sa.items(V2 / "test" / "REVIEW.md"):
        r = by_n[n]
        v = str(r["verdict"]).strip().lower()
        lines.append({"n": n, "id": item_id, "model": "gpt-6.1-sol",
                      "label": {"verdict": v if v == "ok" or v in sa.TYPES else "other", "note": r.get("note", "")},
                      "raw": json.dumps(r, ensure_ascii=False), "standard": standard})
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in lines))
    print(standard, len(lines), "labels imported")


# ---------------------------------------------------------------- running a checker

def cmd_freeze():
    path = V2 / "FROZEN.json"
    if path.exists():
        sys.exit("already frozen: " + path.read_text())
    path.write_text(json.dumps({"prompt_id": CHECK_PROMPT_ID, "template_sha256": template_sha(),
                                "frozen_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                "note": ("The template is the one first written, before the test-set annotators ran, and it was "
                                         "run once on the development set with no revision. Before this record was written, "
                                         "an early 'score' call printed aggregate counts for the test set from two annotators "
                                         "(errors by majority, check-v1 caught and kappa). No item-level label on the test set "
                                         "had been read, and the template was not changed afterwards.")}, indent=1) + "\n")
    print(path.read_text())


def _batches(which: str) -> list[list[dict]]:
    by_id = {it["id"]: it for it in queue.load_queue(EXT / "queue.jsonl")}
    groups: dict[str, list[dict]] = {}
    for n, item_id in sample_ids(which):
        it = by_id[item_id]
        groups.setdefault(it["source_id"], []).append({**{k: it[k] for k in ("claim", "link", "stance", "kind", "quote", "context")},
                                                       "id": f"s{n:02d}", "n": n, "queue_id": item_id})
    out = []
    for rows in groups.values():
        out += [rows[i:i + BATCH] for i in range(0, len(rows), BATCH)]
    return out


def cmd_run(checker: str, model: str, which: str, backend: str = "adaption"):
    if checker == "v2" and which == "test":
        frozen = json.loads((V2 / "FROZEN.json").read_text())
        assert frozen["template_sha256"] == template_sha(), "the prompt changed after it was frozen"
    folder = V2 / which / "checks" / checker / model
    folder.mkdir(parents=True, exist_ok=True)
    sa = _load("second_annotators")
    replay = ReplayBackend(folder / "replay", label="replayed") if backend == "replay" else None
    def work(job):
        k, batch = job
        prompt = verify.build_check_prompt(batch) if checker == "v1" else build_v2_prompt(batch)
        (folder / f"batch{k:02d}.prompt.txt").write_text(prompt)
        ids = [b["id"] for b in batch]
        cache = folder / f"batch{k:02d}.response.txt"
        for _ in range(4):  # an empty or unparsable reply is asked again, same prompt
            if cache.exists():
                text = cache.read_text()
            elif replay:
                try:
                    text = replay.complete(prompt, model).text
                except PendingLLMCall:
                    return "pending"
            else:
                text = _adaption(sa, model, prompt)
            try:
                parsed = verify.parse_check(text, ids) if checker == "v1" else parse_v2(text, ids)
            except LLMError:
                parsed = None
            states = [] if parsed is None else [x for v in parsed.values()
                                                for x in (v.get("verdict"), v.get("in_context"), v.get("quote_alone"), v.get("filing"))]
            if parsed is not None and not {"missing", "invalid", "error"} & set(states):
                cache.write_text(text)
                return [{"n": b["n"], "id": b["queue_id"], "checker": checker, "model": model, "backend": backend,
                         "prompt_sha256": prompt_hash(prompt), "batch": k, "result": parsed[b["id"]]} for b in batch]
            if replay or cache.exists():
                break
        return "failed"

    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(5) as ex:
        done = list(ex.map(work, enumerate(_batches(which))))
    rows = [r for d in done if isinstance(d, list) for r in d]
    pending = sum(d == "pending" for d in done)
    if "failed" in done:
        print(done.count("failed"), "batches failed")
    rows.sort(key=lambda r: r["n"])
    (folder / "results.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    print(checker, model, which, len(rows), "items checked,", pending, "batches pending")


def _adaption(sa, model: str, prompt: str) -> str:
    """One user message through the Adaption API, same endpoint and retries as the annotators."""
    import os
    import time
    import urllib.request
    body = json.dumps({"model": model, "temperature": 0.0, "max_tokens": 16000,
                       "messages": [{"role": "system", "content": "You are a precise research assistant. Follow the user's instructions exactly and answer with JSON only."},
                                    {"role": "user", "content": prompt}]}).encode()
    err = ""
    for attempt in range(8):
        try:
            req = urllib.request.Request(sa.URL, data=body, headers={
                "Authorization": "Bearer " + os.environ["ADAPTION_API_KEY"], "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.loads(r.read())["choices"][0]["message"]["content"] or ""
        except Exception as e:  # network or rate limit: retry with backoff
            err = str(e)
            time.sleep(min(60, 3 * 2 ** attempt))
    return "ERROR " + err


# ---------------------------------------------------------------- scoring

def _flags(checker: str, result: dict) -> dict[str, bool]:
    """What a checker says about one item, as booleans (True = it reports a problem)."""
    if checker == "v1":
        return {"error": result["verdict"] != "entailed"}
    a, b, c = (result[k] == "no" for k in ("in_context", "quote_alone", "filing"))
    return {"error": a or c, "content": a, "filing": c, "quote_short": b}


def _against(flag: list[bool], truth: list[bool], ag) -> dict:
    """A checker's flags against the annotator majority, with the statistics of annotator_agreement.py."""
    n = len(flag)
    caught = sum(f and t for f, t in zip(flag, truth))
    errors, flagged = sum(truth), sum(flag)
    out = {"items": n, "errors_by_majority": errors, "caught": caught, "missed": errors - caught,
           "flags": flagged, "false_flags": flagged - caught,
           "agreement": round(sum(f == t for f, t in zip(flag, truth)) / n, 2), "kappa": ag.kappa(truth, flag)}
    if errors:
        out["recall"], out["recall_ci95"] = round(caught / errors, 2), ag.wilson(caught, errors)
    if flagged:
        out["flag_precision"], out["flag_precision_ci95"] = round(caught / flagged, 2), ag.wilson(caught, flagged)
    return out


def cmd_score():
    ag = _load("annotator_agreement")
    out = {"prompt": {"id": CHECK_PROMPT_ID, "template_sha256": template_sha(),
                      "frozen": json.loads((V2 / "FROZEN.json").read_text()) if (V2 / "FROZEN.json").exists() else None},
           "note": ("dev = the 30 items of data/extraction/REVIEW.md, on which the check-v2 prompt was tuned; "
                    "test = 30 fresh items, prompt frozen before their labels were read. 'error' for check-v2 is a "
                    "'no' to question A (in context) or C (filing); question B is scored against the quote standard."),
           "samples": {}}
    pooled = {"flag": [], "truth": []}  # the stored checker over both samples, passage standard
    for which in ("dev", "test"):
        ag.EXT = EXT if which == "dev" else V2 / "test"  # annotator_agreement reads REVIEW.md and annotators/ under EXT
        if not (ag.EXT / "annotators").exists():
            continue
        pipe, pop = ag.pipeline()
        std = {s: r for s in ("passage", "quote") if (r := ag.one(s, pipe, pop))}
        ns = sorted(pipe)
        truth = {s: [std[s]["by_item"][n]["majority_error"] for n in ns] for s in std}
        filing_votes = {n: sum(std["passage"]["by_item"][n][m] in C_CODES for m in std["passage"]["annotators"]) for n in ns}
        res = {"annotators": {s: {"models": std[s]["annotators"], "fleiss_kappa": std[s]["fleiss_kappa"],
                                  "unanimous_items": std[s]["unanimous_items"], "errors_by_majority": sum(truth[s])}
                              for s in std},
               "majority_error_items": {s: [n for n, t in zip(ns, truth[s]) if t] for s in std},
               "checkers": {}}
        v1_stored = [pipe[n] == "flagged" for n in ns]
        res["checkers"]["check-v1 / haiku (stored in the queue, batches of 12 to 15)"] = {
            s: _against(v1_stored, truth[s], ag) for s in std}
        pooled["flag"] += v1_stored
        pooled["truth"] += truth["passage"]
        for folder in sorted((V2 / which / "checks").glob("*/*")) if (V2 / which / "checks").exists() else []:
            f = folder / "results.jsonl"
            rows = {r["n"]: r for r in map(json.loads, f.read_text().splitlines())} if f.exists() else {}
            if len(rows) != len(ns):
                continue
            checker, model = folder.parent.name, folder.name
            fl = {n: _flags(checker, rows[n]["result"]) for n in ns}
            entry = {"passage": _against([fl[n]["error"] for n in ns], truth["passage"], ag)}
            if checker == "v1":
                entry["quote"] = _against([fl[n]["error"] for n in ns], truth["quote"], ag)
            else:
                entry["question_B_vs_quote_standard"] = _against([fl[n]["quote_short"] for n in ns], truth["quote"], ag)
                entry["any_no_vs_quote_standard"] = _against([fl[n]["error"] or fl[n]["quote_short"] for n in ns], truth["quote"], ag)
                entry["counts"] = {k: sum(fl[n][k] for n in ns) for k in ("content", "filing", "quote_short")}
                entry["sound_claim_quote_too_short"] = sum(fl[n]["quote_short"] and not fl[n]["error"] for n in ns)
                filing_maj = [filing_votes[n] * 2 > len(std["passage"]["annotators"]) for n in ns]
                entry["question_C_vs_majority_filing_label"] = _against([fl[n]["filing"] for n in ns], filing_maj, ag)
            entry["by_item"] = {n: {**fl[n], "majority_error_passage": truth["passage"][i],
                                    "majority_error_quote": truth["quote"][i] if "quote" in truth else None}
                                for i, n in enumerate(ns)}
            res["checkers"][f"check-{checker} / {model}"] = entry
        out["samples"][which] = res
    if len(out["samples"]) == 2:
        out["both_samples"] = {"check-v1 / haiku (stored in the queue, batches of 12 to 15)":
                               {"passage": _against(pooled["flag"], pooled["truth"], ag)}}
    (V2 / "results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    for which, res in out["samples"].items():
        print(which, {s: a["errors_by_majority"] for s, a in res["annotators"].items()},
              "fleiss", {s: a["fleiss_kappa"] for s, a in res["annotators"].items()})
        for name, e in res["checkers"].items():
            p = e["passage"]
            print(f"  {name}: passage caught {p['caught']}/{p['errors_by_majority']}, flags {p['flags']}, "
                  f"false flags {p['false_flags']}, kappa {p['kappa']}")
            for k in ("quote", "question_B_vs_quote_standard"):
                if k in e:
                    print(f"      {k}: caught {e[k]['caught']}/{e[k]['errors_by_majority']}, flags {e[k]['flags']}, kappa {e[k]['kappa']}")


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    {"sample": cmd_sample, "sol-prompt": cmd_sol_prompt, "sol-import": cmd_sol_import, "freeze": cmd_freeze,
     "run": cmd_run, "score": cmd_score}[cmd](*args)
