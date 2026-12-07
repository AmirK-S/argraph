"""SHACL data rules: each rule rejects a bad graph, and the good graph passes."""

import pytest
from rdflib import Graph, Namespace
from rdflib.namespace import SKOS

from argraph.rdfgraph import AG, ONTOLOGY, load, validate

SH = Namespace("http://www.w3.org/ns/shacl#")

GOOD = """
@prefix ag: <https://amirks.eu/ns/argraph#> . @prefix ex: <https://amirks.eu/data/t#> .
@prefix prov: <http://www.w3.org/ns/prov#> . @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
ex:doc a ag:SourceDocument ; dcterms:title "Doc" ; ag:version "1" ; ag:sourceType ag:OfficialRecord ;
    ag:sha256 "0000000000000000000000000000000000000000000000000000000000000000" .
ex:ext a ag:Extraction ; ag:model "m" ; ag:promptId "p" ; ag:runId "r" .
ex:pa a ag:Passage ; ag:quote "a" ; ag:locator "p. 1" ; ag:inDocument ex:doc .
ex:a a ag:Proposition ; ag:text "A" ; ag:kbRole ag:OrdinaryPremise ; ag:fromPassage ex:pa ;
    prov:wasGeneratedBy ex:ext ; ag:extractionCheck ag:Verified ; ag:evidenceKind ag:BenchmarkResult ;
    ag:curationStatus ag:Approved .
ex:b a ag:Proposition ; ag:text "B" ; ag:kbRole ag:OrdinaryPremise ; prov:wasAttributedTo ex:cur ; ag:rationale "why" .
ex:c a ag:Proposition ; ag:text "C" ; prov:wasAttributedTo ex:cur ; ag:rationale "why" .
ex:notc a ag:Proposition ; ag:text "not C" ; ag:kbRole ag:OrdinaryPremise ; prov:wasAttributedTo ex:cur ; ag:rationale "why" .
ex:scheme a ag:Scheme ; ag:arity 2 .
ex:r a ag:DefeasibleInference ; ag:premise ex:a , ex:b ; ag:conclusion ex:c ; ag:scheme ex:scheme .
ex:k1 a ag:Conflict ; ag:conflictKind ag:Contradiction ; ag:conflicting ex:notc ; ag:conflicted ex:c .
ex:k2 a ag:Conflict ; ag:conflictKind ag:Undercutter ; ag:conflicting ex:notc ; ag:conflicted ex:r .
ex:pref a ag:Preference ; ag:preferred ex:a ; ag:dispreferred ex:b .
ex:rev a ag:Review ; ag:reviews ex:a ; ag:decision ag:Approved ; prov:wasAssociatedWith ex:me ;
    prov:endedAtTime "2026-01-01T00:00:00Z"^^xsd:dateTime .
"""


def good() -> Graph:
    return Graph().parse(data=GOOD, format="turtle")


def update(g: Graph, sparql: str) -> Graph:
    g.update("PREFIX ag: <https://amirks.eu/ns/argraph#> PREFIX ex: <https://amirks.eu/data/t#> " + sparql)
    return g


def test_good_graph_and_toy_conform():
    assert validate(good())[0]
    assert validate(load("data/toy.ttl"))[0]


