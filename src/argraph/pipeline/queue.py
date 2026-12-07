"""Curation queue: data/extraction/queue.jsonl, a seeded stratified sample, and REVIEW.md."""

from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path

SEED = 20261206
STRATA = ("verified", "flagged", "failed", "unchecked")


def stratum(item: dict) -> str:
    s = item["status"]
    if s.startswith("failed"):
        return "failed"
    return s if s in STRATA else "unchecked"


def load_queue(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def upsert(path: Path, items: list[dict]) -> int:
    """Add or replace items by id. Items never disappear from the queue; returns the new size."""
    existing = {it["id"]: it for it in load_queue(path)}
    for it in items:
        old = existing.get(it["id"])
        if old is not None:  # keep any human label already given
            for k in ("human_verdict", "note"):
                if old.get(k):
                    it[k] = old[k]
        existing[it["id"]] = it
    rows = sorted(existing.values(), key=lambda x: (x["run_id"], x["source_id"], x["index"]))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return len(rows)


def sample(items: list[dict], n: int = 30, seed: int = SEED) -> list[dict]:
    """Stratified by status: equal shares, a short stratum's leftover goes to the others.
    Same items and seed give the same sample, whatever the input order."""
    groups: dict[str, list[dict]] = {}
    for it in sorted(items, key=lambda x: x["id"]):
        groups.setdefault(stratum(it), []).append(it)
    quota = {s: 0 for s in groups}
    left = min(n, len(items))
    while left > 0:
        open_ = [s for s in STRATA if s in groups and quota[s] < len(groups[s])]
        share = max(1, left // len(open_))
        for s in open_:
            take = min(share, len(groups[s]) - quota[s], left)
            quota[s] += take
            left -= take
            if left == 0:
                break
    rng = random.Random(seed)
    picked: list[dict] = []
    for s in STRATA:
        if s in groups:
            picked += rng.sample(groups[s], quota[s])
    rng.shuffle(picked)  # strata mixed, so the reviewer cannot infer the verdict from the position
    return picked


def _verdict_line(it: dict) -> str:
    if stratum(it) == "failed":
        d = it.get("quote_diagnosis", {})
        return f"quote not found in the source (diagnosis: {d.get('diagnosis', '?')}, longest common run {d.get('longest_run', '?')})"
    c = it.get("check") or {}
    if c.get("verdict") == "entailed":
        return "entailed"
    if c.get("verdict") == "not_entailed":
        return f"not entailed: {', '.join(c.get('errors', []))}. {c.get('explanation', '')}"
    return f"not checked ({c.get('verdict', 'no checker result')})"


def render_review(picked: list[dict], total: list[dict], seed: int, run_ids: list[str]) -> str:
    counts = Counter(stratum(it) for it in total)
    got = Counter(stratum(it) for it in picked)
    lines = [
        "# Review sample",
        "",
        f"Run(s): {', '.join(run_ids)}. Sample of {len(picked)} out of {len(total)} queued items, seed {seed}, "
        "stratified by pipeline status: " + ", ".join(f"{s} {got[s]} of {counts[s]}" for s in STRATA if counts[s]) + ".",
        "",
        "For each item, fill in **human verdict** with `ok` or one error type, and a note if useful.",
        "Error types: overstatement, quantifier_drift, scope_loss, date_drift, causal_upgrade, stance_flip, "
        "speculation_as_result, attribution_error, extrapolation, link_mismatch, quote_not_found, other.",
        "Judge the claim against the source passage. Label first, then read the pipeline verdict below your label: "
        "items are shuffled across statuses so that the order gives nothing away. `ok` on a flagged item means the "
        "checker was wrong to flag it; an error type on a verified item means the pipeline missed it.",
        "",
    ]
    for n, it in enumerate(picked, 1):
        lines += [
            f"## {n}. `{it['id']}`",
            "",
            f"- **Source:** {it['source_id']}, {it.get('locator') or 'no locator'}"
            + (f", characters {it['span'][0]} to {it['span'][1]}" if it.get("span") else ""),
            f"- **Link / stance / kind:** {it.get('link')} / {it.get('stance')} / {it.get('kind')}",
            f"- **Claim:** {it['claim']}",
            f"- **Quote:** \"{it['quote']}\"",
        ]
        if it.get("quote_flags"):
            lines.append(f"- **Deterministic warning:** {', '.join(it['quote_flags'])}")
        if it.get("context"):
            lines.append(f"- **Source passage (quote in [[ ]]):** {it['context']}")
        lines += [
            "- **Human verdict (ok / error type):** ",
            "- **Note:** ",
            f"- **Pipeline verdict (read after labelling):** {stratum(it)}; {_verdict_line(it)}",
            "",
        ]
    return "\n".join(lines)
