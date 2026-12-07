"""Verifier. Layer (a) is deterministic: the quote must be in the raw text. Layer (b) is an
adversarial LLM check, with a different prompt and model, that the quote entails the claim."""

from __future__ import annotations

import json
import re
from difflib import SequenceMatcher

from argraph.pipeline import taxonomy
from argraph.pipeline.llm import parse_json_reply
from argraph.pipeline.sources import LINKS

CHECK_PROMPT_ID = "check-v1"
CONTEXT_CHARS = 450

_TRANS = {
    "‘": "'", "’": "'", "‚": "'", "‛": "'", "′": "'",
    "“": '"', "”": '"', "„": '"', "″": '"',
    "‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "―": "-", "−": "-",
    " ": " ", " ": " ", " ": " ", " ": " ",
    "ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl",
    "…": "...",
}
_DROP = {"­", "​", "﻿"}


def normalise_with_map(text: str) -> tuple[str, list[int]]:
    """Unify typography (quotes, dashes, spaces, ligatures) and collapse whitespace.

    Returns the normalised string and, for each of its characters, the index of
    the raw character it came from, so a match can be mapped back to raw offsets.
    """
    out: list[str] = []
    idx: list[int] = []
    prev_space = True  # also strips leading whitespace
    for i, ch in enumerate(text):
        if ch in _DROP:
            continue
        rep = _TRANS.get(ch, ch)
        if rep.isspace():
            if not prev_space:
                out.append(" ")
                idx.append(i)
            prev_space = True
            continue
        for r in rep:
            out.append(r)
            idx.append(i)
        prev_space = False
    if out and out[-1] == " ":
        out.pop()
        idx.pop()
    return "".join(out), idx


def normalise(text: str) -> str:
    return normalise_with_map(text)[0]


def find_quote(quote: str, raw: str) -> tuple[int, int] | None:
    """Raw character span of the first whitespace-normalised verbatim occurrence, else None."""
    q = normalise(quote)
    if not q:
        return None
    norm, idx = normalise_with_map(raw)
    pos = norm.find(q)
    if pos < 0:
        return None
    return idx[pos], idx[pos + len(q) - 1] + 1


def _dehyphen(s: str) -> str:
    return re.sub(r"(\w)- (\w)", r"\1\2", s)


def _loose(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s.lower())).strip()


def _fragments(q: str) -> list[str]:
    parts = re.split(r"\.\.\.|\[[^\]]*\]", q)
    if len(parts) == 1:
        parts = re.split(r"(?<=[.;:!?])\s+", q)
    return [p.strip(" .,;:") for p in parts if len(p.strip(" .,;:")) >= 12]


def diagnose(quote: str, raw: str) -> dict:
    """Why a quote was not found. Returns {'diagnosis': one of taxonomy.DIAGNOSES, 'longest_run': float}."""
    q, norm = normalise(quote), normalise(raw)
    if _dehyphen(q) in _dehyphen(norm):
        return {"diagnosis": "dehyphenation", "longest_run": 1.0}
    lq, ln = _loose(q), _loose(norm)
    if lq and lq in ln:
        return {"diagnosis": "case_or_punctuation", "longest_run": 1.0}
    frags = [_loose(f) for f in _fragments(q)]
    if len(frags) > 1 and all(f in ln for f in frags):
        return {"diagnosis": "stitched", "longest_run": round(max(len(f) for f in frags) / max(len(lq), 1), 2)}
    m = SequenceMatcher(None, lq, ln, autojunk=False).find_longest_match(0, len(lq), 0, len(ln))
    run = m.size / max(len(lq), 1)
    return {"diagnosis": "paraphrased" if run >= 0.5 else "not_in_source", "longest_run": round(run, 2)}