BAD = {
    "source-derived proposition without quote": (
        "DELETE WHERE { ex:pa ag:quote ?q }", "exact quote"),
    "source-derived proposition without locator": (
        "DELETE WHERE { ex:pa ag:locator ?l }", "locator"),
    "document without valid hash": (
        'DELETE WHERE { ex:doc ag:sha256 ?h } ; INSERT DATA { ex:doc ag:sha256 "abc" }', "sha256"),
    "inference without premises": (
        "DELETE WHERE { ex:r ag:premise ?p }", "no premise"),
    "inference without conclusion": (
        "DELETE WHERE { ex:r ag:conclusion ?c }", "exactly one conclusion"),
    "attack without target": (
        "DELETE WHERE { ex:k1 ag:conflicted ?t }", "target"),
    "attack without kind": (
        "DELETE WHERE { ex:k1 ag:conflictKind ?k }", "needs a kind"),
    "undercutter aimed at a proposition": (
        "DELETE WHERE { ex:k2 ag:conflicted ?t } ; INSERT DATA { ex:k2 ag:conflicted ex:c }", "undercutter must target"),
    "joint premises as a list": (
        "DELETE WHERE { ex:r ag:premise ?p } ; INSERT DATA { ex:r ag:premise ( ex:a ex:b ) }", "one proposition IRI"),
    "joint premises split into two inferences": (
        "DELETE WHERE { ex:r ag:premise ex:b } ; INSERT DATA { ex:r2 a ag:DefeasibleInference ; ag:premise ex:b ; "
        "ag:conclusion ex:c ; ag:scheme ex:scheme }", "arity"),
    "approved without review": (
        "DELETE WHERE { ex:rev ?p ?o }", "no review records"),
    "review without reviewer": (
        "DELETE WHERE { ex:rev <http://www.w3.org/ns/prov#wasAssociatedWith> ?w }", "no review records"),
    "extraction check outside its scale": (
        "DELETE WHERE { ex:a ag:extractionCheck ?c } ; INSERT DATA { ex:a ag:extractionCheck ag:Probable }",
        "extractionCheck must be one of"),
    "source type outside its scale": (
        "DELETE WHERE { ex:doc ag:sourceType ?t } ; INSERT DATA { ex:doc ag:sourceType ag:Blog }", "outside its declared scale"),
    "curator proposition without rationale": (
        "DELETE WHERE { ex:c ag:rationale ?r }", "no origin"),
    "extraction without run id": (
        "DELETE WHERE { ex:ext ag:runId ?r }", "extraction activity"),
    "withdrawn without review": (
        "DELETE WHERE { ex:b ag:curationStatus ?s } ; INSERT DATA { ex:b ag:curationStatus ag:Withdrawn }", "no review records"),
    "withdrawn review without rationale": (
        "DELETE WHERE { ex:rev ag:decision ?d } ; INSERT DATA { ex:rev ag:decision ag:Withdrawn ; ag:reviews ex:b . "
        "ex:b ag:curationStatus ag:Withdrawn }", "needs an ag:rationale"),
    "hedged without a narrower replacement": (
        'DELETE WHERE { ex:rev ag:decision ?d } ; INSERT DATA { ex:rev ag:decision ag:Hedged ; ag:rationale "narrowed" ; '
        'ag:reviews ex:b . ex:b ag:curationStatus ag:Hedged }', "narrower proposition"),
    "main claim without key order": (
        "INSERT DATA { ex:c ag:mainClaim true }", "must carry ag:keyorder"),
    "key steps without a main claim": (
        "INSERT DATA { ex:c ag:keyOrder 1 }", "exactly one proposition marked"),
    "two main claims": (
        "INSERT DATA { ex:c ag:keyOrder 2 ; ag:mainClaim true . ex:b ag:keyOrder 1 ; ag:mainClaim true }", "exactly one proposition marked"),
    "two steps with one order": (
        "INSERT DATA { ex:c ag:keyOrder 1 ; ag:mainClaim true . ex:b ag:keyOrder 1 }", "share one ag:keyorder"),
    "main claim that is not the last step": (
        "INSERT DATA { ex:c ag:keyOrder 1 ; ag:mainClaim true . ex:b ag:keyOrder 2 }", "exactly one proposition marked"),
    "watch link without the indicator text": (
        'INSERT DATA { ex:k1 ag:watchUrl "https://example.org"^^<http://www.w3.org/2001/XMLSchema#anyURI> }', "needs ag:watch"),
    "watch link as a plain string": (
        'INSERT DATA { ex:k1 ag:watch "An indicator" ; ag:watchUrl "https://example.org" }', "xsd:anyURI literal"),
    "evidence kind outside its scale": (
        "DELETE WHERE { ex:a ag:evidenceKind ?k } ; INSERT DATA { ex:a ag:evidenceKind ag:Rumour }", "evidenceKind must be one value"),
    "approved sourced proposition without evidence kind": (
        "DELETE WHERE { ex:a ag:evidenceKind ?k }", "needs an ag:evidencekind"),
    "conflict raising a question of another scheme": (
        'INSERT DATA { ex:q a ag:CriticalQuestion ; ag:question "Q?" ; ag:questionOrigin "curator" . '
        'ex:other a ag:Scheme ; ag:arity 1 ; ag:criticalQuestion ex:q . ex:k2 ag:raisesQuestion ex:q }', "must belong to the scheme"),
    "critical question without its text": (
        'INSERT DATA { ex:q a ag:CriticalQuestion ; ag:questionOrigin "curator" . ex:scheme ag:criticalQuestion ex:q }',
        "exactly one ag:question"),
    "curator note without a cited passage": (
        'INSERT DATA { ex:n a ag:CuratorNote ; ag:about ex:a ; ag:noteKind ag:ObservationForAuthors ; ag:title "t" ; '
        'ag:body "b" ; <http://www.w3.org/ns/prov#wasAttributedTo> ex:cur }', "cites at least one passage"),
    "modelling choice without its alternative": (
        'INSERT DATA { ex:n a ag:CuratorNote ; ag:about ex:a ; ag:noteKind ag:ModellingChoice ; ag:title "t" ; '
        'ag:body "b" ; ag:cites ex:pa ; <http://www.w3.org/ns/prov#wasAttributedTo> ex:cur }', "names the alternative"),
    "preference grounded in an unsourced proposition": (
        "INSERT DATA { ex:pref ag:groundedIn ex:b }", "grounds of a preference"),
    "approved merge without review": (
        "INSERT DATA { ex:m a ag:MergeProposal ; ag:mergeCandidate ex:b , ex:notc ; ag:keep ex:b ; "
        "ag:curationStatus ag:Approved }", "no review records"),
}


