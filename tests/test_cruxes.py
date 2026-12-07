"""Check exported sensitivity against independent edits and direct re-solving."""
from itertools import combinations
import pytest
from rdflib import Graph, URIRef
from argraph.cruxes import sensitivity
from argraph.rdfgraph import AG, instances, load, solve_graph
from argraph.site import export_graph


def direct(g, removed=(), flip=None):
    trial = Graph()
    trial += g
    for node in removed:
        trial.remove((URIRef(node), None, None))
    if flip:
        node = URIRef(flip)
        hi, lo = g.value(node, AG.preferred), g.value(node, AG.dispreferred)
        trial.set((node, AG.preferred, lo))
        trial.set((node, AG.dispreferred, hi))
    return solve_graph(trial)[0]


def test_toy_single_removals_and_flips():
    g = load('data/toy.ttl')
    keys = sorted(str(p) for p in instances(g, AG.Proposition) if g.value(p, AG.curationStatus) != AG.Declined)
    result = sensitivity(g, keys)
    before = solve_graph(g)[0]
    assert len(result['interventions']) == 9
    for item in result['interventions']:
        if 'error' in item:
            with pytest.raises(ValueError, match='preference cycle'):
                direct(g, flip=item['id'])
            continue
        after = direct(g, [item['id']] if item['operation'] == 'remove' else (),
                       item['id'] if item['operation'] == 'flip' else None)
        assert item['effects'] == [dict(proposition=p, before=before.status(p), after=after.status(p))
                                   for p in keys if before.status(p) != after.status(p)]


def test_toy_minimum_sets_exhaustive():
    g = load('data/toy.ttl')
    # Without preferences the library example has unresolved key propositions.
    for node in instances(g, AG.Preference):
        g.remove((node, None, None))
    keys = sorted(str(p) for p in instances(g, AG.Proposition))
    result = sensitivity(g, keys)
    assert result['minimum_sets']
    conflicts = sorted(map(str, instances(g, AG.Conflict)))
    for minimum in result['minimum_sets']:
        goals = {'accepted'} if minimum['goal'] == 'accepted' else {'rejected', 'unsupported'}
        expected = []
        for size in range(1, 4):
            expected = [list(ids) for ids in combinations(conflicts, size)
                        if direct(g, ids).status(minimum['proposition']) in goals]
            if expected:
                break
        assert [s['items'] for s in minimum['sets']] == expected
        assert minimum['size'] == (len(expected[0]) if expected else None)


@pytest.mark.slow
def test_public_crux_references():
    for path in ['data/thesis.ttl', 'data/pra.ttl']:
        graph = export_graph(path)
        props = {p['id']: p for p in graph['propositions']}
        rules = {r['id'] for r in graph['inferences']}
        ids = {x['id'] for x in graph['cruxes']['interventions']}
        assert set(graph['cruxes']['keys']) <= props.keys()
        for x in graph['cruxes']['interventions']:
            if x['operation'] == 'flip':  # a preference: its two ends are inferences or premises
                assert x['attack'] is None and set(x['preference'].values()) <= props.keys() | rules
            else:
                assert x['attack']['attacker'] in props
                assert x['attack']['target'] in props.keys() | rules
            assert x['sources'] and x['critical_question']
            for source in x['sources']:
                assert source['quote'] == props[source['proposition']]['quote']
            for e in x['effects']:
                assert e['proposition'] in props
        for m in graph['cruxes']['minimum_sets']:
            for s in m['sets']:
                assert set(s['items']) <= ids
