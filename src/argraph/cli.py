"""Command line: validate, solve, query, verify-sources, export-aif."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from rdflib import Dataset

from argraph import aspic
from argraph.aif import to_aif
from argraph.queries import QUERIES, run_query
from argraph.rdfgraph import (AG, instances, load, load_with_updates, solve_graph, text_of, validate, verify_sources,
                              write_run)


def _short(term) -> str:
    s = str(term)
    return s.split("#")[-1] if "#" in s else s


def _check(g) -> bool:
    ok, text = validate(g)
    if not ok:
        print("SHACL validation failed; nothing was solved.\n", file=sys.stderr)
        print(text, file=sys.stderr)
    return ok


def cmd_solve(a: argparse.Namespace) -> int:
    g = load_with_updates(a.file, a.update)
    if not _check(g):
        return 1
    res, info = solve_graph(g, a.ordering, not a.no_transposition)
    names = {arg: f"A{i + 1}" for i, arg in enumerate(sorted(res.arguments, key=lambda x: (len(x.sub_args), x.key)))}
    print(f"Arguments ({a.ordering}, grounded semantics):")
    for arg in sorted(res.arguments, key=lambda x: int(names[x][1:])):
        how = "premise" if arg.is_premise else ", ".join(names[s] for s in arg.subs) + (" ->" if arg.rule.strict else " =>")
        print(f"  {names[arg]:>4} {res.labels[arg]:<5} {how:<14} {text_of(g, arg.conclusion)}")
    print("\nPropositions:")
    for p in sorted(str(x) for x in instances(g, AG.Proposition)):
        detail = res.detailed_status(info["merged"].get(p, p))
        status = ("declined (not solved)" if p in info["declined"] else
                  f"unsupported ({detail.replace('-', ' ')})" if detail in aspic.UNSUPPORTED else detail)
        print(f"  {status:<32} {text_of(g, p)}")
    kinds = Counter(x.kind for x in res.attacks)
    failed = sum(not x.defeat for x in res.attacks)
    print("\nReport:")
    print(f"  {len(res.arguments)} arguments, {len(res.attacks)} attacks "
          f"({', '.join(f'{v} {k}' for k, v in sorted(kinds.items()))}), "
          f"{len(res.defeats)} defeat pairs, {failed} attacks failed on preference")
    print(f"  labels: {dict(Counter(res.labels.values()))}")
    if a.preferred:
        from argraph.dung import acceptance_in_preferred, preferred_extensions
        exts = preferred_extensions(res.arguments, res.defeats)
        print(f"  preferred semantics: {len(exts)} preferred extensions")
        for p in sorted(str(x) for x in g.subjects(AG.keyOrder, None)):
            lit = info["merged"].get(p, p)
            acc = acceptance_in_preferred(exts, [x for x in res.arguments if x.conclusion == lit],
                                          [x for x in res.arguments if x.conclusion in res.theory.contradictories(lit)])
            print(f"    accepted in {acc['accepted_in']} of {acc['of']}, rejected in {acc['rejected_in']}: {text_of(g, p)}")
    print(f"  transposition: {len(res.added_rules)} strict rules added" if res.transposition else "  transposition: off")
    print(f"  declined items left out: {len(info['declined'])}; awaiting review: {len(info['proposed'])}; "
          f"merges applied: {len(info['merged'])}")
    for w in res.warnings:
        print(f"  WARNING: {w}")
    if a.out:
        ds = Dataset()
        run = write_run(ds, g, res, info)
        ds.serialize(a.out, format="trig")
        print(f"\nWrote source graph and run graph <{run}> to {a.out}")
    return 0


def cmd_query(a: argparse.Namespace) -> int:
    if a.name == "list" or a.name not in QUERIES:
        for n, (q, _) in QUERIES.items():
            print(f"{n:<26} {q}")
        return 0 if a.name == "list" else 2
    ds = Dataset(default_union=True)
    for f in a.files:
        if f.endswith(".trig"):
            ds.parse(f, format="trig")
        else:
            g = load(f)
            if not _check(g):
                return 1
            res, info = solve_graph(g)
            write_run(ds, g, res, info)
    names, rows = run_query(ds, a.name)
    print(QUERIES[a.name][0])
    print(" | ".join(names))
    for row in rows:
        print(" | ".join("" if v is None else _short(v) for v in row))
    print(f"({len(rows)} rows)")
    return 0


def cmd_validate(a: argparse.Namespace) -> int:
    ok = _check(load_with_updates(a.file, a.update))
    if ok:
        print("conforms")
    return 0 if ok else 1


def cmd_verify(a: argparse.Namespace) -> int:
    # Each file's local copies are resolved against that file's own folder.
    g = load_with_updates(a.file, a.update)
    results = {}
    for f in [a.file, *a.update]:
        results.update(verify_sources(load(f), Path(f).parent))
    for p, r in sorted(results.items()):
        print(f"  {r:<14} {text_of(g, p)}")
    missing = sum(r == "missing file" for r in results.values())
    if missing:
        print(f"{missing} of {len(results)} passages skipped: their local source copies are not on disk. "
              "The published graphs expect them in ../sources-raw/ (outside the repository); "
              "run `uv run python scripts/fetch_sources.py` to download the public sources and check their hashes.",
              file=sys.stderr)
    return 0 if "failed" not in results.values() else 1


def cmd_export(a: argparse.Namespace) -> int:
    print(json.dumps(to_aif(load(a.file)), indent=1))
    return 0


def site_specs(tokens: list[str]) -> tuple[list[tuple[str, list[str]]], str | None]:
    """Group build-site arguments: each `--update FILE` applies to the base graph named before it."""
    specs, out, i = [], None, 0
    while i < len(tokens):
        token = tokens[i]
        name, _, inline = token.partition('=')
        if name in ('-o', '--out', '--update'):
            if inline:
                value, i = inline, i + 1
            elif i + 1 < len(tokens):
                value, i = tokens[i + 1], i + 2
            else:
                raise ValueError(f'{name} needs a value')
            if name == '--update':
                if not specs:
                    raise ValueError('--update must follow the base graph it applies to')
                specs[-1][1].append(value)
            else:
                out = value
        elif token.startswith('-'):
            raise ValueError(f'unknown option {token}')
        else:
            specs.append((token, []))
            i += 1
    return specs, out


def cmd_build_site(a: argparse.Namespace) -> int:
    from argraph.site import build_site
    try:
        specs, out = site_specs(a.tokens)
        if not specs or out is None:
            raise ValueError('usage: argraph build-site BASE [--update FILE ...] [BASE ...] -o DIR')
        data = build_site(specs, out)
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 1
    print(f"Built {len(data['graphs'])} graphs in {out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="argraph", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("solve", help="validate, build arguments, label them, print a report")
    s.add_argument("file")
    s.add_argument("--ordering", choices=[aspic.WEAKEST_LINK, aspic.LAST_LINK], default=aspic.WEAKEST_LINK)
    s.add_argument("--no-transposition", action="store_true", help="do not close strict rules under transposition")
    s.add_argument("--preferred", action="store_true",
                   help="also report, for each key step, in how many preferred extensions it is accepted")
    s.add_argument("--out", help="write source and derived run graph as TriG")
    s.add_argument("--update", action="append", default=[], metavar="FILE",
                   help="update file added on top of the base graph (repeatable, applied in order)")
    s.set_defaults(func=cmd_solve)
    q = sub.add_parser("query", help="run a named query; 'list' shows them")
    q.add_argument("name")
    q.add_argument("files", nargs="*", help=".ttl (solved on the fly) or .trig with run graphs")
    q.set_defaults(func=cmd_query)
    v = sub.add_parser("validate", help="SHACL validation only")
    v.add_argument("file")
    v.add_argument("--update", action="append", default=[], metavar="FILE", help="update file (repeatable)")
    v.set_defaults(func=cmd_validate)
    c = sub.add_parser("verify-sources", help="check quotes and hashes against local copies")
    c.add_argument("file")
    c.add_argument("--update", action="append", default=[], metavar="FILE",
                   help="update file (repeatable); its local copies resolve against its own folder")
    c.set_defaults(func=cmd_verify)
    e = sub.add_parser("export-aif", help="print AIFdb-style JSON")
    e.add_argument("file")
    e.set_defaults(func=cmd_export)
    b = sub.add_parser("build-site", help="build an offline static demo from RDF graphs",
                       usage="argraph build-site BASE [--update FILE ...] [BASE [--update FILE ...] ...] -o DIR",
                       description="Each --update FILE applies to the base graph named before it. The page then shows "
                                   "the graph after the updates, with a section comparing it to the base graph.")
    b.add_argument("tokens", nargs=argparse.REMAINDER, help="base graphs, --update files and -o DIR, in order")
    b.set_defaults(func=cmd_build_site)
    from argraph.pipeline.cli import add_commands  # extract, review-sample
    add_commands(sub)
    a = p.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