@pytest.mark.parametrize("case", sorted(BAD))
def test_bad_data_is_rejected(case):
    sparql, message = BAD[case]
    conforms, text = validate(update(good(), sparql))
    assert not conforms, case
    assert message.lower() in text.lower(), text


def test_scales_in_shapes_match_vocabulary():
    """The sh:in lists in the shapes equal the members of the SKOS schemes in the vocabulary."""
    vocab = Graph().parse(str(ONTOLOGY / "argraph.ttl"))
    shapes = Graph().parse(str(ONTOLOGY / "shapes.ttl"))
    for prop, scheme in [(AG.extractionCheck, AG.ExtractionCheckScheme), (AG.sourceType, AG.SourceTypeScheme),
                         (AG.curationStatus, AG.CurationScheme), (AG.evidenceKind, AG.EvidenceKindScheme),
                         (AG.noteKind, AG.NoteKindScheme)]:
        members = set(vocab.subjects(SKOS.inScheme, scheme))
        lists = [set(shapes.collection(o)) for s, o in shapes.subject_objects(SH["in"]) if (s, SH.path, prop) in shapes]
        assert lists == [members], prop


@pytest.mark.parametrize("change", [
    "DELETE WHERE { ex:rev a ag:Review }",
    'DELETE WHERE { ex:rev a ag:Review }; DELETE WHERE { ex:rev <http://www.w3.org/ns/prov#endedAtTime> ?t }; INSERT DATA { ex:rev <http://www.w3.org/ns/prov#endedAtTime> "yesterday" }',
    'INSERT DATA { ex:m a ag:MergeProposal ; ag:curationStatus ag:Proposed ; ag:mergeCandidate ex:a, ex:b ; ag:keep ex:a, ex:b }',
    'DELETE WHERE { ex:scheme ?p ?o }',
    'DELETE WHERE { ex:scheme a ag:Scheme }',
    'INSERT DATA { [] a ag:Proposition ; ag:text "blank" ; ag:rationale "why" ; <http://www.w3.org/ns/prov#wasAttributedTo> ex:cur }',
])
def test_audit_validation_bypasses_are_rejected(change):
    assert not validate(update(good(), change))[0]


