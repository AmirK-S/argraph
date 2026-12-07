"""RDF side of the pipeline: load, validate, build a Theory, write a run graph.

Source data and computed results never share a graph: results go into a named
graph whose IRI is the run IRI (an ag:Run node lives in it).
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from functools import lru_cache
from importlib.resources import files
from pathlib import Path

from pyshacl import validate as shacl_validate
from rdflib import RDF, Dataset, Graph, Literal, Namespace, URIRef
from rdflib.compare import to_isomorphic
from rdflib.namespace import PROV, RDFS, XSD

from argraph import aspic
from argraph.aspic import NEG, Argument, Result, Theory
from argraph.dung import IN, OUT, UNDEC

AG = Namespace("https://amirks.eu/ns/argraph#")
BASE = "https://amirks.eu/data/"
ONTOLOGY = files("argraph") / "ontology"


@lru_cache(maxsize=1)
def vocabulary() -> Graph:
    """The vocabulary graph (cached: do not mutate)."""
    return Graph().parse(str(ONTOLOGY / "argraph.ttl"))


def load(path: str | Path) -> Graph:
    """Load a Turtle (or TriG, union of its graphs) file into one plain graph."""
    path = Path(path)
    if path.suffix == ".trig":
        ds = Dataset()
        ds.parse(path, format="trig")
        g = Graph()
        for ctx in ds.graphs():
            if not str(ctx.identifier).startswith(BASE + "run/"):
                g += ctx
        return g
    return Graph().parse(path)


def load_with_updates(path: str | Path, updates=()) -> Graph:
    """The base graph plus update files, applied in the order given.

    An update file only adds triples; the base file on disk is never changed.
    """
    g = load(path)
    for update in updates:
        g += load(update)
    return g


def digest(g: Graph) -> str:
    """Content hash that is stable under blank node renaming."""
    return f"{to_isomorphic(g).graph_digest():x}"


def validate(g: Graph) -> tuple[bool, str]:
    shapes = Graph().parse(str(ONTOLOGY / "shapes.ttl"))
    conforms, _, text = shacl_validate(g, shacl_graph=shapes, ont_graph=vocabulary(),
                                       advanced=True, allow_warnings=False)
    return conforms, text


def _status(g: Graph, node) -> URIRef | None:
    return g.value(node, AG.curationStatus)


def instances(g: Graph, cls: URIRef) -> set:
    vocab = vocabulary()
    classes = {cls} | {s for s in vocab.transitive_subjects(RDFS.subClassOf, cls)}
    return {s for c in classes for s in g.subjects(RDF.type, c)}


def theory_from_graph(g: Graph) -> tuple[Theory, dict]:
    """Build the ASPIC+ theory. Declined and withdrawn items are left out; approved merges are applied.

    A hedged item stays: the curator narrows what they assert, the original remains a contested step.
    """
    declined = {s for status in (AG.Declined, AG.Withdrawn) for s in g.subjects(AG.curationStatus, status)}
    # Candidate links define equivalence classes; keep links define their representative.
    links: dict = {}
    for m in sorted(instances(g, AG.MergeProposal), key=str):
        if _status(g, m) == AG.Approved:
            keeps = set(g.objects(m, AG.keep))
            candidates = set(g.objects(m, AG.mergeCandidate))
            if len(keeps) != 1 or not keeps <= candidates:
                raise ValueError("approved merge needs exactly one candidate to keep")
            keep = next(iter(keeps))
            for c in candidates:
                links.setdefault(c, set())
                links.setdefault(keep, set())
                if c != keep:
                    links[c].add(keep)
    canon: dict = {}
    pending = set(links)
    while pending:
        resolved = set()
        for candidate in sorted(pending, key=str):
            targets = links[candidate]
            if not targets:
                canon[candidate] = candidate
            elif targets <= canon.keys():
                representatives = {canon[t] for t in targets}
                if len(representatives) != 1:
                    raise ValueError("conflicting merge keep decisions")
                canon[candidate] = next(iter(representatives))
            else:
                continue
            resolved.add(candidate)
        if not resolved:
            raise ValueError("conflicting merge keep decisions: cycle")
        pending -= resolved

    def lit(node) -> str:
        return str(canon.get(node, node))

    props = instances(g, AG.Proposition) - declined
    axioms = {lit(p) for p in props if g.value(p, AG.kbRole) == AG.Axiom}
    premises = {lit(p) for p in props if g.value(p, AG.kbRole) == AG.OrdinaryPremise}
    rules = []
    for r in sorted(instances(g, AG.Inference) - declined, key=str):
        ants = tuple(sorted({lit(p) for p in g.objects(r, AG.premise)}))
        if any(p in declined for p in g.objects(r, AG.premise)) or g.value(r, AG.conclusion) in declined:
            continue
        strict = (r, RDF.type, AG.StrictInference) in g
        rules.append(aspic.Rule(str(r), ants, lit(g.value(r, AG.conclusion)), strict))
    pairs = set()
    conflict_pairs = {}
    for c in sorted(instances(g, AG.Conflict) - declined, key=str):
        a, b = g.value(c, AG.conflicting), g.value(c, AG.conflicted)
        if a in declined or b in declined:
            continue
        target = str(b) if g.value(c, AG.conflictKind) == AG.Undercutter else lit(b)
        pairs.add(frozenset({lit(a), target}))
        conflict_pairs[str(c)] = sorted({lit(a), target})
    rule_prefs, prem_prefs = set(), set()
    rule_names = {r.name for r in rules}
    for p in instances(g, AG.Preference) - declined:
        hi, lo = g.value(p, AG.preferred), g.value(p, AG.dispreferred)
        if str(hi) in rule_names and str(lo) in rule_names:
            rule_prefs.add((str(lo), str(hi)))
        elif lit(hi) in premises and lit(lo) in premises:
            prem_prefs.add((lit(lo), lit(hi)))
    th = Theory(axioms, premises, rules, pairs, rule_prefs, prem_prefs)
    info = {"declined": sorted(str(x) for x in declined), "merged": {str(k): str(v) for k, v in canon.items()},
            "proposed": sorted(str(s) for s in g.subjects(AG.curationStatus, AG.Proposed)),
            "conflict_pairs": conflict_pairs}
    return th, info


def text_of(g: Graph, lit: str) -> str:
    """Readable text for a literal: proposition text, rule label, or 'not ...'."""
    if lit.startswith(NEG):
        return "not (" + text_of(g, lit[1:]) + ")"
    node = URIRef(lit)
    t = g.value(node, AG.text) or g.value(node, RDFS.label)
    return str(t) if t is not None else lit.split("#")[-1].split("/")[-1]


def node_for(lit: str) -> URIRef:
    if lit.startswith(NEG):
        return URIRef(BASE + "neg/" + hashlib.sha1(lit.encode()).hexdigest()[:16])
    return URIRef(lit)


def arg_iri(a: Argument) -> URIRef:
    return URIRef(BASE + "arg/" + hashlib.sha1(a.key.encode()).hexdigest()[:16])


LABEL = {IN: AG.In, OUT: AG.Out, UNDEC: AG.Undec}
KIND = {aspic.REBUT: AG.Rebut, aspic.UNDERMINE: AG.Undermine, aspic.UNDERCUT: AG.Undercut}
STATUS = {"accepted": AG.Accepted, "rejected": AG.Rejected, "undecided": AG.Undecided,
          "unsupported": AG.Unsupported, "inconsistent": AG.Inconsistent}
DETAIL = {"no-argument": AG.NoArgument, "all-defeated": AG.AllArgumentsDefeated}


def write_run(ds: Dataset, source: Graph, res: Result, info: dict, when: datetime | None = None) -> URIRef:
    """Add the source graph and a derived run graph to `ds`; return the run IRI."""
    when = when or datetime.now(timezone.utc)
    src_id = URIRef(BASE + "source/" + digest(source)[:16])
    src = ds.graph(src_id)
    if len(src) == 0:
        src += source
    stamp = when.strftime("%Y%m%dT%H%M%S%fZ")
    run = URIRef(f"{BASE}run/{stamp}-{res.ordering}")
    out = ds.graph(run)
    out.add((run, RDF.type, AG.Run))
    out.add((run, PROV.startedAtTime, Literal(when.isoformat(), datatype=XSD.dateTime)))
    out.add((run, AG.sourceGraph, src_id))
    out.add((run, AG.ordering, AG.WeakestLink if res.ordering == aspic.WEAKEST_LINK else AG.LastLink))
    out.add((run, AG.transposition, Literal(res.transposition)))
    for w in res.warnings:
        out.add((run, AG.warning, Literal(w)))
    rule_nodes = {}
    for r in res.added_rules:
        node = URIRef(BASE + "rule/" + hashlib.sha1(r.name.encode()).hexdigest()[:16])
        rule_nodes[r.name] = node
        out.add((node, RDF.type, AG.TransposedRule))
        out.add((node, AG.transposes, URIRef(r.transposed_from)))
        out.add((node, RDFS.label, Literal(str(r))))
    for a in res.arguments:
        n = arg_iri(a)
        out.add((n, RDF.type, AG.Argument))
        out.add((n, AG.concludes, node_for(a.conclusion)))
        out.add((n, AG.label, LABEL[res.labels[a]]))
        out.add((n, RDFS.label, Literal(a.key)))
        if a.conclusion.startswith(NEG):
            out.add((node_for(a.conclusion), RDF.type, AG.Negation))
            out.add((node_for(a.conclusion), AG.negationOf, node_for(a.conclusion[1:])))
        if a.rule is not None:
            out.add((n, AG.topRule, rule_nodes.get(a.rule.name, URIRef(a.rule.name))))
            for s in a.subs:
                out.add((n, AG.directSub, arg_iri(s)))
        for p in a.prem:
            out.add((n, AG.usesPremise, URIRef(p)))
    for i, x in enumerate(res.attacks):
        n = URIRef(f"{run}/attack/{i}")
        out.add((n, RDF.type, AG.Attack))
        out.add((n, AG.attacker, arg_iri(x.attacker)))
        out.add((n, AG.attacked, arg_iri(x.target)))
        out.add((n, AG.onSubArgument, arg_iri(x.on)))
        out.add((n, AG.attackKind, KIND[x.kind]))
        out.add((n, AG.isDefeat, Literal(x.defeat)))
    for p in instances(source, AG.Proposition):
        if str(p) not in info["declined"]:
            detail = res.detailed_status(info["merged"].get(str(p), str(p)))
            out.add((p, AG.acceptance, STATUS[res.status(info["merged"].get(str(p), str(p)))]))
            if detail in DETAIL:
                out.add((p, AG.acceptanceDetail, DETAIL[detail]))
    return run


def solve_graph(g: Graph, ordering: str = aspic.WEAKEST_LINK, transposition: bool = True) -> tuple[Result, dict]:
    th, info = theory_from_graph(g)
    return aspic.solve(th, ordering, transposition), info


def verify_sources(g: Graph, base_dir: Path) -> dict[str, str]:
    """Cross-check each sourced proposition: local copy hash and exact quote.

    Passages cited by a curator note (ag:cites) and used by no proposition are checked too, keyed by
    the passage IRI. Returns {IRI: 'verified' | 'failed' | 'no local copy' | 'missing file'}; 'missing file'
    means the graph names a local copy that is not on disk (scripts/fetch_sources.py downloads them).
    """
    out = {}
    used = set(g.objects(None, AG.fromPassage))
    cited = [(passage, passage) for passage in sorted(set(g.objects(None, AG.cites)) - used, key=str)]
    for p, passage in [*g.subject_objects(AG.fromPassage), *cited]:
        doc = g.value(passage, AG.inDocument)
        copy = g.value(doc, AG.localCopy)
        if copy is None:
            out[str(p)] = "no local copy"
            continue
        path = base_dir / str(copy)
        if not path.exists():
            out[str(p)] = "missing file"
            continue
        data = path.read_bytes()
        ok = (hashlib.sha256(data).hexdigest() == str(g.value(doc, AG.sha256))
              and str(g.value(passage, AG.quote)) in data.decode("utf-8"))
        out[str(p)] = "verified" if ok else "failed"
    return out
