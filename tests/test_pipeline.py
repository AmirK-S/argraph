"""End to end on data/toy.ttl: RDF -> ASPIC+ -> Dung -> labels -> run graph -> SPARQL."""

from datetime import datetime, timezone
from pathlib import Path

from rdflib import Dataset, URIRef

from argraph.aspic import LAST_LINK, WEAKEST_LINK
from argraph.cli import main
from argraph.queries import QUERIES, run_query
from argraph.rdfgraph import AG, load, solve_graph, verify_sources, write_run

TOY = "data/toy.ttl"
EX = "https://amirks.eu/data/toy/library#"


def statuses(ordering):
    g = load(TOY)
    res, info = solve_graph(g, ordering)
    return {p[len(EX):]: ("declined" if p in info["declined"] else res.status(info["merged"].get(p, p)))
            for p in map(str, g.subjects(AG.text, None))}


def test_toy_weakest_link():
    s = statuses(WEAKEST_LINK)
    assert s == {"snores": "accepted", "warned": "accepted", "professor": "accepted", "booked": "accepted",
                 "phoneNoise": "rejected", "groupStudy": "rejected", "groupStudyCancelled": "accepted",
                 "snoresAgain": "accepted", "readerLeft": "declined", "misbehaves": "accepted",
                 "accessDenied": "rejected", "accessKept": "accepted", "mustLeave": "unsupported"}


def test_toy_last_link_flips_the_access_question():
    s = statuses(LAST_LINK)
    assert (s["accessDenied"], s["accessKept"], s["mustLeave"]) == ("accepted", "rejected", "accepted")


def run_dataset(*orderings) -> Dataset:
    g = load(TOY)
    ds = Dataset(default_union=True)
    for i, o in enumerate(orderings):
        res, info = solve_graph(g, o)
        write_run(ds, g, res, info, when=datetime(2026, 12, 1, 10, i, tzinfo=timezone.utc))
    return ds


def test_results_live_in_a_separate_named_graph():
    ds = run_dataset(WEAKEST_LINK)
    runs = [c for c in ds.graphs() if (c.identifier, None, AG.Run) in c]
    sources = [c for c in ds.graphs() if "/source/" in str(c.identifier)]
    assert len(runs) == 1 and len(sources) == 1
    assert not list(sources[0].triples((None, AG.label, None)))
    assert not list(sources[0].triples((None, AG.acceptance, None)))
    assert len(load(TOY)) == len(sources[0])
    assert list(runs[0].triples((URIRef(EX + "accessKept"), AG.acceptance, AG.Accepted)))


def rows(ds, name):
    return [tuple(str(v).split("#")[-1] if v is not None else None for v in r) for r in run_query(ds, name)[1]]


def test_every_competency_question_answers_on_the_toy():
    ds = run_dataset(WEAKEST_LINK, LAST_LINK)
    assert set(QUERIES) == {"proposition-status", "accepted-single-source", "unanswered-attacks", "failed-attacks",
                            "undercut-rules", "unverified-propositions", "premises-without-source",
                            "provenance-trail", "awaiting-review", "pending-merges", "diff-runs",
                            "open-critical-questions"}
    assert rows(ds, "open-critical-questions") == []  # the toy declares no critical questions
    assert ("accessDenied", "The reader may be denied access.", "Accepted", "1") in rows(ds, "proposition-status")
    assert {r[0] for r in rows(ds, "accepted-single-source")} >= {"accessDenied", "snores"}
    assert {r[1] for r in rows(ds, "unanswered-attacks")} >= {"At 14:05 noise rules were suspended for group study."}
    assert {(r[1], r[2]) for r in rows(ds, "failed-attacks")} >= {
        ("The noise from seat 12 was a phone, not snoring.", "The reader in seat 12 was snoring.")}
    assert rows(ds, "undercut-rules") == [("d1", "d1: snoring counts as misbehaving", "groupStudy",
                                           "At 14:05 noise rules were suspended for group study.", "Rejected")]
    assert {(r[0], r[2]) for r in rows(ds, "unverified-propositions")} == {("readerLeft", "Failed"),
                                                                         ("snoresAgain", "Unverified")}
    assert {r[0] for r in rows(ds, "premises-without-source")} == {"misbehaves", "accessDenied"}
    trail = {r[0]: r for r in rows(ds, "provenance-trail")}
    assert trail["snores"][5] == "The reader in seat 12 was snoring loudly." and trail["snores"][11] == "Approved"
    assert {r[0] for r in rows(ds, "awaiting-review")} == {"merge1", "snoresAgain"}
    assert {r[1] for r in rows(ds, "pending-merges")} == {"snores", "snoresAgain"}
    assert {(r[0], r[1], r[2]) for r in rows(ds, "diff-runs")} == {
        ("The reader keeps access to the reading room.", "Accepted", "Rejected"),
        ("The reader may be denied access.", "Rejected", "Accepted"),
        ("The reader must leave the reading room now.", "Unsupported", "Accepted")}