def quote_flags(raw: str, span: tuple[int, int]) -> list[str]:
    """Deterministic warnings on a quote that was found. They do not change the status.

    truncated_at_line_break: the quote stops at a line end in the middle of a sentence,
    a typical artefact of copying from PDF text, where the line wrap cuts the sentence.
    """
    a, b = span
    flags = []
    tail = raw[b:b + 3]
    last = raw[a:b].rstrip()[-1:] if raw[a:b].strip() else ""
    if tail[:1] == "\n" and last and last not in ".!?:;)]\"'”’":
        flags.append("truncated_at_line_break")
    return flags


def context(raw: str, span: tuple[int, int], chars: int = CONTEXT_CHARS) -> str:
    a, b = span
    before = raw[max(0, a - chars):a]
    after = raw[b:b + chars]
    return normalise(before) + " [[" + normalise(raw[a:b]) + "]] " + normalise(after)


CHECK_TEMPLATE = """You are an adversarial checker. Another model extracted claims from a research source. Your job is to find every place where a claim says more than, or something different from, its quote. Be strict: a claim passes only if a careful reader of the quote would accept every part of the claim exactly as written, including its strength, numbers, dates, conditions and who is speaking.

The claims feed an argument map about this thesis: "By 2030, AI systems doing AI research will at least double the rate of frontier AI capability progress, compared with the 2020 to 2024 trend." Its links:
{links}

Each item gives the claim, the link and stance the extractor assigned, the kind it assigned (measured, model, opinion, reported), the exact quote, and the surrounding source text with the quote marked [[like this]]. Judge the claim against the quote. Use the surrounding text only to resolve references (what "it" or "this" means, who is speaking) and to notice conditions that the claim drops.

Error codes (use only these):
{codes}

For every item return {{"id": ..., "verdict": "entailed" or "not_entailed", "errors": [codes], "explanation": "one sentence naming the exact words that differ"}}. "entailed" requires an empty error list; "not_entailed" requires at least one code. Return only a JSON object {{"results": [...]}}, one result per item, in the same order.

ITEMS:
{items}"""


def build_check_prompt(items: list[dict]) -> str:
    """items: dicts with id, claim, link, stance, kind, quote, context."""
    links = "\n".join(f"{k}: {v}" for k, v in LINKS.items())
    payload = json.dumps([{k: it[k] for k in ("id", "claim", "link", "stance", "kind", "quote", "context")}
                          for it in items], ensure_ascii=False, indent=1)
    return CHECK_TEMPLATE.format(links=links, codes=taxonomy.prompt_block(), items=payload)


def parse_check(text: str, ids: list[str]) -> dict[str, dict]:
    """Map item id -> {verdict, errors, unknown_codes, explanation, problems}.

    Ids the checker skipped get verdict 'missing'. An 'entailed' verdict that
    still lists codes is treated as not_entailed (the codes win), and the
    inconsistency is recorded.
    """
    data = parse_json_reply(text)
    rows = data.get("results", []) if isinstance(data, dict) else data
    out: dict[str, dict] = {}
    for r in rows if isinstance(rows, list) else []:
        if not isinstance(r, dict) or str(r.get("id")) not in ids:
            continue
        codes, unknown = taxonomy.parse_codes(r.get("errors"))
        verdict = str(r.get("verdict", "")).strip().lower().replace(" ", "_")
        problems = []
        if verdict == "entailed" and codes:
            problems.append("verdict 'entailed' with error codes; codes kept")
            verdict = "not_entailed"
        if verdict == "not_entailed" and not codes:
            problems.append("verdict 'not_entailed' without a code")
            codes = [taxonomy.OTHER]
        if verdict not in ("entailed", "not_entailed"):
            problems.append(f"unknown verdict {r.get('verdict')!r}")
            verdict = "invalid"
        out[str(r["id"])] = {"verdict": verdict, "errors": codes, "unknown_codes": unknown,
                             "explanation": str(r.get("explanation", "")), "problems": problems}
    for i in ids:
        out.setdefault(i, {"verdict": "missing", "errors": [], "unknown_codes": [], "explanation": "",
                           "problems": ["checker returned no result for this id"]})
    return out
