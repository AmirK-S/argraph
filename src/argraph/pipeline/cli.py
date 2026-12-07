"""`argraph extract <source_id>...` and `argraph review-sample`."""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from argraph.pipeline import queue
from argraph.pipeline.llm import ClaudeCLI, LLMError, PendingLLMCall, ReplayBackend
from argraph.pipeline.run import run_source, to_graph



def find_repo(start: Path | None = None) -> Path:
    """The repository is the nearest folder, from the working directory up, with data/sources.yaml."""
    here = (start or Path.cwd()).resolve()
    for d in (here, *here.parents):
        if (d / "data" / "sources.yaml").exists():
            return d
    raise FileNotFoundError("data/sources.yaml not found from the working directory up; run inside the repo")


def _backend(kind: str, out: Path, run_id: str, label: str):
    if kind == "cli":
        return ClaudeCLI()
    return ReplayBackend(out / "runs" / run_id / "replay", label)


def stats(items: list[dict]) -> dict:
    found = [it for it in items if it["quote_found"]]
    return {
        "proposed": len(items),
        "quote_found": len(found),
        "status": Counter(queue.stratum(it) for it in items),
        "errors": Counter(e for it in found for e in (it.get("check") or {}).get("errors", [])),
        "diagnoses": Counter(it["quote_diagnosis"]["diagnosis"] for it in items if not it["quote_found"]),
        "by_source": Counter(it["source_id"] for it in items),
        "flags": Counter((f, queue.stratum(it)) for it in found for f in it.get("quote_flags", [])),
    }


def print_stats(items: list[dict]) -> None:
    s = stats(items)
    print(f"  claims proposed: {s['proposed']}; quote found verbatim: {s['quote_found']} of {s['proposed']}")
    print("  status: " + ", ".join(f"{k} {v}" for k, v in sorted(s["status"].items())))
    if s["errors"]:
        print(f"  checker error codes over {s['status']['flagged']} flagged items: "
              + ", ".join(f"{k} {v}" for k, v in s["errors"].most_common()))
    for (flag, st), v in sorted(s["flags"].items()):
        print(f"  deterministic warning {flag}: {v} among {st} items")
    if s["diagnoses"]:
        print("  quotes not found, diagnosis: " + ", ".join(f"{k} {v}" for k, v in s["diagnoses"].most_common()))


def cmd_extract(a: argparse.Namespace) -> int:
    repo = find_repo()
    out = repo / "data" / "extraction"
    run_id = a.run_id or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    ext = _backend(a.backend, out, run_id, a.replay_label)
    chk = _backend(a.checker_backend or a.backend, out, run_id, a.replay_label)
    pending = 0
    for sid in a.source_ids:
        try:
            items = run_source(repo, sid, run_id, ext, chk, a.model, a.checker_model, a.chunk, a.max_claims)
        except PendingLLMCall as e:
            print(f"{sid}: waiting for a recorded response ({e.prompt_file})")
            pending += 1
            continue
        except (LLMError, KeyError, FileNotFoundError) as e:
            print(f"{sid}: {e}", file=sys.stderr)
            return 1
        size = queue.upsert(out / "queue.jsonl", items)
        print(f"{sid}: {len(items)} claims queued (queue now {size})")
        print_stats(items)
    run_items = [it for it in queue.load_queue(out / "queue.jsonl") if it["run_id"] == run_id]
    if run_items:
        ttl_dir = out / "runs" / run_id
        to_graph(run_items, repo, ttl_dir).serialize(ttl_dir / "extracted.ttl", format="turtle")
    return 2 if pending else 0


def cmd_review_sample(a: argparse.Namespace) -> int:
    out_dir = find_repo() / "data" / "extraction"
    items = queue.load_queue(out_dir / "queue.jsonl")
    if a.run_id:
        items = [it for it in items if it["run_id"] in a.run_id]
    if not items:
        print("queue is empty", file=sys.stderr)
        return 1
    picked = queue.sample(items, a.n, a.seed)
    runs = sorted({it["run_id"] for it in items})
    out = Path(a.out) if a.out else out_dir / "REVIEW.md"
    out.write_text(queue.render_review(picked, items, a.seed, runs), encoding="utf-8")
    print(f"Wrote {len(picked)} items to {out}")
    print_stats(items)
    return 0


def add_commands(sub) -> None:
    e = sub.add_parser("extract", help="LLM extraction of claims from sources, verified and queued for review")
    e.add_argument("source_ids", nargs="+")
    e.add_argument("--run-id")
    e.add_argument("--backend", choices=["cli", "replay"], default="cli",
                   help="cli: local `claude -p`; replay: answers recorded in runs/<run_id>/replay/")
    e.add_argument("--checker-backend", choices=["cli", "replay"])
    e.add_argument("--replay-label", default="", help="how the replayed answers were produced, kept in provenance")
    e.add_argument("--model", default="sonnet", help="extractor model alias")
    e.add_argument("--checker-model", default="haiku", help="checker model alias (use a different one)")
    e.add_argument("--chunk", type=int, default=0, help="which chunk of the text (one extraction call per source)")
    e.add_argument("--max-claims", type=int, default=15)
    e.set_defaults(func=cmd_extract)
    r = sub.add_parser("review-sample", help="seeded stratified sample of the queue into REVIEW.md")
    r.add_argument("--n", type=int, default=30)
    r.add_argument("--seed", type=int, default=queue.SEED)
    r.add_argument("--run-id", action="append", help="limit to these runs (repeatable)")
    r.add_argument("--out")
    r.set_defaults(func=cmd_review_sample)