def test_merge_applies_only_after_approved_review():
    """A pending merge changes nothing; an approved, reviewed merge maps the duplicate onto the kept claim."""
    g = load(TOY)
    res, info = solve_graph(g)
    assert info["merged"] == {}
    assert len({a.conclusion for a in res.arguments} & {EX + "snores", EX + "snoresAgain"}) == 2
    g.update(f"""PREFIX ag: <https://amirks.eu/ns/argraph#> PREFIX prov: <http://www.w3.org/ns/prov#>
        PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
        DELETE {{ <{EX}merge1> ag:curationStatus ?s }} INSERT {{ <{EX}merge1> ag:curationStatus ag:Approved ;
          ag:keep <{EX}snores> . <{EX}rev3> a ag:Review ; ag:reviews <{EX}merge1> ; ag:decision ag:Approved ;
          prov:wasAssociatedWith <{EX}reviewer> ; prov:endedAtTime "2026-12-03T00:00:00Z"^^xsd:dateTime }}
        WHERE {{ <{EX}merge1> ag:curationStatus ?s }}""")
    res, info = solve_graph(g)
    assert info["merged"] == {EX + "snores": EX + "snores", EX + "snoresAgain": EX + "snores"}
    assert EX + "snoresAgain" not in {a.conclusion for a in res.arguments}


def test_declared_extraction_checks_match_the_cross_check():
    g = load(TOY)
    computed = verify_sources(g, Path(TOY).parent)
    for p, check in g.subject_objects(AG.extractionCheck):
        if check == AG.Verified:
            assert computed[str(p)] == "verified", p
        if check == AG.Failed:
            assert computed[str(p)] == "failed", p


def test_cli(capsys, tmp_path):
    out = tmp_path / "run.trig"
    assert main(["solve", TOY, "--out", str(out)]) == 0
    text = capsys.readouterr().out
    assert "12 arguments" in text and "declined (not solved)" in text
    assert main(["query", "diff-runs", str(out), str(out)]) == 0
    assert "(0 rows)" in capsys.readouterr().out
    assert main(["query", "proposition-status", TOY]) == 0
    assert main(["validate", TOY]) == 0
    assert main(["verify-sources", TOY]) == 1  # readerLeft's quote is not in the document, on purpose


def test_merge_chains_and_overlaps_are_deterministic():
    from rdflib import Graph, RDF, Namespace
    from argraph.rdfgraph import theory_from_graph
    ex = Namespace("urn:merge:")
    def graph(proposals):
        g = Graph()
        for name, candidates, keep in proposals:
            g.add((ex[name], RDF.type, AG.MergeProposal))
            g.add((ex[name], AG.curationStatus, AG.Approved))
            g.add((ex[name], AG.keep, ex[keep]))
            for c in candidates:
                g.add((ex[name], AG.mergeCandidate, ex[c]))
        return g
    proposals = [("m1", ["a", "b"], "b"), ("m2", ["b", "c"], "c"), ("m3", ["a", "c"], "c")]
    expected = {str(ex[x]): str(ex.c) for x in "abc"}
    for items in (proposals, proposals[::-1]):
        assert theory_from_graph(graph(items))[1]["merged"] == expected


def test_conflicting_merge_keep_decisions_are_rejected():
    import pytest
    from rdflib import Graph
    from argraph.rdfgraph import theory_from_graph
    for decisions in [('ex:a', 'ex:b'), ('ex:b', 'ex:a')]:
        g = Graph().parse(data=f'''@prefix ag: <{AG}> . @prefix ex: <urn:merge:> .
            ex:m1 a ag:MergeProposal ; ag:curationStatus ag:Approved ;
                ag:mergeCandidate ex:a, ex:b ; ag:keep {decisions[0]} .
            ex:m2 a ag:MergeProposal ; ag:curationStatus ag:Approved ;
                ag:mergeCandidate ex:a, ex:b ; ag:keep {decisions[1]} .''', format="turtle")
        with pytest.raises(ValueError, match="conflicting"):
            theory_from_graph(g)


def test_queries_use_the_runs_source_version():
    from rdflib import Literal
    ds = run_dataset(WEAKEST_LINK)
    g = load(TOY)
    # Change every literal, retaining the theory and all source IRIs.
    for s, p, o in list(g):
        if isinstance(o, Literal) and o.datatype is None and o.language is None:
            g.set((s, p, Literal("current: " + str(o))))
    # Use the original theory because quote text is irrelevant to solving.
    res, info = solve_graph(load(TOY), LAST_LINK)
    write_run(ds, g, res, info, when=datetime(2026, 12, 2, tzinfo=timezone.utc))
    source_literals = {o for _, _, o in load(TOY) if isinstance(o, Literal) and o.datatype is None}
    for name in QUERIES:
        values = {v for row in run_query(ds, name)[1] for v in row if v is not None}
        assert not values & source_literals, (name, values & source_literals)


def test_gap_map_query_on_a_run_equals_the_plain_graph_query():
    """CQ12 over the latest run's source graph gives the rows the site exports from the plain graph."""
    from argraph.queries import open_critical_questions
    g = load("data/pra.ttl")
    ds = Dataset(default_union=True)
    res, info = solve_graph(g)
    write_run(ds, g, res, info)
    names, found = run_query(ds, "open-critical-questions")
    expected = open_critical_questions(g)
    assert names == ["inference", "inferenceLabel", "schemeLabel", "question", "text"]
    assert sorted((str(r[0]), str(r[3])) for r in found) == sorted((e["inference"], e["question"]) for e in expected)
    assert len(expected) == 12


def test_run_graph_records_which_kind_of_unsupported():
    ds = run_dataset(WEAKEST_LINK)
    (run,) = [c for c in ds.graphs() if (c.identifier, None, AG.Run) in c]
    unsupported = set(run.subjects(AG.acceptance, AG.Unsupported))
    detailed = set(run.subjects(AG.acceptanceDetail, None))
    assert unsupported and unsupported == detailed
    assert set(run.objects(None, AG.acceptanceDetail)) <= {AG.NoArgument, AG.AllArgumentsDefeated}
