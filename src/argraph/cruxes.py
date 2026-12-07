"""Sensitivity to RDF conflict items (including all their propagated attacks).

Removal preserves every premise and inference. Minimum means cardinality within
sizes 1..3, not a claim that no larger intervention could work.
"""
from itertools import combinations
from rdflib import Graph, URIRef
from argraph.rdfgraph import AG, instances, solve_graph


def intervene(g, removed=(), flipped=None):
    trial = Graph()
    trial += g
    for item in removed:
        trial.remove((URIRef(item), None, None))
    if flipped is not None:
        node = URIRef(flipped)
        hi, lo = trial.value(node, AG.preferred), trial.value(node, AG.dispreferred)
        trial.set((node, AG.preferred, lo))
        trial.set((node, AG.dispreferred, hi))
    return solve_graph(trial)


def key_claims(g):
    """The marked key steps, first step first, and the main claim (None if the graph marks none).

    A step is a proposition with `ag:keyOrder`; the main claim has `ag:mainClaim true`. Declined and
    withdrawn propositions are skipped.
    """
    steps = sorted(((int(g.value(p, AG.keyOrder)), str(p)) for p in g.subjects(AG.keyOrder, None)
                    if g.value(p, AG.curationStatus) not in (AG.Declined, AG.Withdrawn)))
    mains = [str(p) for p in g.subjects(AG.mainClaim, None) if g.value(p, AG.mainClaim).toPython() is True]
    return [p for _, p in steps], (mains[0] if len(mains) == 1 else None)


def sensitivity(g, keys):
    baseline, info = solve_graph(g)
    def statuses(res, meta):
        return {p: res.status(meta['merged'].get(p, p)) for p in keys}
    before = statuses(baseline, info)
    # A conflict whose target or attacker is declined or withdrawn is not in the theory: nothing to test.
    conflicts = sorted(str(c) for c in instances(g, AG.Conflict) if str(c) in info['conflict_pairs'])
    preferences = sorted(map(str, instances(g, AG.Preference)))
    cache = {}
    def removal(ids):
        ids = tuple(ids)
        if ids not in cache:
            cache[ids] = statuses(*intervene(g, ids))
        return cache[ids]
    def effect(after):
        return [dict(proposition=p, before=before[p], after=after[p]) for p in keys if before[p] != after[p]]
    singles = [dict(id=c, operation='remove', effects=effect(removal([c]))) for c in conflicts]
    for p in preferences:
        try:
            singles.append(dict(id=p, operation='flip', effects=effect(statuses(*intervene(g, flipped=p)))))
        except ValueError as error:
            if 'preference cycle' not in str(error):
                raise
            singles.append(dict(id=p, operation='flip', effects=[], error=str(error)))
    minima = []
    for key in keys:
        if before[key] == 'accepted':
            continue
        goals = [('accepted', {'accepted'})]
        if before[key] == 'undecided':
            goals.append(('rejected/unsupported', {'rejected', 'unsupported'}))
        for goal, targets in goals:
            solutions = []
            for size in range(1, min(3, len(conflicts)) + 1):
                for ids in combinations(conflicts, size):
                    after = removal(ids)
                    if after[key] in targets:
                        solutions.append(dict(items=list(ids), status=after[key], effects=effect(after)))
                if solutions:
                    break
            minima.append(dict(proposition=key, goal=goal, size=len(solutions[0]['items']) if solutions else None,
                               sets=solutions, searched_through=3))
    return dict(unit='RDF conflict item, including all propagated attacks; preferences flipped separately',
                keys=keys, baseline=before, interventions=singles, minimum_sets=minima)
