"""Export to and import from AIFdb-style JSON (nodes, edges, locutions).

Node types: I (proposition), RA (inference), CA (conflict), PA (preference).
Edges have fromID/toID only; the role of an edge follows from the node types,
as in the AIF specification (Dundee, 2011, Definition 1.1).

Plain AIF has no place for: axiom versus ordinary premise, strict versus
defeasible (beyond the RA text), our IRIs, curation status. These
go in an extra per-node key "x_argraph", which other AIF tools should ignore.
Provenance, including passages, extractions and reviews, is not exported.
Imported approval statuses therefore lack reviews and do not establish SHACL
conformance. External AIF interoperability has not been verified.
A symmetric contradiction is exported as two CA nodes, one per direction, as
the AIF requires a symmetric conflict to be applied twice.
"""

from __future__ import annotations

from rdflib import RDF, RDFS, Graph, Literal, URIRef

from argraph.rdfgraph import AG, instances

RA_TEXT = {True: "Deductive Inference", False: "Defeasible Inference"}


def to_aif(g: Graph) -> dict:
    nodes, edges, ids = [], [], {}

    def node(text: str, kind: str, ext: dict) -> str:
        nid = str(len(nodes) + 1)
        nodes.append({"nodeID": nid, "text": text, "type": kind, "x_argraph": ext})
        return nid

    def edge(a: str, b: str) -> None:
        edges.append({"edgeID": str(len(edges) + 1), "fromID": a, "toID": b})

    def status(x) -> str | None:
        s = g.value(x, AG.curationStatus)
        return str(s).split("#")[-1] if s else None

    for p in sorted(instances(g, AG.Proposition), key=str):
        role = g.value(p, AG.kbRole)
        ids[p] = node(str(g.value(p, AG.text)), "I", {"iri": str(p), "status": status(p),
                      "kbRole": str(role).split("#")[-1] if role else None})
    for r in sorted(instances(g, AG.Inference), key=str):
        strict = (r, RDF.type, AG.StrictInference) in g
        ids[r] = node(RA_TEXT[strict], "RA", {"iri": str(r), "strict": strict, "status": status(r),
                      "label": str(g.value(r, RDFS.label) or "")})
        for p in sorted(g.objects(r, AG.premise), key=str):
            edge(ids[p], ids[r])
        edge(ids[r], ids[g.value(r, AG.conclusion)])
    for c in sorted(instances(g, AG.Conflict), key=str):
        a, b = g.value(c, AG.conflicting), g.value(c, AG.conflicted)
        kind = g.value(c, AG.conflictKind)
        pairs = [(a, b), (b, a)] if kind == AG.Contradiction else [(a, b)]
        for x, y in pairs:
            ca = node("Conflict", "CA", {"iri": str(c), "kind": str(kind).split("#")[-1], "status": status(c)})
            edge(ids[x], ca)
            edge(ca, ids[y])
    for p in sorted(instances(g, AG.Preference), key=str):
        pa = node("Preference", "PA", {"iri": str(p), "status": status(p)})
        edge(ids[g.value(p, AG.preferred)], pa)
        edge(pa, ids[g.value(p, AG.dispreferred)])
    return {"nodes": nodes, "edges": edges, "locutions": []}


def from_aif(data: dict) -> Graph:
    """Rebuild the argument structure (not the provenance) from AIF JSON."""
    g = Graph()
    nodes = {n["nodeID"]: n for n in data["nodes"]}
    preds: dict[str, list[str]] = {k: [] for k in nodes}
    succs: dict[str, list[str]] = {k: [] for k in nodes}
    for e in data["edges"]:
        succs[e["fromID"]].append(e["toID"])
        preds[e["toID"]].append(e["fromID"])

    def iri(nid: str) -> URIRef:
        return URIRef(nodes[nid].get("x_argraph", {}).get("iri") or f"urn:aif:node:{nid}")

    def keep_status(nid: str) -> None:
        s = nodes[nid].get("x_argraph", {}).get("status")
        if s:
            g.add((iri(nid), AG.curationStatus, AG[s]))

    for nid, n in nodes.items():
        ext = n.get("x_argraph", {})
        if n["type"] == "I":
            g.add((iri(nid), RDF.type, AG.Proposition))
            g.add((iri(nid), AG.text, Literal(n["text"])))
            if ext.get("kbRole"):
                g.add((iri(nid), AG.kbRole, AG[ext["kbRole"]]))
        elif n["type"] == "RA":
            strict = ext.get("strict", n["text"] == RA_TEXT[True])
            g.add((iri(nid), RDF.type, AG.StrictInference if strict else AG.DefeasibleInference))
            if ext.get("label"):
                g.add((iri(nid), RDFS.label, Literal(ext["label"])))
            # Edges between an RA node and a PA or CA node are preferences or
            # undercuts; only I-node neighbours are premises and conclusion.
            for p in preds[nid]:
                if nodes[p]["type"] == "I":
                    g.add((iri(nid), AG.premise, iri(p)))
            (c,) = [x for x in succs[nid] if nodes[x]["type"] == "I"]
            g.add((iri(nid), AG.conclusion, iri(c)))
        elif n["type"] == "PA":
            (hi,), (lo,) = preds[nid], succs[nid]
            g.add((iri(nid), RDF.type, AG.Preference))
            g.add((iri(nid), AG.preferred, iri(hi)))
            g.add((iri(nid), AG.dispreferred, iri(lo)))
        else:
            continue
        keep_status(nid)
    cas = [k for k, n in nodes.items() if n["type"] == "CA"]
    done = set()
    for nid in cas:
        if nid in done:
            continue
        (a,), (b,) = preds[nid], succs[nid]
        node = iri(nid)
        if nodes[b]["type"] == "RA":
            kind = AG.Undercutter
        else:
            mirror = [m for m in cas if m not in done and m != nid and preds[m] == [b] and succs[m] == [a]]
            if not mirror:
                raise ValueError(f"CA node {nid} has no mirror: asymmetric contraries are out of scope")
            done.add(mirror[0])
            kind = AG.Contradiction
        done.add(nid)
        g.add((node, RDF.type, AG.Conflict))
        g.add((node, AG.conflictKind, kind))
        g.add((node, AG.conflicting, iri(a)))
        g.add((node, AG.conflicted, iri(b)))
        keep_status(nid)
    return g
