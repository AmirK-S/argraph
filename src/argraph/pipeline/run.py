"""One source through the pipeline: extract, verify (quote, then checker), queue, RDF export."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from rdflib import RDF, Graph, Literal, Namespace
from rdflib.namespace import DCTERMS, PROV, RDFS, XSD

from argraph.pipeline import extract, verify
from argraph.pipeline.llm import Backend, LLMError, LLMResult, PendingLLMCall
from argraph.pipeline.sources import load_sources, raw_path, sha256_file
from argraph.rdfgraph import AG

EXB = Namespace("https://amirks.eu/data/extraction#")


def _save(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        path.write_text(data, encoding="utf-8")
    else:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def _result_record(r: LLMResult) -> dict:
    return {"model": r.model, "backend": r.backend, "prompt_sha256": r.prompt_sha256,
            "seconds": round(r.seconds, 1), "cost_usd": r.cost_usd, "text": r.text, "cli_json": r.raw or None}


def item_id(run_id: str, source_id: str, index: int) -> str:
    return f"{run_id}/{source_id}/{index:02d}"


def run_source(repo: Path, source_id: str, run_id: str, extractor: Backend, checker: Backend,
               extract_model: str = "sonnet", check_model: str = "haiku", chunk_index: int = 0,
               max_claims: int = extract.MAX_CLAIMS, out_root: Path | None = None) -> list[dict]:
    out_root = out_root or repo / "data" / "extraction"
    run_dir = out_root / "runs" / run_id / source_id
    sources = load_sources(repo / "data" / "sources.yaml")
    if source_id not in sources:
        raise KeyError(f"unknown source id {source_id!r}")
    src = sources[source_id]
    rpath = raw_path(repo, source_id)
    raw = rpath.read_text(encoding="utf-8")
    chunks = extract.chunk_text(raw)
    chunk = chunks[chunk_index]

    # 1. extraction
    prompt = extract.build_prompt(src, chunk, max_claims)
    _save(run_dir / "extract.prompt.txt", prompt)
    started = datetime.now(timezone.utc)
    res = extractor.complete(prompt, extract_model)  # PendingLLMCall propagates
    ended = datetime.now(timezone.utc)
    _save(run_dir / "extract.response.json", _result_record(res))
    claims, problems = extract.parse_claims(res.text, max_claims)
    extraction = {"prompt_id": extract.PROMPT_ID, "prompt_sha256": res.prompt_sha256, "model": res.model,
                  "backend": res.backend, "run_id": run_id, "started": started.isoformat(timespec="seconds"),
                  "ended": ended.isoformat(timespec="seconds"), "chunk": [chunk.index, chunk.total],
                  "chunk_chars": [chunk.start, chunk.end], "source_chars": len(raw)}

    # 2a. deterministic quote check
    items: list[dict] = []
    for i, c in enumerate(claims):
        span = verify.find_quote(c["quote"], raw) if c["quote"] else None
        it = {"id": item_id(run_id, source_id, i), "run_id": run_id, "source_id": source_id, "index": i,
              **{k: c[k] for k in ("claim", "quote", "locator", "link", "stance", "kind")},
              "format_problems": c["format_problems"], "quote_found": span is not None,
              "span": list(span) if span else None, "extraction": extraction,
              "check": None, "human_verdict": "", "note": ""}
        if span:
            it["context"] = verify.context(raw, span)
            it["quote_in_source"] = raw[span[0]:span[1]]
            it["quote_flags"] = verify.quote_flags(raw, span)
        else:
            it["quote_diagnosis"] = verify.diagnose(c["quote"], raw) if c["quote"] else {"diagnosis": "not_in_source", "longest_run": 0}
            it["status"] = "failed: quote not found"
        items.append(it)

    # 2b. LLM checker on quotes that were found
    to_check = [it for it in items if it["quote_found"]]
    check_meta = None
    if to_check:
        payload = [{**{k: it[k] for k in ("claim", "link", "stance", "kind", "quote", "context")},
                    "id": f"c{it['index']:02d}"} for it in to_check]
        cprompt = verify.build_check_prompt(payload)
        _save(run_dir / "check.prompt.txt", cprompt)
        try:
            cres = checker.complete(cprompt, check_model)
            _save(run_dir / "check.response.json", _result_record(cres))
            verdicts = verify.parse_check(cres.text, [p["id"] for p in payload])
            check_meta = {"prompt_id": verify.CHECK_PROMPT_ID, "prompt_sha256": cres.prompt_sha256,
                          "model": cres.model, "backend": cres.backend}
        except PendingLLMCall:
            raise
        except LLMError as e:
            verdicts = {p["id"]: {"verdict": "error", "errors": [], "unknown_codes": [], "explanation": "",
                                  "problems": [str(e)]} for p in payload}
            check_meta = {"prompt_id": verify.CHECK_PROMPT_ID, "error": str(e)}
        for it in to_check:
            v = verdicts[f"c{it['index']:02d}"]
            it["check"] = {**v, **(check_meta or {})}
            it["status"] = {"entailed": "verified", "not_entailed": "flagged"}.get(v["verdict"], "unchecked")

    _save(run_dir / "items.json", items)
    _save(run_dir / "meta.json", {"source_id": source_id, "run_id": run_id, "raw_file": str(rpath.name),
                                  "raw_sha256": sha256_file(rpath), "extraction": extraction,
                                  "check": check_meta, "parse_problems": problems,
                                  "extract_seconds": round(res.seconds, 1), "extract_cost_usd": res.cost_usd})
    return items


CHECK_TO_RDF = {"verified": AG.Verified, "flagged": AG.Unverified, "unchecked": AG.Unverified}


def to_graph(items: list[dict], repo: Path, ttl_dir: Path) -> Graph:
    """PROV-O export in the data/thesis.ttl format. Every item is exported: flagged and unchecked as
    ag:Unverified, quote-not-found as ag:Failed. The passage stores the raw source span when found."""
    g = Graph()
    g.bind("ag", AG)
    g.bind("ex", EXB)
    g.bind("prov", PROV)
    g.bind("dcterms", DCTERMS)
    sources = load_sources(repo / "data" / "sources.yaml")
    done_docs, done_ext = set(), set()
    for it in items:
        sid = it["source_id"]
        doc = EXB[f"doc-{sid}"]
        if sid not in done_docs:
            src, rpath = sources[sid], raw_path(repo, sid)
            g.add((doc, RDF.type, AG.SourceDocument))
            g.add((doc, DCTERMS.title, Literal(src.title)))
            g.add((doc, DCTERMS.source, Literal(src.url)))
            g.add((doc, AG.version, Literal(src.date or "unknown")))
            g.add((doc, AG.sha256, Literal(sha256_file(rpath))))
            rel = Path(*([".."] * len(ttl_dir.resolve().relative_to(repo.resolve().parent).parts)), "sources-raw", rpath.name)
            g.add((doc, AG.localCopy, Literal(str(rel))))
            done_docs.add(sid)
        ex = it["extraction"]
        act = EXB[f"extraction-{hashlib.sha1((it['run_id'] + sid).encode()).hexdigest()[:10]}"]
        if act not in done_ext:
            g.add((act, RDF.type, AG.Extraction))
            g.add((act, AG.model, Literal(ex["model"])))
            g.add((act, AG.promptId, Literal(f"{ex['prompt_id']} sha256:{ex['prompt_sha256'][:16]}")))
            g.add((act, AG.runId, Literal(it["run_id"])))
            g.add((act, PROV.endedAtTime, Literal(ex["ended"], datatype=XSD.dateTime)))
            done_ext.add(act)
        key = hashlib.sha1(it["id"].encode()).hexdigest()[:12]
        prop, passage = EXB[f"c-{key}"], EXB[f"c-{key}-passage"]
        g.add((prop, RDF.type, AG.Proposition))
        g.add((prop, AG.text, Literal(it["claim"] or "(empty claim)")))
        g.add((prop, AG.fromPassage, passage))
        g.add((prop, PROV.wasGeneratedBy, act))
        g.add((prop, AG.curationStatus, AG.Proposed))
        g.add((prop, AG.kbRole, AG.OrdinaryPremise))
        st = it["status"]
        g.add((prop, AG.extractionCheck, AG.Failed if st.startswith("failed") else CHECK_TO_RDF.get(st, AG.Unverified)))
        note = st if not it.get("check") else f"{st}: {', '.join(it['check'].get('errors', [])) or 'no error'}"
        g.add((prop, RDFS.comment, Literal(f"pipeline item {it['id']}; {note}")))
        g.add((passage, RDF.type, AG.Passage))
        g.add((passage, AG.inDocument, doc))
        g.add((passage, PROV.wasQuotedFrom, doc))
        g.add((passage, AG.quote, Literal(it.get("quote_in_source") or it["quote"] or "(empty quote)")))
        g.add((passage, AG.locator, Literal(it["locator"] or "unknown")))
        g.add((passage, AG.curationStatus, AG.Proposed))
    return g