def test_withdrawn_and_hedged_with_rationale_conform():
    g = update(good(), """INSERT DATA {
        ex:w a ag:DefeasibleInference ; ag:premise ex:a , ex:b ; ag:conclusion ex:c ; ag:scheme ex:scheme ;
            ag:curationStatus ag:Withdrawn .
        ex:revw a ag:Review ; ag:reviews ex:w ; ag:decision ag:Withdrawn ; ag:rationale "retracted" ;
            <http://www.w3.org/ns/prov#wasAssociatedWith> ex:me ;
            <http://www.w3.org/ns/prov#endedAtTime> "2026-01-01T00:00:00Z"^^<http://www.w3.org/2001/XMLSchema#dateTime> .
        ex:wide ag:curationStatus ag:Hedged . ex:narrow <http://www.w3.org/ns/prov#wasRevisionOf> ex:wide .
        ex:revh a ag:Review ; ag:reviews ex:wide ; ag:decision ag:Hedged ; ag:rationale "narrowed" ;
            <http://www.w3.org/ns/prov#wasAssociatedWith> ex:me ;
            <http://www.w3.org/ns/prov#endedAtTime> "2026-01-01T00:00:00Z"^^<http://www.w3.org/2001/XMLSchema#dateTime> .
        ex:wide a ag:Proposition ; ag:text "wide" ; prov:wasAttributedTo ex:cur ; ag:rationale "why" .
        ex:narrow a ag:Proposition ; ag:text "narrow" ; prov:wasAttributedTo ex:cur ; ag:rationale "why" .
        ex:c ag:keyOrder 2 . ex:wide ag:keyOrder 1 . ex:c ag:mainClaim true .
        }""".replace("prov:wasAttributedTo", "<http://www.w3.org/ns/prov#wasAttributedTo>"))
    ok, text = validate(g)
    assert ok, text


def test_watch_indicator_with_link_conforms():
    g = update(good(), 'INSERT DATA { ex:k1 ag:watch "An indicator, its publisher and how often" ; '
                       'ag:watchUrl "https://example.org"^^<http://www.w3.org/2001/XMLSchema#anyURI> }')
    assert validate(g)[0]


def test_critical_questions_and_notes_conform():
    g = update(good(), """INSERT DATA {
        ex:q a ag:CriticalQuestion ; ag:question "Is the sample representative?" ; ag:questionOrigin "curator" .
        ex:scheme ag:criticalQuestion ex:q . ex:k2 ag:raisesQuestion ex:q . ex:k1 ag:raisesQuestion ex:q .
        ex:n a ag:CuratorNote ; ag:about ex:r ; ag:noteKind ag:ModellingChoice ; ag:title "t" ; ag:body "b" ;
            ag:cites ex:pa ; ag:alternative "variants/x.ttl" ; <http://www.w3.org/ns/prov#wasAttributedTo> ex:cur .
        ex:pref ag:groundedIn ex:a ; ag:rationale "why" . }""")
    ok, text = validate(g)
    assert ok, text


@pytest.mark.slow
def test_published_graphs_fill_the_new_attributes():
    """Every source proposition has an evidence kind and every conflict raises a critical question."""
    from pathlib import Path
    from argraph.rdfgraph import instances, load_with_updates
    updates = sorted(str(p) for p in Path("data/updates").glob("*.ttl"))
    for g in (load_with_updates("data/thesis.ttl", updates), load("data/pra.ttl"),
              load_with_updates("data/thesis.ttl", [*updates, "data/variants/2026-11-05-metr-redaction-as-objection.ttl"])):
        assert validate(g)[0]
        sourced = set(g.subjects(AG.fromPassage, None))
        assert sourced and all(g.value(p, AG.evidenceKind) is not None for p in sourced)
        conflicts = instances(g, AG.Conflict)
        missing = {str(c) for c in conflicts if g.value(c, AG.raisesQuestion) is None}
        assert missing <= {"https://amirks.eu/data/thesis#aRedaction"}, missing
