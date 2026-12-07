"""The worked preference case (docs/modelling-notes.md): randomised measurement over self-report, at a7.

The published graph encodes the judgment as a rebuttal that wins because of two source-based
preferences. The encoding it replaced, an undercutter of the step from self-reports to speed-up,
is rebuilt here from its original Turtle. Both must give the same status to every proposition they
share, under weakest-link and under last-link, with and without the update files.
"""
from pathlib import Path

import pytest
from rdflib import Graph, URIRef

from argraph.aspic import LAST_LINK, WEAKEST_LINK
from argraph.rdfgraph import AG, instances, load_with_updates, solve_graph, validate

EX = 'https://amirks.eu/data/thesis#'
UPDATES = sorted(str(p) for p in Path('data/updates').glob('*.ttl'))
PREFERENCE_ITEMS = ['surveySign', 'surveySpeedup', 'trialMeasurement', 'measuredNoSpeedup', 'a7', 'surveySupport',
                    'prefTrialRule', 'prefTrialPremise']

# The encoding used until 6 December 2026, copied from data/thesis.ttl at that date.
UNDERCUTTER = """
@prefix ag: <https://amirks.eu/ns/argraph#> . @prefix ex: <https://amirks.eu/data/thesis#> .
@prefix prov: <http://www.w3.org/ns/prov#> . @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
ex:surveySupport a ag:DefeasibleInference ; prov:wasAttributedTo ex:curator ; ag:conclusion ex:L1claim ;
    ag:curationStatus ag:Proposed ; ag:premise ex:p10 ; ag:scheme ex:sign1 ;
    rdfs:label "Self-reports of gains from AI tools, as a separate sign of task speed-up." .
ex:a7 a ag:Conflict ; ag:conflictKind ag:Undercutter ; ag:conflicted ex:surveySupport ;
    ag:conflicting ex:surveyCaution ; ag:title "Self-reported speed-ups may not match measured ones" ;
    ag:curationStatus ag:Proposed .
ex:surveyCaution a ag:Proposition ; prov:wasAttributedTo ex:curator ; ag:curationStatus ag:Proposed ;
    ag:rationale "Curator-authored." ; ag:text "Self-reported productivity is not reliable evidence of actual task speed-up." .
ex:surveyReliability a ag:DefeasibleInference ; prov:wasAttributedTo ex:curator ; ag:conclusion ex:surveyCaution ;
    ag:curationStatus ag:Proposed ; ag:premise ex:p11, ex:p28, ex:p06 ; ag:scheme ex:testimonyCheck3 ;
    rdfs:label "Self-reports were checked against measurement and were wrong in sign." .
ex:testimonyCheck3 a ag:Scheme ; ag:arity 3 ; ag:curationStatus ag:Proposed .
"""


def preference_encoding(updates):
    return load_with_updates('data/thesis.ttl', updates)


def undercutter_encoding(updates):
    g = preference_encoding(updates)
    for name in PREFERENCE_ITEMS:
        g.remove((URIRef(EX + name), None, None))
    g += Graph().parse(data=UNDERCUTTER, format='turtle')
    return g


def statuses(g, ordering):
    res, info = solve_graph(g, ordering)
    return {str(p): res.status(info['merged'].get(str(p), str(p))) for p in instances(g, AG.Proposition)}, res


@pytest.mark.slow
@pytest.mark.parametrize('ordering', [WEAKEST_LINK, LAST_LINK])
@pytest.mark.parametrize('updates', [[], UPDATES], ids=['base', 'with-updates'])
def test_both_encodings_give_the_same_verdicts(ordering, updates):
    new, old = preference_encoding(updates), undercutter_encoding(updates)
    assert validate(new)[0]
    new_status, new_res = statuses(new, ordering)
    old_status, old_res = statuses(old, ordering)
    shared = new_status.keys() & old_status.keys()
    assert EX + 'L1claim' in shared and EX + 'main' in shared and len(shared) > 45
    assert {p: new_status[p] for p in shared} == {p: old_status[p] for p in shared}
    # The survey line is out in both: by form in the old one, by preference in the new one.
    for res in (new_res, old_res):
        survey = [a for a in res.arguments if a.rule and a.rule.name == EX + 'surveySupport']
        assert survey and all(res.labels[a] == 'OUT' for a in survey)
    assert new_status[EX + 'measuredNoSpeedup'] == 'accepted' and new_status[EX + 'surveySpeedup'] == 'rejected'
    # The rebuttal fails in one direction only, because of the preferences.
    rebuts = [x for x in new_res.attacks if x.kind == 'rebut'
              and {x.attacker.conclusion, x.on.conclusion} == {EX + 'measuredNoSpeedup', EX + 'surveySpeedup'}]
    assert {(x.attacker.conclusion == EX + "measuredNoSpeedup", x.defeat) for x in rebuts} == {(False, False), (True, True)}


def without(g, *names):
    trial = Graph()
    trial += g
    for name in names:
        trial.remove((URIRef(EX + name), None, None))
    return trial


def test_weakest_link_needs_both_preferences_last_link_needs_the_rule_one():
    """The trap the audit described: under weakest-link an inference preference alone changes nothing."""
    g = preference_encoding([])
    for ordering, dropped, expected in [
            (WEAKEST_LINK, ['prefTrialPremise'], 'undecided'), (WEAKEST_LINK, ['prefTrialRule'], 'undecided'),
            (LAST_LINK, ['prefTrialPremise'], 'rejected'), (LAST_LINK, ['prefTrialRule'], 'undecided'),
            (WEAKEST_LINK, ['prefTrialRule', 'prefTrialPremise'], 'undecided')]:
        status, _ = statuses(without(g, *dropped), ordering)
        assert status[EX + 'surveySpeedup'] == expected, (ordering, dropped)


def test_the_preferences_carry_source_based_reasons():
    g = preference_encoding([])
    prefs = sorted(instances(g, AG.Preference), key=str)
    assert [str(p).rsplit('#', 1)[1] for p in prefs] == ['prefTrialPremise', 'prefTrialRule']
    for p in prefs:
        grounds = set(g.objects(p, AG.groundedIn))
        assert grounds == {URIRef(EX + 'p11'), URIRef(EX + 'p28')}
        assert all(g.value(q, AG.fromPassage) is not None for q in grounds)
        assert g.value(p, AG.rationale) and g.value(p, AG.curationStatus) == AG.Proposed
